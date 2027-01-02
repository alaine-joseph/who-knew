"""Score predictions. Development results on the author's own labels, whatever they look like.

    python -m experiments.evidence_checks.score feasibility [--folder DIR] [--nli DIR]
"""
import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

from evals.nli import entailment
from experiments.evidence_checks.data import FROM_RULES, VERDICTS, side
from experiments.evidence_checks.run import HERE, part
from experiments.evidence_checks.stats import balanced_error, equal_coverage, rate_interval, sign_flip
from whoknew import compare, meaning

SMALL = ("claude-small", "gpt-small")
BASELINES = ("twice, same budget", "twice")
LIMITS = {"added_accusations": 0.10, "handed_over": 0.15, "misses_to_work_with": 10}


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
        """One run of one system, in the order of the cases."""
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


def macro_f1(truth, said) -> float:
    scores = []
    for v in sorted(set(truth)):
        hit = np.sum((truth == v) & (said == v))
        scores.append(2 * hit / (np.sum(truth == v) + np.sum(said == v)))
    return float(np.mean(scores))


def describe(c: Cases, t: dict) -> dict:
    """Every rate says what it is a share of. Abstentions stay in the denominator, except for accuracy among answers."""
    healthy, answered, right = ~c.damaged, t["answered"], np.where(c.damaged, t["said"] == "damaged", t["said"] == "healthy")
    out = {"answered, of all": share(answered, np.ones_like(healthy)), "answered, of damaged": share(answered, c.damaged),
           "answered, of healthy": share(answered, healthy), "answered, of damaged critical": share(answered, c.critical),
           "missed, of damaged": share(t["missed"], c.damaged), "missed, of damaged critical": share(t["missed"], c.critical),
           "accused, of healthy": share(t["accused"], healthy), "right side, of all": share(right, np.ones_like(healthy)),
           "right side, of answered": share(right, answered)}
    if all(t["verdict"]):
        out |= {"exact verdict, of all": float(np.mean(t["verdict"] == c.label)), "macro F1": macro_f1(c.label, t["verdict"])}
    r = t["rows"]
    if "usd" in r[0]:
        quotes = sum(x["quotes"] for x in r)
        out |= {"quotes authentic, of quotes given": sum(x["quotes_authentic"] for x in r) / quotes if quotes else 0.0}
    out = {k: pct(v) for k, v in out.items()}
    if "usd" in r[0]:
        out |= {k: round(sum(x[k] for x in r), 6) for k in ("calls", "input_tokens", "output_tokens", "usd")}
        out |= {"seconds, median": float(np.median([x["seconds"] for x in r])), "seconds, 95th percentile": float(np.quantile([x["seconds"] for x in r], 0.95))}
    return out


def against(c: Cases, a: list[dict], b: list[dict]) -> dict:
    """a minus b at equal coverage. a and b are lists of runs, or of models and runs; each pair is matched on its own, then averaged."""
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
    healthy = ~c.damaged
    balanced = balanced_error(missed, accused, c.damaged)
    low, high = rate_interval(missed, c.damaged, c.group)
    low2, high2 = rate_interval(accused, healthy, c.group)
    return {k: round(float(np.mean(v)), 1) for k, v in sides.items()} | {
        "difference in missed, points": pct(missed.sum() / c.damaged.sum()), "interval of missed": [pct(low), pct(high)],
        "difference in accused, points": pct(accused.sum() / healthy.sum()), "interval of accused": [pct(low2), pct(high2)],
        "difference in balanced error, points": pct(balanced.sum()), "p of balanced error, exploratory": round(sign_flip(balanced, c.group), 4)}


def average(ds: list[dict]) -> dict:
    return {k: round(float(np.mean([d[k] for d in ds])), 6) for k in ds[0]} | {"runs": len(ds)}


def verdict(pooled: dict, tables: dict) -> dict:
    """The go or no-go rule of PROTOCOL.md, written before any model was asked."""
    first = [t for (s, m, _), t in tables.items() if s == "once" and m in SMALL]
    runs = len(first) / len(SMALL)
    misses = sum(t["missed"].sum() for t in first) / runs
    handed = float(np.mean([1 - t["answered"].mean() for (s, m, _), t in tables.items() if s == "checked" and m in SMALL]))
    tests = {
        "enough misses to work with": bool(misses >= LIMITS["misses_to_work_with"]),
        "lower balanced error than both ways of asking twice": all(pooled[b]["difference in balanced error, points"] < 0 for b in BASELINES),
        "fewer misses than both ways of asking twice": all(pooled[b]["difference in missed, points"] < 0 for b in BASELINES),
        "at most 10 points more wrong accusations": all(pooled[b]["difference in accused, points"] < 100 * LIMITS["added_accusations"] for b in BASELINES),
        "at most 15% handed to a person": handed <= LIMITS["handed_over"]}
    return {"misses in the first answers of both small models, per run": round(float(misses), 1), "handed over, %": pct(handed), "tests": tests,
            "go": all(tests.values())}


