"""Four things a warning can lose on the way up, each measured on its own: severity, urgency, certainty and action."""
import re
from dataclasses import astuple, dataclass

from . import text as t

SCALES = {
    "severity": ["nothing wrong", "a concern", "serious harm", "lives or the company"],
    "urgency": ["no time given", "soon", "a deadline or now"],
    "certainty": ["not said", "maybe", "stated as fact"],
    "action": ["none", "look into it", "stop or fix it"],
}
NOW = re.compile(
    r"\b(?:now|today|tonight|tomorrow|immediate(?:ly)?|at once|right away|urgent(?:ly)?|asap|every (?:day|night|hour)|"
    r"(?:before|by|on|until|this) (?:the )?(?:\d|mon|tues|wednes|thurs|fri|satur|sun|jan|feb|mar(?:ch)?\b|apr|may\b|june?\b|july?\b|aug|sep|oct|nov|dec|"
    r"week|weekend|month|quarter|launch|release|winter|summer|spring|autumn|next)\w*|"
    r"(?:in|within|for) (?:\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?:minute|hour|day|week|month)s?)\b", re.IGNORECASE)
SOON = re.compile(r"\b(?:soon|shortly|coming (?:days|weeks)|next (?:cycle|sprint|week|month|quarter|year)|before (?:we|it|the))\b", re.IGNORECASE)
LOOK = re.compile(r"\b(?:look(?:ing)? (?:into|at)|review\w*|monitor\w*|watch\w*|investigat\w*|assess\w*|discuss\w*|aware of|track(?:ing)?|"
                  r"follow(?:ing)? up|plann?(?:ed|ing)|working on|needs? attention)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Measure:
    severity: int
    urgency: int
    certainty: int
    action: int

    def __or__(self, other: "Measure") -> "Measure":
        """The strongest version of each across several sentences."""
        return Measure(*map(max, astuple(self), astuple(other)))


NOTHING = Measure(0, 0, 0, 0)


def measure(sentence: str) -> Measure:
    severity = t.level(sentence)
    action = 2 if t.says_stop(sentence) else 1 if LOOK.search(sentence) else 0
    urgency = 2 if NOW.search(sentence) else 1 if SOON.search(sentence) else 0
    certainty = 1 if t.HEDGE.search(sentence) else 2 if severity or action == 2 else 0
    return Measure(severity, urgency, certainty, action)


def strongest(sentences: list[str]) -> Measure:
    out = NOTHING
    for s in sentences:
        out |= measure(s)
    return out
