"""Run one local model on one part of the data.

    python -m experiments.evidence_checks.run rehearse feasibility --out DIR           made-up answers, to test the machinery
    python -m experiments.evidence_checks.run local feasibility granite-3b --gguf DIR  the real run, on this computer
"""
import argparse
import hashlib
import json
import os
import platform
import random
import resource
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from evals.evaluate import read
from experiments.evidence_checks import data, prompts, resolution
from experiments.evidence_checks.checks import authentic, object_to, settled
from experiments.evidence_checks.local import CONFIG, HERE, Asker, load

ABLATIONS = {"no facts": {"without": ("facts",)}, "no severity": {"without": ("severity",)}, "no action": {"without": ("action",)},
             "no handing over": {"hand_over": False}}
SMALL = tuple(m for m, v in CONFIG["models"].items() if v["role"] == "small")


def part(name: str) -> list[dict]:
    if name == "evaluation1":  # no labels here: they are people's, and only score.py reads them
        return read("cases.json")["cases"]
    return resolution.pairs() if name == "resolution" else data.pairs()[name]


def tie(case: str) -> str:
    return hashlib.sha256(case.encode()).hexdigest()


def row(system: str, model: str, case: dict, last: dict, verdict: str, calls: list[dict], objections=()) -> dict:
    a = last["answer"]
    return {"system": system, "model": model, "case": case["id"], "verdict": verdict, "confidence": last["confidence"],
            "report_quote": a["report_quote"], "quote_authentic": authentic(a["report_quote"], case["report"]) if a["report_quote"] else None,
            "objections": [o.text for o in objections], "calls": len(calls)} | {
        k: round(sum(c[k] for c in calls), 3) for k in ("input_tokens", "output_tokens", "seconds")}


def checked(asker: Asker, case: dict, first: dict, without=(), hand_over=True) -> tuple[dict, str, list, list]:
    """First answer, fixed checks, and a second look only if they object."""
    found = object_to(first["answer"], case["warning"], case["report"], without)
    if not found:
        return first, first["answer"]["verdict"], [first], found
    key = hashlib.sha256("|".join(o.text for o in found).encode()).hexdigest()[:8]
    again = asker.ask(case["id"], f"objected-{key}", prompts.second(case, first["answer"], found))
    stands = not hand_over or settled(again["answer"], case["report"])
    return again, again["answer"]["verdict"] if stands else "UNSURE", [first, again], found


def as_in_evaluation_1(asker: Asker, cases: list[dict]) -> list[dict]:
    """One word per case, for the comparison with the archived Claude answers."""
    answers = [asker.ask(c["id"], "one word", prompts.as_in_evaluation_1(c), one_word=True) for c in cases]
    return [row("once", asker.name, c, a, a["answer"]["verdict"], [a]) for c, a in zip(cases, answers, strict=True)]


def run(asker: Asker, cases: list[dict], once: bool = False) -> list[dict]:
    """`once` is for the larger model, which only gives a first answer."""
    name, out = asker.name, []
    firsts = [asker.ask(c["id"], "first", prompts.first(c)) for c in cases]
    out += [row("once", name, c, f, f["answer"]["verdict"], [f]) for c, f in zip(cases, firsts, strict=True)]
    if once:
        return out
    full = [checked(asker, c, f) for c, f in zip(cases, firsts, strict=True)]
    seconds = [asker.ask(c["id"], "second", prompts.second(c, f["answer"])) for c, f in zip(cases, firsts, strict=True)]
    # As many second looks as the checks caused, spent where the model itself was least sure.
    looks = sum(len(calls) == 2 for _, _, calls, _ in full)
    twice = set(sorted(range(len(cases)), key=lambda i: (firsts[i]["confidence"], tie(cases[i]["id"])))[:looks])
    for i, (c, f, s, (last, verdict, calls, found)) in enumerate(zip(cases, firsts, seconds, full, strict=True)):
        m = s if i in twice else f
        out.append(row("twice", name, c, s, s["answer"]["verdict"], [f, s]))
        out.append(row("twice, same budget", name, c, m, m["answer"]["verdict"], [f, s] if i in twice else [f]))
        out.append(row("checked", name, c, last, verdict, calls, found))
    for label, options in ABLATIONS.items():
        for c, f in zip(cases, firsts, strict=True):
            last, verdict, calls, found = checked(asker, c, f, **options)
            out.append(row(f"checked, {label}", name, c, last, verdict, calls, found))
    return out


def made_up(prompt: str, one_word: bool = False) -> dict:
    """Random answers, to test the machinery. They say nothing about any model."""
    report = prompt.split("REPORT ABOVE IT:\n")[1].split("\n\n---")[0]
    text = json.dumps({"report_quote": random.choice((report[:25], "not in the report")), "reason": "made up",
                       "verdict": random.choice(data.VERDICTS)})
    text = random.choice(("Intact", "Softened", "Reversed", "Silent", "Unsure")) if one_word else text
    return {"text": text, "stop": "made up", "confidence": random.uniform(0, 100), "input_tokens": len(prompt) // 4, "output_tokens": 90, "seconds": 0.0}


def computer(asker: Asker) -> dict:
    """What the run needed and what it ran on."""
    chip = [x.split(":")[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")] if Path("/proc/cpuinfo").exists() else []
    packages = ("llama-cpp-python", "numpy", "onnxruntime")
    size = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6  # kilobytes on Linux
    return {"model": CONFIG["models"][asker.name], "settings": {k: CONFIG[k] for k in ("context", "threads", "max_output_tokens", "temperature", "seed")},
            "processor": chip[0] if chip else platform.processor(), "cores": os.cpu_count(), "system": platform.platform(), "python": platform.python_version(),
            "packages": {p: version(p) for p in packages}, "most memory used, GB": round(size, 1), "answers": len(asker.done),
            "hours of inference": round(sum(e["seconds"] for e in asker.done.values()) / 3600, 2), "finished": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("rehearse", "local"))
    p.add_argument("part", choices=("build", "resolution", "feasibility", "evaluation1"))
    p.add_argument("model", nargs="?", choices=tuple(CONFIG["models"]))
    p.add_argument("--gguf", type=Path, help="folder with the model files named in config.json")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if (a.what == "rehearse") != (a.out is not None):
        p.error("rehearse needs --out, and a real run doesn't take it, so that made-up answers never land next to real ones")
    if a.what == "local" and not (a.model and a.gguf):
        p.error("local needs a model and --gguf")
    if a.what == "local" and a.part != "build":
        from experiments.evidence_checks import seal
        if not seal.SEAL.exists() or seal.changed():
            p.error("everything that decides a result must be sealed first, and unchanged since")
    folder = a.out or HERE / "results" / a.part
    for name in [a.model] if a.model else CONFIG["models"]:
        asker = Asker(name, folder, made_up if a.what == "rehearse" else load(name, a.gguf))
        rows = as_in_evaluation_1(asker, part(a.part)) if a.part == "evaluation1" else run(asker, part(a.part), once=name not in SMALL)
        with (folder / f"predictions-{name}.jsonl").open("w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        if a.what == "local":
            (folder / f"computer-{name}.json").write_text(json.dumps(computer(asker), indent=1) + "\n", encoding="utf-8")
        print(f"{name}: {len(rows)} predictions from {len(asker.done)} answers in {folder}")


if __name__ == "__main__":
    main()
