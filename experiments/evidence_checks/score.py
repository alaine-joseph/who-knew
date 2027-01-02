"""Score the local models. Development results on the author's own labels, whatever they look like.

    python -m experiments.evidence_checks.score build|resolution|feasibility [--folder DIR] [--nli DIR]
    python -m experiments.evidence_checks.score evaluation1                      beside the archived Claude answers
"""
import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

from evals import evaluate
from evals.nli import entailment
from experiments.evidence_checks.data import FROM_RULES, VERDICTS, side
from experiments.evidence_checks.local import HERE
from experiments.evidence_checks.run import SMALL, part
from experiments.evidence_checks.stats import balanced_error, equal_coverage, interval, ranks_right_above_wrong, sign_flip
from whoknew import compare, meaning

BASELINES = ("twice, same budget", "twice")
LIMITS = {"errors to work with": 10, "added accusations, points": 10, "added misses, points": 0, "handed over, %": 15}


def rules(cases: list[dict]) -> list[dict]:
    alike = meaning.load()
    return [{"case": c["id"], "verdict": FROM_RULES[compare(c["warning"], c["report"], alike=alike).verdict], "confidence": 50} for c in cases]


def entails(cases: list[dict], folder: Path) -> list[dict]:
    """Two-way only: healthy or damaged. The cut for each warning comes from the pairs of all the other warnings."""
    value = entailment(folder)
    v = np.array([value(c["warning"], c["report"]) for c in cases])
    healthy, group = np.array([side(c["label"]) == "healthy" for c in cases]), np.array([c["group"] for c in cases])
    out = []
    for i, c in enumerate(cases):
        rest = group != group[i]
        cut = max(np.arange(1, 100) / 100, key=lambda t: np.mean(v[rest & healthy] >= t) + np.mean(v[rest & ~healthy] < t))
        out.append({"case": c["id"], "side": "healthy" if v[i] >= cut else "damaged", "confidence": float(abs(v[i] - cut))})
    return out


class Cases:
    def __init__(self, cases: list[dict], critical: set[int]):
        self.ids = [c["id"] for c in cases]
        self.label = np.array([c["label"] for c in cases])
        self.damaged = np.array([side(c["label"]) == "damaged" for c in cases])
        self.critical = self.damaged & np.array([c["group"] in critical for c in cases])
        self.group = np.array([c["group"] for c in cases])

    def table(self, rows: list[dict]) -> dict:
        """One system's answers in the order of the cases."""
        at = {r["case"]: r for r in rows}
        if set(at) != set(self.ids) or len(rows) != len(self.ids):
            raise ValueError("a system must have exactly one answer for every case")
        rows = [at[i] for i in self.ids]
        said = np.array([r.get("side") or side(r["verdict"]) for r in rows])
        return {"said": said, "verdict": np.array([r.get("verdict", "") for r in rows]), "answered": said != "unsure",
                "confidence": np.array([r["confidence"] for r in rows], float), "missed": self.damaged & (said == "healthy"),
                "accused": ~self.damaged & (said == "damaged"), "rows": rows}


def pct(x) -> float:
    return round(100 * float(x), 1)


def share(mask, of, weight=1.0) -> float:
    return float(np.sum(mask * of * weight) / max(np.sum(of), 1))


def points(x) -> list[float] | None:
    return None if x is None else [pct(v) for v in x]


def rate(hit, of, group) -> dict:
    """A share with its numerator, its denominator and an interval that draws whole warnings again."""
    hit, of = np.asarray(hit) & np.asarray(of), np.asarray(of)
    n = int(of.sum())
    return {"k": int(hit.sum()), "n": n, "%": pct(hit.sum() / n) if n else None, "interval": points(interval((hit, of), group, lambda k, m: k / m)) if n else None}


def per_verdict(c: Cases, verdict) -> dict:
    """Precision, recall and F1 of each verdict that occurs among the labels."""
    out = {}
    for v in (v for v in VERDICTS if np.any(c.label == v)):
        hit, said, true = int(np.sum((c.label == v) & (verdict == v))), int(np.sum(verdict == v)), int(np.sum(c.label == v))
        out[v] = {"right": hit, "said": said, "true": true, "precision %": pct(hit / said) if said else None, "recall %": pct(hit / true), "F1 %": pct(2 * hit / (said + true))}
    return out


