"""The reported results of evaluation 1: the primary five people, everybody, and how much the choice of five matters.

    python -m evals.study evaluation/responses/*.json [--json evaluation/results/v1.json]

Every score comes from the sealed evals/evaluate.py. METHODOLOGY.md fixed the draw and the range over all groups
before scoring. The rest was added after the results were known and only describes. Nothing printed or saved
here holds a participant's code or one person's answers.
"""
import argparse
import hashlib
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from evals.agreement import alpha
from evals.evaluate import BEFORE, CLASSES, MAIN, accuracy, against, balanced, consensus, evaluate, mcnemar, people, read, score

PRIMARY = 5


def draw(everyone: list[dict]) -> list[dict]:
    """The five people with the lowest checksums of their codes. It doesn't look at an answer."""
    return sorted(everyone, key=lambda p: hashlib.sha256(f"who-knew evaluation 1:{p['id']}".encode()).hexdigest())[:PRIMARY]


def truth_of(group: list[dict], ids) -> dict[str, str]:
    found = {i: consensus([p["answers"][i] for p in group if i in p["answers"]]) for i in ids}
    return {i: y for i, y in found.items() if y in CLASSES}


def parts(group: list[dict], key: dict, methods: dict) -> dict:
    """Everything again for the cases that were used in development and for those that were not."""
    out = {}
    for name, used in (("never used in development", False), ("used in development", True)):
        ids = [i for i in key if key[i]["used_in_development"] is used]
        truth, groups = truth_of(group, ids), defaultdict(list)
        for i in truth:
            groups[key[i]["warning_group"]].append(i)
        new, old = methods[MAIN]["answers"], methods[BEFORE]["answers"]
        better = sum(new[i] == y != old[i] for i, y in truth.items())
        worse = sum(old[i] == y != new[i] for i, y in truth.items())
        out[name] = {"cases": len(ids), "with_consensus": len(truth), "no_consensus": [i for i in ids if i not in truth],
                     "alpha": alpha([[p["answers"][i] for p in group if i in p["answers"]] for i in ids]),
                     "methods": {m: score(d["answers"], truth, groups) for m, d in methods.items()},
                     "before_and_after": {**against(new, old, truth, groups, accuracy), "only_new_right": better, "only_old_right": worse}}
    return out


def every_five(everyone: list[dict], ids, methods: dict) -> dict:
    """The main difference for each possible group of five."""
    new, old, rows = methods[MAIN]["answers"], methods[BEFORE]["answers"], []
    for group in combinations(everyone, PRIMARY):
        truth = truth_of(group, ids)
        better = sum(new[i] == y != old[i] for i, y in truth.items())
        worse = sum(old[i] == y != new[i] for i, y in truth.items())
        rest = {m: balanced([(d["answers"][i], y) for i, y in truth.items()]) for m, d in methods.items()}
        rows.append({"difference": (better - worse) / len(truth), "p": mcnemar(better, worse), "right": accuracy([(new[i], y) for i, y in truth.items()]),
                     "beats_all": all(rest[MAIN] > v for m, v in rest.items() if not m.startswith("who-knew")),
                     "beats_a_model": any(rest[MAIN] >= v for m, v in rest.items() if m.startswith("claude"))})
    gaps = sorted(r["difference"] for r in rows)
    return {"groups": len(rows), "lowest": gaps[0], "median": (gaps[(len(gaps) - 1) // 2] + gaps[len(gaps) // 2]) / 2, "highest": gaps[-1],
            "above_zero": sum(g > 0 for g in gaps), "zero": sum(g == 0 for g in gaps), "below_zero": sum(g < 0 for g in gaps),
            "lowest_p": min(r["p"] for r in rows), "right_from_to": [min(r["right"] for r in rows), max(r["right"] for r in rows)],
            "best_on_balanced_accuracy": sum(r["beats_all"] for r in rows), "level_with_a_language_model": sum(r["beats_a_model"] for r in rows)}


def each_person(everyone: list[dict], ids) -> dict:
    """How often each person gives the majority answer of the others, and the agreement without the one who does so least."""
    def share(p):
        truth = truth_of([q for q in everyone if q is not p], ids)
        return sum(p["answers"].get(i) == y for i, y in truth.items()) / len(truth)
    ranked = sorted(everyone, key=share)
    rest = ranked[1:]
    without = evaluate(rest)
    del without["consensus"]["votes"]  # minus the votes of all ten, these would show that person's answers
    return {"shares": [round(share(p), 3) for p in ranked], "farthest_person_is_in_the_primary_five": ranked[0] in draw(everyone),
            "alpha_without_the_farthest": alpha([[p["answers"][i] for p in rest if i in p["answers"]] for i in ids]),
            "report_without_the_farthest": without}


def study(everyone: list[dict]) -> dict:
    key, methods = read("key.json")["cases"], read("predictions.json")
    counted = [p for p in everyone if not p["seen"] and len(p["answers"]) >= 30]
    five = draw(counted)
    return {"primary": evaluate(five) | {"parts": parts(five, key, methods)},
            "exploratory": evaluate(everyone) | {"parts": parts(counted, key, methods)},
            "every_group_of_five": every_five(counted, list(key), methods), "each_person": each_person(counted, list(key))}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    r = study(people(a.files, {c["id"] for c in read("cases.json")["cases"]}))
    for name in ("primary", "exploratory"):
        print(f"\n{name}: {r[name]['people']['used']} people, alpha {r[name]['agreement']['krippendorff_alpha']['value']:.2f}")
        for part, d in r[name]["parts"].items():
            b = d["before_and_after"]
            print(f"  {part}: {d['with_consensus']} of {d['cases']} with a consensus, alpha {d['alpha']:.2f}; 0.2 minus 0.1 {b['difference']:+.0%} {b['interval']}")
            for m, s in d["methods"].items():
                right = "-" if s["binary"] else f"{s['accuracy']['k']}/{s['accuracy']['n']}"
                print(f"    {m:<14} right {right:>6}  balanced {s['balanced_accuracy']['value']:.0%}  unsure {s['abstention']['k']}"
                      f"  wrongly accused {s['false_positive_rate']['k']}/{s['false_positive_rate']['n']}"
                      f"  called fine {s['false_negative_rate']['k']}/{s['false_negative_rate']['n']}")
    print("\nevery group of five:", r["every_group_of_five"])
    print({k: v for k, v in r["each_person"].items() if k != "report_without_the_farthest"})
    if a.json:
        a.json.parent.mkdir(exist_ok=True)
        a.json.write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
