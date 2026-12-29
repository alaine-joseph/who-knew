"""Is one fact still in a summary? The rule was chosen on half of an independently labelled dataset and tested on the other half."""
import re

from . import text as t

KEPT = 0.6


def words(text: str) -> set[str]:
    return {t.stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in t.STOP and len(w) > 1}


def kept(fact: str, summary: list[str], alike) -> bool:
    """Mostly the share of the fact's words found anywhere in the summary, partly the closest sentence in meaning."""
    if not summary or not words(fact):
        return False
    share = len(words(fact) & set().union(*map(words, summary))) / len(words(fact))
    return 0.6 * share + 0.4 * max(alike(fact, s) for s in summary) >= KEPT
