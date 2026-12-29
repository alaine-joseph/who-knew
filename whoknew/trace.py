"""Follow each warning up the chain and say what each layer did to it."""
import math
import re
from dataclasses import dataclass, field

from . import text as t
from .measure import LOOK, NOTHING, Measure, measure, strongest

INTACT, SOFTENED, REVERSED, SILENT = "INTACT", "SOFTENED", "REVERSED", "SILENT"
UNSURE = "UNSURE"  # same subject in other words, and nothing in them plays it down: a person has to read both
SAID_FIXED = "SAID FIXED"  # this level says it was fixed, and nobody close to the work has recorded that
RESOLVED = "RESOLVED"  # somebody close to the work recorded a fix, so silence is fine
NO_REPORT = "NO REPORT"  # this level has written nothing since the warning
MATCH = 0.3  # share of the warning's topic, weighted by rarity, that a sentence must carry (or two topic words)
ALIKE = 0.33  # sentence-vector similarity that counts as the same subject; unrelated pairs stay below 0.30
SAME = 0.6  # similarity needed when a warning has no consequence, number or instruction to check for
CALM = 0.05  # how much closer a sentence must be to "going ahead" than to "there is a problem"
GOING_AHEAD = ("Everything is fine and going ahead as planned.", "It works well and is ready to use.", "It passed all checks.",
               "It has been approved and will start on Monday.", "It is safe and in good condition.", "The rollout continues as agreed.")
A_PROBLEM = ("There is a serious problem and it is dangerous.", "It is broken and must be stopped.", "We have some concerns and issues.",
             "We are looking into a problem.", "It needs repair or attention.", "It has failed and people could get hurt.",
             "This is a risk we are monitoring.")
GRAVE = 0.05  # how much closer a sentence must be to "serious harm" than to "a minor matter"
SERIOUS = ("This is dangerous and will cause serious harm.", "It is broken and must be stopped immediately.", "People could be killed.",
           "We will lose everything.", "It has completely failed and cannot be recovered.", "Someone is stealing our data.")
MINOR = ("There are some minor issues we are looking into.", "This is an area for improvement and is being managed.",
         "Routine maintenance is planned.", "We are reviewing it.", "A small inconsistency was noted.")
ANCHORS = (*GOING_AHEAD, *A_PROBLEM, *SERIOUS, *MINOR)
VERBATIM = 0.7  # similarity that means it was repeated nearly word for word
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
    measured: Measure = NOTHING


@dataclass
class Warning_:
    who: str
    text: str
    steps: list[Step]
    measured: Measure = NOTHING

    @property
    def died(self) -> Step | None:
        """The first layer after which nobody higher up had the whole warning."""
        heard = [s for s in self.steps if s.verdict != NO_REPORT]
        last_good = max((i for i, s in enumerate(heard) if s.verdict in (INTACT, RESOLVED)), default=-1)
        return heard[last_good + 1] if last_good + 1 < len(heard) else None

    @property
    def question(self) -> str | None:
        """What the person at the top should ask."""
        d = self.died
        if d is None:
            return None
        if d.verdict == SILENT:
            ask = f"This is missing from the next report up ({d.who}). Was it dealt with, or just not passed on?"
        elif d.verdict == SAID_FIXED:
            ask = f"The next report up ({d.who}) says it was fixed. Who close to the work confirmed that?"
        elif d.verdict == UNSURE:
            ask = f"The next report up ({d.who}) puts it in other words. Read both: is {_join(d.lost)} still clear?"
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
        if not t.says_go(s) and not t.says_fixed(s) and (t.level(s) >= 2 or t.says_stop(s) or (t.level(s) == 1 and t.numbers(s))):
            # "The result would be a catastrophe" says nothing about what: carry the sentence before it.
            if previous and (len(t.topics(s)) < 2 or REFERS_BACK.match(s)):
                if found and found[-1] == previous:
                    found.pop()
                s = f"{previous} {s}"
            found.append(s)
        previous = s
    return found


