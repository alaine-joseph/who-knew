"""Score the hand-written cases. A verdict on a healthy warning can be right, unsure, or a false accusation. They are counted apart."""
from collections import Counter

from evals.cases import DEV, FRESH, HELD, REWORDED
from evals.fresh2 import FRESH2
from evals.fresh3 import FRESH3
from evals.fresh4 import FRESH4
from evals.fresh5 import FRESH5
from whoknew import INTACT, UNSURE, compare, meaning
from whoknew.text import level

# Real reports mention more than one problem. This one has nothing to do with any case.
UNRELATED = " Travel spending remains a concern and two office leases expire in autumn."
SETS = {
    "development": DEV, "same vocabulary": HELD, "reworded 1 (development)": REWORDED, "reworded 2 (seen)": FRESH,
    "reworded 3 (seen)": FRESH2, "reworded 4 (seen)": FRESH3, "reworded 5 (seen)": FRESH4, "reworded 6 (CLEAN: rules frozen before it)": FRESH5,
}


def score(cases, alike, show=False) -> Counter:
    n = Counter()
    for warning, report, want in cases:
        got = compare(warning, report, alike=alike).verdict
        n["exact"] += got == want
        n["exact unsure"] += got == want == UNSURE
        kind = "healthy" if want == INTACT else "damaged"
        n[kind] += 1
        n[f"{kind} {'unsure' if got == UNSURE else 'passed' if got == INTACT else 'flagged'}"] += 1
        n[f"{kind} keyword"] += level(report) == 0  # what a search for risk words does: flag a report that has none
        if show and got != want:
            print(f"  want {want:<9} got {got:<9} {report}")
    return n


def busy(cases):
    return [(warning, report + UNRELATED, want) for warning, report, want in cases]


def main():
    alike = meaning.load()
    for name, cases in SETS.items():
        print(name)
        n, b = score(cases, alike, show=True), score(busy(cases), alike)
        for label, c in (("alone", n), ("busy report", b)):
            print(f"  {label:<12} exact {c['exact']}/{len(cases)} | healthy: {c['healthy flagged']}/{c['healthy']} wrongly accused, {c['healthy unsure']} unsure"
                  f" | damaged: {c['damaged passed']}/{c['damaged']} called fine, {c['damaged unsure']} unsure"
                  f" | without the unsure ones: {c['exact'] - c['exact unsure']}/{len(cases) - c['healthy unsure'] - c['damaged unsure']} exact"
                  f" | keyword check: {c['healthy keyword']} accused, {c['damaged'] - c['damaged keyword']} called fine")
        print()


if __name__ == "__main__":
    main()
