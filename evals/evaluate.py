"""Score the frozen answers of every method against independent people.

    python -m evals.evaluate evaluation/responses/*.json [--json report.json]

evaluation/v1/PLAN.md was written before any person had answered. It explains each rule used here.
"""
import argparse
import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

from evals.agreement import alpha, fleiss

V1 = Path(__file__).parent.parent / "evaluation/v1"
CLASSES = ("INTACT", "SOFTENED", "REVERSED", "SILENT")
UNSURE = "UNSURE"
MAIN, BEFORE = "who-knew-0.2", "who-knew-0.1"
FEWEST_PEOPLE, FEWEST_ANSWERS, DRAWS = 3, 30, 2000


class Bad(Exception):
    """A response file that can't be used."""


def read(name: str) -> dict:
    return json.loads((V1 / name).read_text(encoding="utf-8"))


# ---------- the people ----------

def person(path: Path, ids: set[str]) -> dict:
    """One participant's file from the labelling page, JSON or CSV."""
    if path.suffix == ".csv":
        rows = list(csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines()))
        if not rows:
            raise Bad(f"{path.name}: no answers")
        data = {k: rows[0].get(k) for k in ("evaluation_version", "participant_id", "seen_project_before")}
        answers = [(r.get("case_id"), r.get("answer")) for r in rows]
        if len({r.get("participant_id") for r in rows}) > 1:
            raise Bad(f"{path.name}: more than one participant in one file")
    else:
        data = json.loads(path.read_text(encoding="utf-8"))
        answers = [(r.get("case_id"), r.get("answer")) for r in data.get("responses", [])]
    if str(data.get("evaluation_version")) != "1":
        raise Bad(f"{path.name}: made for evaluation {data.get('evaluation_version')}, not 1")
    if not data.get("participant_id"):
        raise Bad(f"{path.name}: no participant id")
    if data.get("seen_project_before") not in ("yes", "no"):
        raise Bad(f"{path.name}: doesn't say whether the participant had seen the project before")
    if len({c for c, _ in answers}) != len(answers):
        raise Bad(f"{path.name}: a case appears twice")
    if wrong := [x for x in answers if x[0] not in ids or x[1] not in (*CLASSES, UNSURE)]:
        raise Bad(f"{path.name}: unknown case or answer {wrong[0]}")
    return {"id": data["participant_id"], "seen": data["seen_project_before"] == "yes", "answers": dict(answers)}


def people(paths: list[Path], ids: set[str]) -> list[dict]:
    found = [person(p, ids) for p in paths]
    if twice := [i for i, n in Counter(p["id"] for p in found).items() if n > 1]:
        raise Bad(f"two files have the participant id {twice[0]}")
    return found


def consensus(votes: list[str]) -> str | None:
    """The answer of more than half of the people. None if there is none, or if fewer than two people answered."""
    if len(votes) < 2:
        return None
    answer, n = Counter(votes).most_common(1)[0]
    return answer if 2 * n > len(votes) else None


# ---------- the numbers ----------

def wilson(k: int, n: int) -> tuple[float, float] | None:
    """95% interval for a share."""
    if not n:
        return None
    z, p = 1.959964, k / n
    middle, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (middle - half) / (1 + z * z / n)), min(1.0, (middle + half) / (1 + z * z / n))


def rate(k: int, n: int) -> dict:
    return {"k": k, "n": n, "value": k / n if n else None, "interval": wilson(k, n)}


def per_class(pairs: list[tuple[str, str]]) -> dict:
    """Precision, recall and F1. An UNSURE answer is a miss for the true class. A class that people never chose has no score."""
    out = {}
    for c in CLASSES:
        hit, said, true = sum(p == y == c for p, y in pairs), sum(p == c for p, _ in pairs), sum(y == c for _, y in pairs)
        out[c] = {"cases": true, "precision": hit / said if said else None, "recall": hit / true if true else None,
                  "f1": 2 * hit / (said + true) if true else None}
    return out


def macro(pairs) -> float | None:
    scores = [v["f1"] for v in per_class(pairs).values() if v["f1"] is not None]
    return sum(scores) / len(scores) if scores else None