def lean(sentence: str, towards: tuple, away: tuple, alike) -> float:
    return max(alike(sentence, x) for x in towards) - max(alike(sentence, x) for x in away)


def grave(sentence: str, alike) -> bool:
    """Serious in tone, whatever words it uses, and not hedged."""
    return not t.HEDGE.search(sentence) and lean(sentence, SERIOUS, MINOR, alike) >= GRAVE


def plays_down(sentence: str, alike) -> bool:
    """A mild word, a hedge, or the tone of a minor matter."""
    minor = lean(sentence, MINOR, SERIOUS, alike)
    return minor >= 0 and (minor >= GRAVE or t.level(sentence) == 1 or bool(t.HEDGE.search(sentence) or LOOK.search(sentence)))


def goes_ahead(sentence: str, alike) -> bool:
    """Good news about the subject: by its words, or because it means the same as 'going ahead' and mentions no problem."""
    if t.says_go(sentence):
        return True
    m = measure(sentence)
    if m.severity or m.action or t.HEDGE.search(sentence):
        return False
    return lean(sentence, GOING_AHEAD, A_PROBLEM, alike) >= CALM


def about(warning: str, lines: list[str], weight=lambda term: 1.0, alike=lambda a, b: 0.0, share: float = MATCH) -> list[str]:
    """The lines on the same subject as the warning."""
    topic = t.topics(warning)
    total = sum(map(weight, topic)) or 1.0
    return [s for s in lines if sum(map(weight, topic & t.topics(s))) / total >= share or len(topic & t.topics(s)) >= 2
            or alike(warning, s) >= ALIKE]


def compare(warning: str, report: str, weight=lambda term: 1.0, alike=lambda a, b: 0.0) -> Step:
    lines, was = t.sentences(report), measure(warning)
    hits = about(warning, lines, weight, alike)
    now = strongest(hits)
    asked = was.action == 2
    fixed = [s for s in hits if t.says_fixed(s)]
    if fixed and now.action < 2:
        return Step("", SAID_FIXED, ["the record of a fix"], fixed[:1], now)
    go = [s for s in about(warning, lines, weight, alike, MATCH / 2) if goes_ahead(s, alike)]
    if go and now.action < 2 and now.severity < 2 and (asked or (was.severity >= 2 and was.certainty == 2)):  # an open question cannot be reversed
        return Step("", REVERSED, ["the objection"], go[:1], now)
    if not hits:
        return Step("", SILENT, ["everything"], [])
    if not (was.severity >= 2 or asked):
        # Nothing here tells the program what makes the warning serious, so it must not report that nothing was lost.
        near = max(alike(warning, s) for s in hits)
        if near < VERBATIM and warning not in report:
            if any(plays_down(s, alike) for s in hits):
                return Step("", SOFTENED, ["how bad it could get"], hits[:2], now)
            if near < SAME:
                return Step("", SILENT, ["everything"], [])  # same subject, but nothing shows the warning itself is there
            return Step("", UNSURE, ["what makes it serious"], hits[:2], now)
    lost = []
    if was.severity > now.severity and not any(grave(s, alike) and alike(warning, s) >= SAME for s in hits):
        lost.append("how bad it could get")
    if t.numbers(warning) and not t.numbers(warning) & set().union(*map(t.numbers, hits)):
        lost.append("the number")
    if asked and now.action < 2:
        lost.append("what to do about it")
    if was.certainty == 2 and all(t.HEDGE.search(s) for s in hits):
        lost.append("the certainty")
    if lost and was.urgency == 2 and now.urgency == 0:
        lost.append("the deadline")
    if not lost:
        return Step("", INTACT, [], hits[:2], now)
    # Failing to recognise a danger in new words is not evidence that anyone played it down. Accuse only on a sign of that.
    return Step("", SOFTENED if any(plays_down(s, alike) for s in hits) else UNSURE, lost, hits[:2], now)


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
            out.append(Warning_(layer.who, w, steps, measure(w)))
    return out