def describe(c: Cases, t: dict) -> dict:
    """Every rate says what it is a share of. Abstentions stay in the denominator, except in "of answered" and in precision."""
    healthy, answered, every, g = ~c.damaged, t["answered"], np.ones_like(c.damaged), c.group
    caught, cleared = c.damaged & (t["said"] == "damaged"), healthy & (t["said"] == "healthy")
    right = caught | cleared
    error = interval((t["missed"], c.damaged, t["accused"], healthy), g, lambda m, d, a, h: (m / d + a / h) / 2)
    out = {"balanced error": {"%": pct((t["missed"].sum() / c.damaged.sum() + t["accused"].sum() / healthy.sum()) / 2), "interval": points(error)},
           "missed, of damaged": rate(t["missed"], c.damaged, g), "accused, of healthy": rate(t["accused"], healthy, g),
           "missed, of damaged critical": rate(t["missed"], c.critical, g), "answered, of all": rate(answered, every, g),
           "answered, of damaged": rate(answered, c.damaged, g), "answered, of healthy": rate(answered, healthy, g),
           "answered, of damaged critical": rate(answered, c.critical, g), "damage caught (recall), of damaged": rate(caught, c.damaged, g),
           "really damaged (precision), of called damaged": rate(caught, t["said"] == "damaged", g),
           "right side, of all": rate(right, every, g), "right side, of answered": rate(right, answered, g)}
    if all(t["verdict"]):
        verdicts = per_verdict(c, t["verdict"])
        out |= {"exact verdict, of all": rate(t["verdict"] == c.label, every, g), "macro F1 %": round(float(np.mean([v["F1 %"] for v in verdicts.values()])), 1),
                "each verdict": verdicts}
    r = t["rows"]
    if "calls" in r[0]:
        quoted = np.array([x["quote_authentic"] is not None for x in r])
        real, seconds = np.array([bool(x["quote_authentic"]) for x in r]), [x["seconds"] for x in r]
        auc = ranks_right_above_wrong(t["confidence"][answered], right[answered])
        out |= {"quote authentic, of quotes given": rate(real, quoted, g), "chance that confidence ranks a right answer above a wrong one": auc and round(auc, 2)}
        out |= {k: round(sum(x[k] for x in r)) for k in ("calls", "input_tokens", "output_tokens", "seconds")}
        out |= {"seconds per case, median": round(float(np.median(seconds)), 1), "seconds per case, 95th percentile": round(float(np.quantile(seconds, 0.95)), 1)}
    return out


def against(c: Cases, a: list[dict], b: list[dict]) -> dict:
    """a minus b at equal coverage. a and b are lists over models. Each model is matched on its own, then averaged."""
    missed, accused, sides = np.zeros(len(c.ids)), np.zeros(len(c.ids)), defaultdict(list)
    for x, y in zip(a, b, strict=True):
        wx, wy, n = equal_coverage((x["confidence"], x["answered"]), (y["confidence"], y["answered"]))
        missed += (wx * x["missed"] - wy * y["missed"]) / len(a)
        accused += (wx * x["accused"] - wy * y["accused"]) / len(a)
        sides["answers kept by both"].append(n)
        for who, t, w in (("first", x, wx), ("second", y, wy)):
            sides[f"{who}: missed, of damaged"].append(pct(share(t["missed"], c.damaged, w)))
            sides[f"{who}: accused, of healthy"].append(pct(share(t["accused"], ~c.damaged, w)))
            sides[f"{who}: kept, of damaged"].append(pct(share(1, c.damaged, w)))
            sides[f"{who}: kept, of healthy"].append(pct(share(1, ~c.damaged, w)))
            sides[f"{who}: kept, of damaged critical"].append(pct(share(1, c.critical, w)))
            sides[f"{who}: missed, of damaged critical"].append(pct(share(t["missed"], c.critical, w)))
    healthy, balanced = ~c.damaged, balanced_error(missed, accused, c.damaged)
    return {k: round(float(np.mean(v)), 1) for k, v in sides.items()} | {
        "difference in missed, points": pct(missed.sum() / c.damaged.sum()), "interval of missed": points(interval((missed, c.damaged), c.group, np.divide)),
        "difference in accused, points": pct(accused.sum() / healthy.sum()), "interval of accused": points(interval((accused, healthy), c.group, np.divide)),
        "difference in balanced error, points": pct(balanced.sum()),
        "interval of balanced error": points(interval((missed, c.damaged, accused, healthy), c.group, lambda m, d, a, h: (m / d + a / h) / 2)),
        "p of balanced error, exploratory": round(sign_flip(balanced, c.group), 4)}


def decide(pooled: dict, tables: dict) -> dict:
    """The rule of PROTOCOL.md, written before the feasibility pairs were run."""
    first = [tables["once", m] for m in SMALL]
    errors = int(sum(t["missed"].sum() + t["accused"].sum() for t in first))
    handed = pct(np.mean([1 - tables["checked", m]["answered"].mean() for m in SMALL]))
    least = {k: max(pooled[b][f"difference in {k}, points"] for b in BASELINES) for k in ("balanced error", "missed", "accused")}
    tests = {"enough errors to work with": errors >= LIMITS["errors to work with"],
             "lower balanced error than both ways of asking twice": least["balanced error"] < 0,
             "doesn't miss more than either": least["missed"] <= LIMITS["added misses, points"],
             "at most 10 points more accusations than either": least["accused"] < LIMITS["added accusations, points"],
             "at most 15% handed to a person": handed <= LIMITS["handed over, %"]}
    return {"wrong first answers of both small models": errors, "handed over, %": handed, "tests": tests, "all hold": all(tests.values())}


