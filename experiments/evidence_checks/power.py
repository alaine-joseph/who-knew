"""How often would the larger study find a real effect? Uses the study's own matching and test, on invented answers with assumed error rates.

    python -m experiments.evidence_checks.power > experiments/evidence_checks/results/power.json
"""
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from statistics import NormalDist

import numpy as np

from experiments.evidence_checks.stats import balanced_error, by_cluster, equal_coverage, sign_flip

STUDIES = 400
DAMAGED = 0.6  # share of the cases
LOST = 0.05  # cases on which the labellers don't agree
ACCUSED = 0.05  # healthy reports that a first answer calls damaged
NEUTRAL = 0.2  # errors that a plain second look repairs
OBJECTS = {"missed": 0.88, "accused": 0.1, "right, damaged": 0.3, "right, healthy": 0.25}  # how often the checks object, roughly as on the build pairs
WRITER, SHARED = 0.6, 0.5  # spread between writers on the logit scale, and how alike the two models' errors are
# What a second look with objections does: errors it repairs, healthy reports it turns into accusations, answers it hands over
EFFECTS = {"none: same as a plain second look": (NEUTRAL, 0.01, 0.0), "only more suspicious": (0.5, 0.2, 0.0),
           "repairs half": (0.5, 0.03, 0.05), "repairs three quarters": (0.75, 0.03, 0.05)}


def second_look(r, wrong, where, repair, spoil, hand=0.0):
    """Errors after a second look at `where`, and what was handed over."""
    u = r.random(len(wrong))
    after = np.where(where, np.where(wrong, u >= repair, u < spoil), wrong)
    return after, where & (r.random(len(wrong)) < hand)


def study(r, cases: int, writers: int, miss: float, effect: tuple) -> dict:
    writer = np.arange(cases) % writers
    damaged = r.random(cases) < DAMAGED
    kept = r.random(cases) >= LOST
    writer, damaged = writer[kept], damaged[kept]
    n, repair, spoil, hand = len(writer), *effect
    normal = NormalDist()
    pull, skill = r.normal(0, WRITER, writers)[writer], r.normal(0, 0.1, writers)[writer]
    case = r.normal(size=n)
    diff = {b: [np.zeros(n), np.zeros(n)] for b in ("twice", "same budget")}
    handed = 0.0
    for _ in range(2):  # the two small models
        own = np.sqrt(SHARED) * case + np.sqrt(1 - SHARED) * r.normal(size=n)
        cut = np.where(damaged, normal.inv_cdf(miss), normal.inv_cdf(ACCUSED))
        wrong = own < cut + pull * 0.55  # 0.55 turns the logit spread into a probit one
        sure = np.round((np.where(wrong, 72, 86) + r.normal(0, 10, n)) / 5) * 5
        p = np.select([wrong & damaged, wrong, damaged], [OBJECTS["missed"], OBJECTS["accused"], OBJECTS["right, damaged"]], OBJECTS["right, healthy"])
        objected = r.random(n) < p
        system = second_look(r, wrong, objected, np.clip(repair + skill, 0, 1), np.where(damaged, 0.01, spoil), hand)
        least = np.zeros(n, bool)
        least[np.lexsort((r.random(n), sure))[:objected.sum()]] = True
        handed += system[1].mean() / 2
        for name, where in (("twice", np.ones(n, bool)), ("same budget", least)):
            other = second_look(r, wrong, where, NEUTRAL, 0.01)
            a, b, _ = equal_coverage((sure, ~system[1]), (sure, ~other[1]))
            d = (a * (system[0] & ~system[1]) - b * other[0]) / 2
            diff[name][0] += d * damaged
            diff[name][1] += d * ~damaged
    out = {"handed": handed <= 0.15, "miss only": True, "balanced": True, "accusations": True}
    for missed, accused in diff.values():
        both = balanced_error(missed, accused, damaged)
        out["miss only"] &= missed.sum() < 0 and sign_flip(missed, writer) < 0.05
        out["balanced"] &= both.sum() < 0 and sign_flip(both, writer) < 0.05 and missed.sum() < 0
        rate, size = by_cluster(accused, writer), by_cluster(~damaged, writer)
        mean = rate.sum() / size.sum()
        error = np.sqrt(writers / (writers - 1) * np.sum((rate - mean * size) ** 2)) / size.sum()
        out["accusations"] &= mean + 1.645 * error < 0.10
    return out | {"all": out["balanced"] and out["accusations"] and out["handed"]}


def one(setting: tuple) -> dict:
    cases, writers, miss, name = setting
    r = np.random.default_rng([cases, writers, round(miss * 100), list(EFFECTS).index(name)])
    runs = [study(r, cases, writers, miss, EFFECTS[name]) for _ in range(STUDIES)]
    return {"cases": cases, "writers": writers, "missed by a first answer": miss, "effect": name} | {
        k: round(float(np.mean([x[k] for x in runs])), 3) for k in runs[0]}


def main() -> None:
    settings = list(product((150, 300), (6, 15, 30), (0.05, 0.10, 0.16), EFFECTS))
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(one, settings))
    print(json.dumps({"studies per row": STUDIES, "meaning": "share of simulated studies that met each criterion", "rows": rows}, indent=1))


if __name__ == "__main__":
    main()
