"""Follow each warning up the chain and say what each layer did to it."""
import math
import re
from dataclasses import dataclass, field

from . import text as t

INTACT, SOFTENED, REVERSED, SILENT = "INTACT", "SOFTENED", "REVERSED", "SILENT"
MATCH = 0.3  # share of the warning's topic, weighted by rarity, that a sentence must carry (or two topic words)
ALIKE = 0.33  # sentence-vector similarity that counts as the same subject; unrelated pairs stay below 0.30
SAME = 0.6  # similarity needed when a warning has no consequence, number or instruction to check for
REFERS_BACK = re.compile(r"(?:the result|this|that|these|those)\b", re.IGNORECASE)


@dataclass
class Layer:
    who: str
    text: str


@dataclass
class Step:
    who: str
    verdict: str
    lost: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)


@dataclass
class Warning_:
    who: str
    text: str
    steps: list[Step]

    @property
    def died(self) -> Step | None:
        """The first layer after which nobody higher up had the whole warning."""
        last_good = max((i for i, s in enumerate(self.steps) if s.verdict == INTACT), default=-1)
        return self.steps[last_good + 1] if last_good + 1 < len(self.steps) else None

    @property
    def question(self) -> str | None:
        """What the person at the top should ask."""
        d = self.died
        if d is None:
            return None
        if d.verdict == SILENT:
            ask = f"This is missing from the next report up ({d.who}). Was it dealt with, or just not passed on?"
        elif d.verdict == REVERSED:
            ask = f"The next report up ({d.who}) says go ahead. What changed, and does the person who raised it agree?"
        else:
            ask = f"The next report up ({d.who}) leaves out {_join(d.lost)}. Why?"
        return f'"{self.text}" ({self.who}) {ask}'


def _join(xs: list[str]) -> str:
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def parse(document: str) -> list[Layer]:
    """`## Name` headings, bottom of the organisation first."""
    parts = re.split(r"(?m)^##\s+(.+?)\s*$", document)
    return [Layer(w.strip(), b.strip()) for w, b in zip(parts[1::2], parts[2::2])]


def warnings_in(text: str) -> list[str]:
    found, previous = [], ""
    for s in t.sentences(text):
        if not t.says_go(s) and (t.level(s) >= 2 or t.says_stop(s) or (t.level(s) == 1 and t.numbers(s))):
            # "The result would be a catastrophe" says nothing about what: carry the sentence before it.
            if previous and (len(t.topics(s)) < 2 or REFERS_BACK.match(s)):
                if found and found[-1] == previous:
                    found.pop()
                s = f"{previous} {s}"
            found.append(s)
        previous = s
    return found


def compare(warning: str, report: str, weight=lambda term: 1.0, alike=lambda a, b: 0.0) -> Step:
    about = t.topics(warning)
    total = sum(map(weight, about)) or 1.0
    lines = t.sentences(report)

    def carried(s: str) -> float:
        return sum(map(weight, about & t.topics(s))) / total

    hits = [s for s in lines if carried(s) >= MATCH or len(about & t.topics(s)) >= 2 or alike(warning, s) >= ALIKE]
    go = [s for s in lines if t.says_go(s) and (carried(s) >= MATCH / 2 or alike(warning, s) >= ALIKE)]
    asked = t.says_stop(warning)
    if asked and go and not any(t.says_stop(s) for s in hits):
        return Step("", REVERSED, ["the objection"], go[:1])
    if not hits:
        return Step("", SILENT, ["everything"], [])
    if not (t.level(warning) >= 2 or asked or t.numbers(warning)) and max(alike(warning, s) for s in hits) < SAME:
        return Step("", SILENT, ["everything"], [])  # same subject, but nothing shows the warning itself is there
    lost = []
    if t.level(warning) > max(map(t.level, hits)):
        lost.append("how bad it could get")
    if t.numbers(warning) and not t.numbers(warning) & set().union(*map(t.numbers, hits)):
        lost.append("the number")
    if asked and not any(t.says_stop(s) for s in hits):
        lost.append("what to do about it")
    if not t.HEDGE.search(warning) and all(t.HEDGE.search(s) for s in hits):
        lost.append("the certainty")
    return Step("", SOFTENED if lost else INTACT, lost, hits[:2])


def trace(layers: list[Layer], alike=lambda a, b: 0.0) -> list[Warning_]:
    """Every warning first raised at any layer but the top, checked against every layer above it."""
    all_sentences = [t.topics(s) for layer in layers for s in t.sentences(layer.text)]

    def weight(term: str) -> float:
        return math.log(1 + len(all_sentences) / (1 + sum(term in s for s in all_sentences)))

    out: list[Warning_] = []
    for i, layer in enumerate(layers[:-1]):
        for w in warnings_in(layer.text):
            # Skip a warning that only repeats one already being followed from lower down.
            if any(compare(old.text, w, weight, alike).verdict in (INTACT, SOFTENED) for old in out if old.who != layer.who):
                continue
            steps = []
            for above in layers[i + 1:]:
                step = compare(w, above.text, weight, alike)
                step.who = above.who
                steps.append(step)
            out.append(Warning_(layer.who, w, steps))
    return out
