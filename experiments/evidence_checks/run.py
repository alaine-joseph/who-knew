"""Run the systems on one part of the data.

    python -m experiments.evidence_checks.run plan                       calls, tokens and money. Free, asks nobody
    python -m experiments.evidence_checks.run rehearse                   everything with made-up answers. Free, asks nobody
    python -m experiments.evidence_checks.run paid build|resolution|feasibility      real calls, only if config.json allows them
"""
import argparse
import hashlib
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from experiments.evidence_checks import data, prompts, resolution
from experiments.evidence_checks.ask import CONFIG, OVERHEAD, Asker
from experiments.evidence_checks.budget import worst
from experiments.evidence_checks.checks import GROUPS, authentic, object_to, settled

HERE = Path(__file__).parent
ABLATIONS = {"no facts": ("facts",), "no severity": ("severity",), "no action": ("action",)}


def part(name: str) -> list[dict]:
    return resolution.pairs() if name == "resolution" else data.pairs()[name]


def tie(case: str) -> str:
    return hashlib.sha256(case.encode()).hexdigest()


def row(system: str, model: str, run: int, case: dict, final: dict, verdict: str, calls: list[dict], objections=()) -> dict:
    quotes = [(final["warning_quote"], case["warning"]), (final["report_quote"], case["report"])]
    given = [authentic(q, s) for q, s in quotes if q]
    return {"system": system, "model": model, "run": run, "case": case["id"], "verdict": verdict, "confidence": final["confidence"],
            "warning_quote": final["warning_quote"], "report_quote": final["report_quote"], "quotes": len(given), "quotes_authentic": sum(given),
            "objections": [o.text for o in objections], "calls": len(calls), "input_tokens": sum(c["input_tokens"] for c in calls),
            "output_tokens": sum(c["output_tokens"] for c in calls), "seconds": round(sum(c["seconds"] for c in calls), 3),
            "usd": sum(c["usd"] for c in calls)}


def checked(asker: Asker, name: str, run: int, case: dict, first: dict, without=(), hand_over=True) -> tuple[dict, str, list, list]:
    """First answer, fixed checks, and a second look only if they object."""
    found = object_to(first["answer"], case["warning"], case["report"], without)
    if not found:
        return first["answer"], first["answer"]["verdict"], [first], found
    key = hashlib.sha256("|".join(o.text for o in found).encode()).hexdigest()[:8]
    again = asker.ask(name, case["id"], f"{run}-objected-{key}", prompts.second(case, first["answer"], found))
    stands = not hand_over or settled(again["answer"], case["report"])
    return again["answer"], again["answer"]["verdict"] if stands else "UNSURE", [first, again], found


def one_run(asker: Asker, pool: ThreadPoolExecutor, cases: list[dict], name: str, n: int) -> list[dict]:
    out = []
    firsts = list(pool.map(lambda c: asker.ask(name, c["id"], f"{n}-first", prompts.first(c)), cases))
    seconds = list(pool.map(lambda c, f: asker.ask(name, c["id"], f"{n}-second", prompts.second(c, f["answer"])), cases, firsts))

    def with_checks(**options) -> list[tuple]:
        return list(pool.map(lambda c, f: checked(asker, name, n, c, f, **options), cases, firsts))

    full = with_checks()
    # As many second looks as the checks caused, spent where the model itself was least sure.
    looks = sum(len(calls) == 2 for _, _, calls, _ in full)
    order = sorted(range(len(cases)), key=lambda i: (firsts[i]["answer"]["confidence"], tie(cases[i]["id"])))
    twice = set(order[:looks])
    for i, (c, f, s, (final, verdict, calls, found)) in enumerate(zip(cases, firsts, seconds, full, strict=True)):
        m = s if i in twice else f
        out.append(row("once", name, n, c, f["answer"], f["answer"]["verdict"], [f]))
        out.append(row("twice", name, n, c, s["answer"], s["answer"]["verdict"], [f, s]))
        out.append(row("twice, same budget", name, n, c, m["answer"], m["answer"]["verdict"], [f, s] if i in twice else [f]))
        out.append(row("checked", name, n, c, final, verdict, calls, found))
    if name.endswith("small"):
        variants = {k: {"without": w} for k, w in ABLATIONS.items()} | {"no handing over": {"hand_over": False}}
        for label, options in variants.items():
            for c, (final, verdict, calls, found) in zip(cases, with_checks(**options), strict=True):
                out.append(row(f"checked, {label}", name, n, c, final, verdict, calls, found))
    return out