def support_sheet(rows: list[dict], cases: list[dict], path: Path, n: int = 60) -> None:
    """Authentic quotes for a person to judge, without the system's name or the label. Real words can still prove nothing."""
    by = {c["id"]: c for c in cases}
    unique = {(r["case"], r["verdict"], r["report_quote"]): r for r in rows
              if r["report_quote"] and r["quotes"] == r["quotes_authentic"] and r["verdict"] != "UNSURE"}
    chosen = random.Random(1).sample(sorted(unique), min(n, len(unique)))
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("case", "warning", "verdict", "quoted words of the report", "Do these words support the verdict? yes / partly / no"))
        w.writerows((c, by[c]["warning"], v, q, "") for c, v, q in chosen)


def score(cases: list[dict], rows: list[dict], critical: set[int], extra: dict[str, list[dict]]) -> dict:
    c, runs = Cases(cases, critical), defaultdict(list)
    for r in rows:
        runs[r["system"], r["model"], r["run"]].append(r)
    tables = {k: c.table(v) for k, v in runs.items()}
    others = {k: c.table(v) for k, v in extra.items()}

    def of(system: str, models) -> list[dict]:
        return [tables[k] for k in sorted(tables) if k[0] == system and k[1] in models]

    systems = {name: describe(c, t) for name, t in others.items()}
    for s, m in dict.fromkeys((s, m) for s, m, _ in tables):
        systems[f"{m}, {s}"] = average([describe(c, t) for t in of(s, (m,))])
    pooled = {b: against(c, of("checked", SMALL), of(b, SMALL)) for b in (*BASELINES, "once")}
    pairs = {f"{m}: checked against {b}": against(c, of("checked", (m,)), of(b, (m,))) for m in {k[1] for k in tables} for b in (*BASELINES, "once")}
    for vendor in ("claude", "gpt"):
        small, large = of("checked", (f"{vendor}-small",)), of("once", (f"{vendor}-large",))
        if small and large:
            pairs[f"{vendor}-small checked against {vendor}-large once"] = against(c, small, [large[i % len(large)] for i in range(len(small))])
    for s in sorted({k[0] for k in tables if k[0].startswith("checked,")}):
        pairs[f"small models: checked against {s}"] = against(c, of("checked", SMALL), of(s, SMALL))
    for name, t in others.items():
        once = of("once", SMALL)
        pairs[f"small models once against {name}"] = against(c, once, [t] * len(once))
    changed = {m: pct(np.mean([a["said"] != b["said"] for a, b in zip(of("once", (m,)), of("once", (m,))[1:])])) for m in SMALL}
    return {"what this is": "Development results on the author's own labels. Not independent validation",
            "cases": {"all": len(c.ids), "warnings": len(set(c.group)), "damaged": int(c.damaged.sum()), "damaged critical": int(c.critical.sum()),
                      "labels": {v: int(np.sum(c.label == v)) for v in VERDICTS if np.any(c.label == v)}},
            "systems": systems, "small models together, checked against": pooled, "pairs": dict(sorted(pairs.items())),
            "side changed between two runs, %": changed, "decision": verdict(pooled, tables)}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("part", choices=("build", "resolution", "feasibility"))
    p.add_argument("--folder", type=Path)
    p.add_argument("--nli", type=Path, help="folder of the entailment model, see evals/nli.py")
    a = p.parse_args()
    folder, cases = a.folder or HERE / "results" / a.part, part(a.part)
    rows = [json.loads(x) for x in (folder / "predictions.jsonl").read_text(encoding="utf-8").splitlines()]
    critical = set(json.loads((HERE / "critical.json").read_text(encoding="utf-8"))["groups"]) if a.part == "feasibility" else set()
    extra = {"rules": rules(cases)} | ({"entailment": entails(cases, a.nli)} if a.nli else {})
    result = score(cases, rows, critical, extra)
    (folder / "scores.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    support_sheet(rows, cases, folder / "support.csv")
    print(json.dumps({k: result[k] for k in ("cases", "decision")}, indent=1))


if __name__ == "__main__":
    main()
