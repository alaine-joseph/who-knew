"""How far do people agree beyond chance? Three standard measures. 1 is perfect and 0 is what chance would give."""
from collections import Counter


def kappa(a: list[str], b: list[str]) -> float:
    """Cohen's kappa, for two people who labelled the same items."""
    n = len(a)
    seen = sum(x == y for x, y in zip(a, b)) / n
    chance = sum(Counter(a)[v] * Counter(b)[v] for v in set(a) | set(b)) / n**2
    return 1.0 if chance == 1 else (seen - chance) / (1 - chance)


def fleiss(items: list[list[str]]) -> float | None:
    """Fleiss' kappa. Every item needs the same number of labels, so the caller leaves out items that somebody skipped."""
    if not items or len(items[0]) < 2 or len({len(v) for v in items}) > 1:
        return None
    n, counts = len(items[0]), [Counter(v) for v in items]
    seen = sum((sum(k * k for k in c.values()) - n) / (n * (n - 1)) for c in counts) / len(items)
    chance = sum((k / (n * len(items))) ** 2 for k in sum(counts, Counter()).values())
    return 1.0 if chance == 1 else (seen - chance) / (1 - chance)


def alpha(items: list[list[str]]) -> float | None:
    """Krippendorff's alpha for categories. Any number of people, and they may skip items."""
    counts = [Counter(v) for v in items if len(v) > 1]
    total = sum(counts, Counter())
    n = sum(total.values())
    if not n:
        return None
    differ = sum((sum(c.values()) ** 2 - sum(k * k for k in c.values())) / (sum(c.values()) - 1) for c in counts) / n
    chance = (n * n - sum(k * k for k in total.values())) / (n * (n - 1))
    return 1.0 if chance == 0 else 1 - differ / chance