def score(cases: list[dict], rows: list[dict], critical: set[int], extra: dict[str, list[dict]]) -> dict:
    c, by = Cases(cases, critical), defaultdict(list)
    for r in rows:
        by[r["system"], r["model"]].append(r)
    tables, others = {k: c.table(v) for k, v in by.items()}, {k: c.table(v) for k, v in extra.items()}

    def of(system: str) -> list[dict]:
        return [tables[system, m] for m in SMALL]
    rivals = (*BASELINES, "once", *(s for s, m in tables if s.startswith("checked,") and m == SMALL[0]))
    pooled = {b: against(c, of("checked"), of(b)) for b in rivals}
    pooled |= {name: against(c, of("checked"), [t] * len(SMALL)) for name, t in others.items()}
    larger = {m: t for (s, m), t in tables.items() if s == "once" and m not in SMALL}
    pooled |= {f"{m}, once": against(c, of("checked"), [t] * len(SMALL)) for m, t in larger.items()}
    return {"what this is": "Development results of local models on the author's own labels. Not independent validation",
            "cases": {"all": len(c.ids), "warnings": len(set(c.group)), "damaged": int(c.damaged.sum()), "damaged critical": int(c.critical.sum()),
                      "labels": {v: int(np.sum(c.label == v)) for v in VERDICTS if np.any(c.label == v)}},
            "systems": {k: describe(c, t) for k, t in others.items()} | {f"{m}, {s}": describe(c, t) for (s, m), t in tables.items()},
            "small models together, checked against": pooled,
            "each small model, checked against": {m: {b: against(c, [tables["checked", m]], [tables[b, m]]) for b in (*BASELINES, "once")} for m in SMALL},
            "decision": decide(pooled, tables)}


def beside_the_archive(rows: list[dict]) -> dict:
    """Same cases, same question, same people's answers as evaluation 1. Nothing was tuned on them for the local models."""
    votes = json.loads((HERE.parent.parent / "evaluation/results/v1.json").read_text(encoding="utf-8"))["primary"]["consensus"]["labels"]
    truth = {i: y for i, y in votes.items() if y in evaluate.CLASSES}
    key, groups = evaluate.read("key.json")["cases"], defaultdict(list)
    for i in truth:
        groups[key[i]["warning_group"]].append(i)
    answers = {f"archived: {k}": v["answers"] for k, v in evaluate.read("predictions.json").items()}
    for r in rows:
        answers.setdefault(f"local: {r['model']}", {})[r["case"]] = r["verdict"]
    out = {}
    for name, a in answers.items():
        s = evaluate.score(a, truth, groups)
        out[name] = {"right, of 38": None if s["binary"] else sum(a[i] == y for i, y in truth.items()), "macro F1 %": None if s["binary"] else pct(s["macro_f1"]["value"]),
                     "damaged called fine": s["false_negative_rate"]["k"], "healthy accused": s["false_positive_rate"]["k"],
                     "unsure": s["abstention"]["k"], "balanced accuracy, %": pct(s["balanced_accuracy"]["value"])}
    return {"what this is": "One question, asked once. The cases are public now, so a newer model may have seen them", "cases": len(truth),
            "healthy": sum(y == "INTACT" for y in truth.values()), "damaged": sum(y != "INTACT" for y in truth.values()), "methods": out}


def support_sheet(rows: list[dict], cases: list[dict], path: Path, n: int = 60) -> None:
    """Authentic quotes for a person to judge, without the system's name or the label. Real words can still prove nothing."""
    by = {c["id"]: c for c in cases}
    unique = sorted({(r["case"], r["verdict"], r["report_quote"]) for r in rows if r["quote_authentic"] and r["verdict"] != "UNSURE"})
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("case", "warning", "verdict", "quoted words of the report", "Do these words support the verdict? yes / partly / no"))
        w.writerows((c, by[c]["warning"], v, q, "") for c, v, q in random.Random(1).sample(unique, min(n, len(unique))))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("part", choices=("build", "resolution", "feasibility", "evaluation1"))
    p.add_argument("--folder", type=Path)
    p.add_argument("--nli", type=Path, help="folder of the entailment model, see evals/nli.py")
    a = p.parse_args()
    folder, cases = a.folder or HERE / "results" / a.part, part(a.part)
    rows = [json.loads(x) for f in sorted(folder.glob("predictions-*.jsonl")) for x in f.read_text(encoding="utf-8").splitlines()]
    if a.part == "evaluation1":
        result = beside_the_archive(rows)
    else:
        critical = set(json.loads((HERE / "critical.json").read_text(encoding="utf-8"))["groups"]) if a.part == "feasibility" else set()
        result = score(cases, rows, critical, {"rules": rules(cases)} | ({"entailment": entails(cases, a.nli)} if a.nli else {}))
        support_sheet(rows, cases, folder / "support.csv")
        if a.part != "feasibility":  # the rule of the protocol is for the main part only
            del result["decision"]
    (folder / "scores.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result.get("decision") or result.get("methods") or {k: v["balanced error"] for k, v in result["systems"].items()}, indent=1))


if __name__ == "__main__":
    main()