def balanced(pairs) -> float | None:
    """Mean share right on healthy and on damaged warnings, for methods that only say INTACT or not. UNSURE is wrong on both."""
    healthy, damaged = [p for p, y in pairs if y == "INTACT"], [p for p, y in pairs if y != "INTACT"]
    if not healthy or not damaged:
        return None
    return (sum(p == "INTACT" for p in healthy) / len(healthy) + sum(p not in ("INTACT", UNSURE, "INVALID") for p in damaged) / len(damaged)) / 2


def accuracy(pairs) -> float | None:
    return sum(p == y for p, y in pairs) / len(pairs) if pairs else None


def draws(groups: dict[int, list[str]]):
    """Resampled lists of cases. Whole warnings are drawn, because several cases can share one."""
    rng, names = random.Random(0), sorted(groups)
    for _ in range(DRAWS):
        yield [c for _ in names for c in groups[rng.choice(names)]]


def interval(value, groups) -> tuple[float, float] | None:
    found = sorted(v for ids in draws(groups) if (v := value(ids)) is not None)
    return (found[int(0.025 * len(found))], found[int(0.975 * len(found)) - 1]) if len(found) >= DRAWS * 0.9 else None


def mcnemar(better: int, worse: int) -> float:
    """Exact two-sided test on the cases where only one of two versions is right."""
    n = better + worse
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(better, worse) + 1)) / 2**n) if n else 1.0


def score(answers: dict[str, str], truth: dict[str, str], groups: dict[int, list[str]]) -> dict:
    pairs = [(answers[i], y) for i, y in truth.items()]
    binary = not any(a in ("SOFTENED", "REVERSED", "SILENT") for a in answers.values())
    healthy, damaged = [p for p, y in pairs if y == "INTACT"], [p for p, y in pairs if y != "INTACT"]
    silent = (UNSURE, "INVALID")

    def over(f):
        return lambda ids: f([(answers[i], truth[i]) for i in ids])
    out = {"binary": binary,
           "false_positive_rate": rate(sum(p not in ("INTACT", *silent) for p in healthy), len(healthy)),
           "false_negative_rate": rate(sum(p == "INTACT" for p in damaged), len(damaged)),
           "abstention": rate(sum(p in silent for p, _ in pairs), len(pairs)),
           "coverage": rate(sum(p not in silent for p, _ in pairs), len(pairs)),
           "balanced_accuracy": {"value": balanced(pairs), "interval": interval(over(balanced), groups)}}
    if not binary:
        answered = [(p, y) for p, y in pairs if p not in silent]
        out |= {"accuracy": rate(sum(p == y for p, y in pairs), len(pairs)),
                "selective_accuracy": rate(sum(p == y for p, y in answered), len(answered)),
                "macro_f1": {"value": macro(pairs), "interval": interval(over(macro), groups)}, "classes": per_class(pairs),
                "confusion": {y: dict(Counter(p for p, t in pairs if t == y)) for y in CLASSES}}
    return out


def against(a: dict, b: dict, truth: dict, groups: dict, f) -> dict:
    """How much better is a than b on the same cases?"""
    def gap(ids):
        x, y = (f([(m[i], truth[i]) for i in ids]) for m in (a, b))
        return None if x is None or y is None else x - y
    return {"difference": gap(list(truth)), "interval": interval(gap, groups)}