def run(asker: Asker, cases: list[dict]) -> list[dict]:
    with ThreadPoolExecutor(asker.config["workers"]) as pool:
        return [r for name in asker.config["models"] for n in range(1, asker.config["runs"][name] + 1) for r in one_run(asker, pool, cases, name, n)]


def made_up(model: str, prompt: str, config: dict) -> dict:
    """Random answers, to test the machinery. They say nothing about any model."""
    r = random.Random(f"{model}{prompt}{random.random()}")
    report = prompt.split("REPORT ABOVE IT:\n")[1].split("\n\n---")[0]
    text = json.dumps({"verdict": r.choice(data.VERDICTS), "warning_quote": "", "report_quote": r.choice((report[:25], "not in the report")),
                       "reason": "made up", "confidence": r.randint(0, 100)})
    return {"text": text, "stop": "made up", "model": "made up", "input_tokens": len(prompt) // 4, "output_tokens": 300, "cached_tokens": 0, "cache_write_tokens": 0}


def plan() -> dict:
    """Expected tokens: 4 characters a token plus a third for newer tokenizers, and 350 tokens of thinking and answer."""
    answer = {"verdict": "INTACT", "warning_quote": "x" * 90, "report_quote": "x" * 90, "reason": "x" * 120, "confidence": 90}
    out = {"models": {}, "cap_usd": CONFIG["cap_usd"]}
    for name, m in CONFIG["models"].items():
        calls = tokens_in = tokens_out = 0
        usd = top = 0.0
        for c in (c for p in ("build", "resolution", "feasibility") for c in part(p)):
            first, second = prompts.first(c), prompts.second(c, answer)
            looks = [(first, 1.0), (second, 1.0), (second + "x" * 400, 0.6)]  # the checks object to about 6 in 10 first answers
            looks += [(second + "x" * 400, 0.4)] * (len(GROUPS) if name.endswith("small") else 0)  # a second look with fewer objections
            for prompt, share in looks:
                n = CONFIG["runs"][name] * share
                t = len(prompt) / 4 * 1.33 + 250
                calls, tokens_in, tokens_out = calls + n, tokens_in + n * t, tokens_out + n * 350
                usd += n * (t * m["usd_per_million"]["input"] + 350 * m["usd_per_million"]["output"]) / 1e6
                top += CONFIG["runs"][name] * worst(m, prompt, OVERHEAD, CONFIG["max_output_tokens"])
        out["models"][name] = {"id": m["id"], "calls": round(calls), "input_tokens": round(tokens_in), "output_tokens": round(tokens_out),
                               "expected_usd": round(usd, 2), "if_every_call_were_the_worst_usd": round(top, 2)}
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("plan", "rehearse", "paid"))
    p.add_argument("part", nargs="?", choices=("build", "resolution", "feasibility"), default="feasibility")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if a.what == "plan":
        print(json.dumps(plan(), indent=1))
        return
    if a.what == "rehearse" and a.out is None:
        p.error("rehearse needs --out, so that made-up answers never land next to real ones")
    folder = a.out or HERE / "results" / a.part
    asker = Asker(folder, call={"anthropic": made_up, "openai": made_up} if a.what == "rehearse" else None)
    rows = run(asker, part(a.part))
    with (folder / "predictions.jsonl").open("w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(f"{len(rows)} predictions in {folder}. " + ", ".join(f"{v}: ${asker.ledger.spent(v):.4f} of ${c:.2f}" for v, c in asker.ledger.caps.items()))


if __name__ == "__main__":
    main()
