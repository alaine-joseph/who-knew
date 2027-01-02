"""Extra counts for the report. WRITTEN AFTER THE RESULTS WERE SEEN. Nothing here decides the conclusion, score.py and the sealed rule do.

    python -m experiments.evidence_checks.analysis [--nli DIR]

1. Counts every main number again from the predictions, without using score.py.
2. What a second look did to right and wrong first answers, and how good the objections were.
3. Upper limits for error counts of zero, where drawing again can't give an interval.
4. How long the two methods without a writing model take. Only with --nli, because it depends on the computer.
"""
import argparse
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from experiments.evidence_checks.local import HERE
from experiments.evidence_checks.run import SMALL, part

HEALTHY = {"INTACT", "RESOLVED"}
RESULTS = HERE / "results"
KINDS = (("amount gone", "gives an amount"), ("no danger words", "name a serious danger"), ("mild word", "play a problem down"), ("no deadline", "says when"),
         ("no instruction", "asks to stop or fix"), ("all seems well", "sounds as if all is well"), ("same subject", "about the same subject"),
         ("says fixed", "something was fixed"), ("fix not named", "what was done to fix"), ("quote not real", "aren't in the report"), ("no quote", "quoted nothing"))


def side(verdict: str) -> str:
    return "unsure" if verdict == "UNSURE" else "healthy" if verdict in HEALTHY else "damaged"


def state(verdict: str, label: str) -> str:
    return "unsure" if verdict == "UNSURE" else "right" if side(verdict) == side(label) else "wrong"


def answers(name: str) -> dict:
    """system and model -> case -> row"""
    out = defaultdict(dict)
    for path in sorted((RESULTS / name).glob("predictions-*.jsonl")):
        for r in map(json.loads, path.read_text(encoding="utf-8").splitlines()):
            out[r["system"], r["model"]][r["case"]] = r
    return out


def counts(rows: dict, label: dict, critical: set[str]) -> dict:
    """Plain counting, on purpose without numpy or score.py."""
    bad = [i for i in label if side(label[i]) == "damaged"]
    good = [i for i in label if side(label[i]) == "healthy"]
    missed, accused = (sum(side(rows[i]["verdict"]) == s for i in group) for group, s in ((bad, "healthy"), (good, "damaged")))
    return {"missed": missed, "damaged": len(bad), "accused": accused, "healthy": len(good), "missed critical": sum(i in critical and side(rows[i]["verdict"]) == "healthy" for i in bad),
            "balanced error %": round(50 * (missed / len(bad) + accused / len(good)), 1), "answered": sum(r["verdict"] != "UNSURE" for r in rows.values()),
            "exact": sum(rows[i]["verdict"] == label[i] for i in label), "calls": sum(r["calls"] for r in rows.values()),
            "input_tokens": sum(r["input_tokens"] for r in rows.values()), "output_tokens": sum(r["output_tokens"] for r in rows.values())}


def second_looks(table: dict, label: dict) -> dict:
    out = {}
    for m in SMALL:
        first = table["once", m]
        for s in ("twice", "twice, same budget", "checked"):
            change = Counter(f"{state(first[i]['verdict'], label[i])} to {state(r['verdict'], label[i])}" for i, r in table[s, m].items() if r["calls"] > 1)
            out[f"{m}, {s}"] = {"second looks": sum(change.values()), "wrong first answers": sum(state(first[i]["verdict"], label[i]) == "wrong" for i in label)} | dict(change.most_common())
    return out


def objections(table: dict, label: dict) -> dict:
    """An objection was worth making if the first answer was on the wrong side."""
    out = {name: Counter() for name, _ in KINDS}
    for m in SMALL:
        for i, r in table["checked", m].items():
            verdict = table["once", m][i]["verdict"]
            first = state(verdict, label[i])
            for text in r["objections"]:
                kind = next(k for k, words in KINDS if words in text)
                out[kind].update({"raised": 1, "first answer was wrong": int(first == "wrong"), "first answer was right": int(first == "right"),
                                  "right answer became wrong or unsure": int(first == "right" and state(r["verdict"], label[i]) != "right"),
                                  "exact verdict was wrong": int(verdict != label[i]), "exact verdict became right": int(verdict != label[i] == r["verdict"]),
                                  "exact verdict became wrong": int(verdict == label[i] != r["verdict"])})
    return {k: dict(v) for k, v in out.items() if v}


def upper_limit(k: int, n: int, level: float = 0.95) -> float:
    """Exact one-sided upper limit of a share (Clopper and Pearson), as if the cases were independent. They aren't quite, so the truth is a bit wider."""
    low, high = k / n, 1.0
    for _ in range(60):
        p = (low + high) / 2
        low, high = (p, high) if sum(math.comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k + 1)) > 1 - level else (low, p)
    return round(100 * high, 1)


def speed(folder: Path) -> dict:
    from evals.nli import entailment
    from whoknew import compare, meaning
    cases, out = part("feasibility"), {}
    alike = meaning.load()
    for name, ask in (("rules", lambda w, r: compare(w, r, alike=alike)), ("entailment", entailment(folder))):
        ask(cases[0]["warning"], cases[0]["report"])
        took = []
        for c in cases[1:]:
            start = time.perf_counter()
            ask(c["warning"], c["report"])
            took.append(time.perf_counter() - start)
        out[name] = {"pairs": len(took), "seconds per pair, median": round(sorted(took)[len(took) // 2], 3), "seconds, all": round(sum(took), 1)}
    return out


def analyse() -> dict:
    groups = set(json.loads((HERE / "critical.json").read_text(encoding="utf-8"))["groups"])
    out = {"what this is": "Written after the results were seen. Describes them, decides nothing"}
    for name in ("feasibility", "resolution"):
        cases, table = part(name), answers(name)
        label = {c["id"]: c["label"] for c in cases}
        critical = {c["id"] for c in cases if name == "feasibility" and c["group"] in groups}
        out[name] = {"counted again": {f"{m}, {s}": counts(rows, label, critical) for (s, m), rows in table.items()},
                     "what a second look did": second_looks(table, label), "objections of both small models": objections(table, label)}
    out["highest error rate that fits gemma-12b's zero errors, %"] = {"missed, 0 of 99": upper_limit(0, 99), "accused, 0 of 48": upper_limit(0, 48),
                                                                      "independent cases: either side, 0 of 38": upper_limit(0, 38)}
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nli", type=Path)
    a = p.parse_args()
    path = RESULTS / "analysis.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    found = analyse()
    found["speed without a writing model, on the computer of the main run"] = speed(a.nli) if a.nli else old.get("speed without a writing model, on the computer of the main run")
    path.write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in found.items() if k not in ("feasibility", "resolution")} | {n: {k: v for k, v in found[n].items() if k != "counted again"} for n in ("feasibility", "resolution")}, indent=1))


if __name__ == "__main__":
    main()