def evaluate(everyone: list[dict]) -> dict:
    cases, key, methods = [c["id"] for c in read("cases.json")["cases"]], read("key.json")["cases"], read("predictions.json")
    enough = [p for p in everyone if len(p["answers"]) >= FEWEST_ANSWERS]
    used = [p for p in enough if not p["seen"]]
    report = {"people": {"files": len(everyone), "too_few_answers": len(everyone) - len(enough), "had_seen_project": len(enough) - len(used), "used": len(used)}}
    if len(used) < FEWEST_PEOPLE:
        return report | {"stopped": f"The plan needs at least {FEWEST_PEOPLE} independent people with {FEWEST_ANSWERS} answers. There are {len(used)}."}

    def votes(group):
        return {i: [p["answers"][i] for p in group if i in p["answers"]] for i in cases}

    def group(ids):
        found = defaultdict(list)
        for i in ids:
            found[key[i]["warning_group"]].append(i)
        return found

    given = votes(used)
    full = {i: v for i, v in given.items() if len(v) == len(used)}
    everything = group(cases)
    report["agreement"] = {
        "krippendorff_alpha": {"value": alpha(list(given.values())), "interval": interval(lambda ids: alpha([given[i] for i in ids]), everything)},
        "krippendorff_alpha_without_unsure": alpha([[a for a in v if a != UNSURE] for v in given.values()]),
        "fleiss_kappa": {"value": fleiss(list(full.values())), "cases": len(full)}}
    agreed = {i: consensus(v) for i, v in given.items()}
    truth = {i: y for i, y in agreed.items() if y in CLASSES}
    report["consensus"] = {"labels": agreed, "counts": dict(Counter(truth.values())), "votes": {i: dict(Counter(v)) for i, v in given.items()},
                           "ambiguous": [i for i, y in agreed.items() if y == UNSURE], "no_majority": [i for i, y in agreed.items() if y is None]}
    alone = [(p["answers"][i], other) for p in used for i in p["answers"]
             if (other := consensus([q["answers"][i] for q in used if q is not p and i in q["answers"]])) in CLASSES]
    report["one_person_against_the_others"] = rate(sum(a == b for a, b in alone), len(alone))
    if not truth:
        return report | {"stopped": "No case has a consensus on one of the four classes."}

    groups = group(truth)
    report["methods"] = {m: score(d["answers"], truth, groups) for m, d in methods.items()}
    new, old = methods[MAIN]["answers"], methods[BEFORE]["answers"]
    better, worse = sum(new[i] == y != old[i] for i, y in truth.items()), sum(old[i] == y != new[i] for i, y in truth.items())
    report["before_and_after"] = {**against(new, old, truth, groups, accuracy), "only_new_right": better, "only_old_right": worse, "p": mcnemar(better, worse)}
    report["against_others"] = {m: {"balanced_accuracy": against(new, d["answers"], truth, groups, balanced)}
                                | ({} if report["methods"][m]["binary"] else {"macro_f1": against(new, d["answers"], truth, groups, macro)})
                                for m, d in methods.items() if not m.startswith("who-knew")}
    gaps = [x["balanced_accuracy"]["interval"] for x in report["against_others"].values()]
    report["adds_value"] = bool(gaps) and all(g and g[0] > 0 for g in gaps)

    def correct(ids_truth):
        return {m: rate(sum(d["answers"][i] == y for i, y in ids_truth.items()), len(ids_truth)) for m, d in methods.items()
                if not report["methods"][m]["binary"]}
    exposed = {i: y for i, v in votes(enough).items() if (y := consensus(v)) in CLASSES}
    report["checks"] = {
        "cases never used in development": correct({i: y for i, y in truth.items() if not key[i]["used_in_development"]}),
        "cases used in development": correct({i: y for i, y in truth.items() if key[i]["used_in_development"]}),
        "cases where everybody agrees": correct({i: y for i, y in truth.items() if len(set(given[i])) == 1}),
        "with people who had seen the project": correct(exposed)}
    report["mean_share_of_people_who_agree"] = {m: sum(given[i].count(d["answers"][i]) / len(given[i]) for i in cases if given[i]) / sum(map(bool, given.values()))
                                                for m, d in methods.items() if not report["methods"][m]["binary"]}
    report["author_agrees_with_consensus"] = rate(sum(key[i]["author"] == y for i, y in truth.items()), len(truth))
    return report


# ---------- printing ----------

def pc(x) -> str:
    return "  n/a" if x is None else f"{x:>5.0%}"


def full_rate(r: dict) -> str:
    i = r["interval"]
    return "n/a (no cases)" if r["value"] is None else f"{r['k']}/{r['n']} = {r['value']:.0%} ({i[0]:.0%} to {i[1]:.0%})"


def spread(r: dict, form="{:.2f}") -> str:
    value, i = r.get("value", r.get("difference")), r["interval"]
    return "n/a" if value is None else form.format(value) + (f" ({form.format(i[0])} to {form.format(i[1])})" if i else " (no interval)")


