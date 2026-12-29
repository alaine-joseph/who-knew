from collections import Counter

from evals.cases import DEV, FRESH, HELD, REWORDED
from whoknew import INTACT, compare, meaning


def keyword_baseline(warning: str, report: str) -> bool:
    """What a dashboard search does: flag the report only if it contains no risk word at all."""
    from whoknew.text import level
    return level(report) == 0


# Real reports mention more than one problem. This one has nothing to do with any case.
UNRELATED = " Travel spending remains a concern and two office leases expire in autumn."


def score(cases, alike, show=False):
    right, lost_found, lost, false_alarm, base, base_false = Counter(), 0, 0, 0, 0, 0
    for warning, report, want in cases:
        got = compare(warning, report, alike=alike).verdict
        right[want] += got == want
        if want == INTACT:
            false_alarm += got != INTACT
            base_false += keyword_baseline(warning, report)
        else:
            lost += 1
            lost_found += got != INTACT
            base += keyword_baseline(warning, report)
        if show and got != want:
            print(f"  want {want:<9} got {got:<9} {report}")
    return right, Counter(c[2] for c in cases), lost_found, lost, false_alarm, base, base_false


def busy(cases):
    return [(warning, report + UNRELATED, want) for warning, report, want in cases]


def main():
    alike = meaning.load()
    for name, cases in (("development", DEV), ("same vocabulary", HELD), ("reworded (development)", REWORDED), ("reworded (fresh)", FRESH)):
        for label, group in ((name, cases), (f"{name}, report also mentions an unrelated problem", busy(cases))):
            print(label)
            right, n, found, lost, false_alarm, base, base_false = score(group, alike, show=group is cases)
            print("  exact verdict: " + ", ".join(f"{k} {right[k]}/{n[k]}" for k in n) + f" | total {sum(right.values())}/{len(group)}")
            print(f"  damaged warnings caught: {found}/{lost} (keyword check: {base}/{lost}), "
                  f"false alarms: {false_alarm}/{n[INTACT]} (keyword check: {base_false}/{n[INTACT]})\n")


if __name__ == "__main__":
    main()
