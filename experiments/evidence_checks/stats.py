"""The comparison rules, in one place. The scores and the power simulation use the same functions."""
import itertools

import numpy as np

SIGNS = 4000


def keep(confidence, answered, n: float) -> np.ndarray:
    """How much of each answer stays when only the n most confident may. Equal confidence shares the last places equally, so order can't matter."""
    confidence, answered = np.asarray(confidence, float), np.asarray(answered, bool)
    out, left = np.zeros(len(answered)), float(n)
    for level in np.unique(confidence[answered])[::-1]:
        here = answered & (confidence == level)
        out[here] = min(1.0, left / here.sum())
        left -= out[here].sum()
        if left <= 1e-9:
            break
    return out


def equal_coverage(a: tuple, b: tuple) -> tuple[np.ndarray, np.ndarray, int]:
    """a and b are (confidence, answered) for the same cases. Both are cut to the number that the one with fewer answers has."""
    n = int(min(np.sum(a[1]), np.sum(b[1])))
    return keep(*a, n), keep(*b, n), n


def balanced_error(missed, accused, damaged) -> np.ndarray:
    """Each case's part of the mean of the two error rates. Misses alone would reward a system that only became more suspicious."""
    return (np.asarray(missed) / np.sum(damaged) + np.asarray(accused) / np.sum(~damaged)) / 2


def by_cluster(values, clusters) -> np.ndarray:
    _, index = np.unique(clusters, return_inverse=True)
    return np.bincount(index, weights=np.asarray(values, float))


def sign_flip(differences, clusters, seed: int = 0) -> float:
    """Two-sided test that flips whole clusters, because cases from one writer or one warning aren't independent."""
    d = by_cluster(differences, clusters)
    if not np.any(d):
        return 1.0
    if len(d) <= 12:
        signs = np.array(list(itertools.product((1, -1), repeat=len(d))))
        return float(np.mean(np.abs(signs @ d) >= abs(d.sum()) - 1e-9))
    signs = np.random.default_rng(seed).choice((1, -1), (SIGNS, len(d)))
    return float((1 + np.sum(np.abs(signs @ d) >= abs(d.sum()) - 1e-9)) / (SIGNS + 1))


def rate_interval(values, members, clusters, level: float = 0.95, seed: int = 0) -> tuple[float, float]:
    """Interval for sum(values) / sum(members), drawing whole clusters again."""
    v, m = by_cluster(values, clusters), by_cluster(members, clusters)
    pick = np.random.default_rng(seed).integers(0, len(v), (SIGNS, len(v)))
    below = m[pick].sum(1)
    rates = v[pick].sum(1)[below > 0] / below[below > 0]
    return tuple(float(x) for x in np.quantile(rates, ((1 - level) / 2, (1 + level) / 2)))