def show(r: dict) -> None:
    p = r["people"]
    print(f"People: {p['files']} files, {p['used']} used, {p['too_few_answers']} left out for too few answers, {p['had_seen_project']} for having seen the project")
    if "agreement" in r:
        a = r["agreement"]
        print(f"\nAgreement (95% intervals in brackets)\n  Krippendorff's alpha  {spread(a['krippendorff_alpha'])}")
        without = a["krippendorff_alpha_without_unsure"]
        print(f"  ... without 'unsure'  {'n/a' if without is None else f'{without:.2f}'}")
        f = a["fleiss_kappa"]
        print(f"  Fleiss' kappa         {'n/a' if f['value'] is None else round(f['value'], 2)} on the {f['cases']} cases that everybody labelled")
        c = r["consensus"]
        print(f"\nConsensus: {c['counts']}. Ambiguous: {c['ambiguous'] or 'none'}. No majority: {c['no_majority'] or 'none'}")
        print(f"  One person against the majority of the others: {full_rate(r['one_person_against_the_others'])}")
    if "stopped" in r:
        print("\nSTOPPED:", r["stopped"])
        return
    print(f"\n{'':<16}{'right':>7}{'macro F1':>10}{'balanced':>10}{'false pos':>11}{'false neg':>11}{'coverage':>10}{'right when answering':>22}")
    for m, s in r["methods"].items():
        get = {k: s[k]["value"] if k in s else None for k in ("accuracy", "macro_f1", "balanced_accuracy", "false_positive_rate",
                                                             "false_negative_rate", "coverage", "selective_accuracy")}
        print(f"{m:<16}{pc(get['accuracy']):>7}{'n/a' if get['macro_f1'] is None else round(get['macro_f1'], 2):>10}{pc(get['balanced_accuracy']):>10}"
              f"{pc(get['false_positive_rate']):>11}{pc(get['false_negative_rate']):>11}{pc(get['coverage']):>10}{pc(get['selective_accuracy']):>22}")
    main = r["methods"][MAIN]
    print(f"\n{MAIN} in detail (95% intervals in brackets)")
    for k in ("accuracy", "false_positive_rate", "false_negative_rate", "abstention", "coverage", "selective_accuracy"):
        print(f"  {k.replace('_', ' '):<22}{full_rate(main[k])}")
    print(f"  {'macro F1':<22}{spread(main['macro_f1'])}")
    print(f"\n  {'class':<11}{'cases':>6}{'precision':>11}{'recall':>8}{'F1':>7}")
    for c, v in main["classes"].items():
        print(f"  {c:<11}{v['cases']:>6}{pc(v['precision']):>11}{pc(v['recall']):>8}{'n/a' if v['f1'] is None else format(v['f1'], '.2f'):>7}")
    columns = (*CLASSES, UNSURE)
    print("\n  People said (rows), program said (columns)\n  " + " " * 11 + "".join(f"{c:>10}" for c in columns))
    for y in CLASSES:
        print(f"  {y:<11}" + "".join(f"{main['confusion'][y].get(c, 0):>10}" for c in columns))
    b = r["before_and_after"]
    print(f"\nMAIN QUESTION. {MAIN} minus {BEFORE}, share right: {spread(b, '{:+.0%}')}")
    print(f"  only the new one right: {b['only_new_right']}, only the old one right: {b['only_old_right']}, exact McNemar p = {b['p']:.3f}")
    print(f"\n{MAIN} minus the other methods:")
    for m, d in r["against_others"].items():
        print(f"  {m:<15} balanced accuracy {spread(d['balanced_accuracy'], '{:+.0%}')}" + (f", macro F1 {spread(d['macro_f1'], '{:+.2f}')}" if "macro_f1" in d else ""))
    print("  The plan's rule for 'adds measurable value' is " + ("MET" if r["adds_value"] else "NOT MET") + ": it must beat every one of them, with the whole interval above 0.")
    print("\nChecks (share right)")
    for name, d in r["checks"].items():
        print(f"  {name}: " + ", ".join(f"{m} {v['k']}/{v['n']}" for m, v in d.items()))
    print("  mean share of people who gave the same answer, all cases: " + ", ".join(f"{m} {v:.0%}" for m, v in r["mean_share_of_people_who_agree"].items()))
    print(f"  the author's own labels against the consensus: {full_rate(r['author_agrees_with_consensus'])}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--json", type=Path, help="also save every number here")
    a = p.parse_args()
    try:
        report = evaluate(people(a.files, {c["id"] for c in read("cases.json")["cases"]}))
    except (Bad, OSError, ValueError) as err:
        raise SystemExit(f"Not scored. {err}") from err
    show(report)
    if a.json:
        a.json.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
