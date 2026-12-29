"""How far do other people agree with my labels, with each other and with the program?

    python -m evals.agreement labels/*.json     (files from docs/label.html)
"""
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from build_docs import to_label
from whoknew import compare, meaning

VERDICTS = ("INTACT", "SOFTENED", "REVERSED", "SILENT")


def kappa(a: list[str], b: list[str]) -> float:
    """Cohen's kappa: agreement beyond what chance would give. 1 is perfect, 0 is chance."""
    n = len(a)
    seen = sum(x == y for x, y in zip(a, b)) / n
    chance = sum(Counter(a)[v] * Counter(b)[v] for v in set(a) | set(b)) / n**2
    return 1.0 if chance == 1 else (seen - chance) / (1 - chance)


def compare_two(a: dict[str, str], b: dict[str, str]) -> tuple[int, int, float] | None:
    both = [k for k in a if a[k] in VERDICTS and b.get(k) in VERDICTS]
    if not both:
        return None
    x, y = [a[k] for k in both], [b[k] for k in both]
    return sum(p == q for p, q in zip(x, y)), len(both), kappa(x, y)


def alpha(items: list[list[str]]) -> float:
    """Krippendorff's alpha for categories: agreement of any number of people beyond chance. People may skip items. 1 is perfect, 0 is chance."""
    items = [Counter(v) for v in items if len(v) > 1]
    total = sum(items, Counter())
    n = sum(total.values())
    differ = sum((sum(c.values()) ** 2 - sum(k * k for k in c.values())) / (sum(c.values()) - 1) for c in items) / n if n else 0.0
    chance = (n * n - sum(k * k for k in total.values())) / (n * (n - 1)) if n > 1 else 0.0
    return 1.0 if chance == 0 else 1 - differ / chance


def main(files: list[str]) -> None:
    people = {Path(f).stem: json.loads(Path(f).read_text(encoding="utf-8"))["labels"] for f in files}
    cases, alike = to_label(), meaning.load()
    ids = [str(i) for i in range(len(cases))]
    if len(people) > 1:
        votes = [[p[i] for p in people.values() if p.get(i) in VERDICTS] for i in ids]
        print(f"{len(people)} people, without me and the program: Krippendorff's alpha {alpha(votes):.2f}\n")
    people["(author)"] = {i: c[2] for i, c in zip(ids, cases)}
    people["(program)"] = {i: compare(c[0], c[1], alike=alike).verdict for i, c in zip(ids, cases)}
    for a, b in combinations(people, 2):
        if found := compare_two(people[a], people[b]):
            print(f"{a:<20} {b:<20} same verdict {found[0]}/{found[1]}, kappa {found[2]:.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
