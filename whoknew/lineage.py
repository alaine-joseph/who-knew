"""One warning's whole life across every source: where it was said, who fixed it, and which level never heard."""
import math
import re
from dataclasses import dataclass, field
from datetime import datetime

from . import text as t
from .measure import Measure, measure
from .sources import Message
from .trace import (
    INTACT,
    NO_REPORT,
    RESOLVED,
    REVERSED,
    SAID_FIXED,
    SAME,
    SILENT,
    UNSURE,
    Step,
    Warning_,
    _join,
    about,
    compare,
    warnings_in,
)

ISSUE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")


@dataclass
class Sighting:
    """One place where the subject came up."""
    who: str
    level: int
    when: datetime
    source: str
    text: str
    measured: Measure
    kind: str  # raised, raised again, mentioned, fixed, said to be fixed, closed without a fix, closed from higher up


@dataclass
class Trail:
    warning: Warning_
    level: int
    when: datetime
    source: str
    seen: list[Sighting]
    fixed: Sighting | None = None
    dropped: Sighting | None = None  # the ticket was closed without a fix
    where: dict[str, list[str]] = field(default_factory=dict)  # level name -> the sources in which it came up there

    @property
    def outcome(self) -> str:
        """FIXED, REACHED THE TOP, NOT REPORTED YET or LOST: only the last one needs a question."""
        heard = [s for s in self.warning.steps if s.verdict != NO_REPORT]
        if self.fixed:
            return "FIXED"
        if not heard:
            return "NOT REPORTED YET"
        return "REACHED THE TOP" if self.warning.steps[-1].verdict == INTACT else "LOST"

    @property
    def question(self) -> str | None:
        if self.outcome in ("FIXED", "REACHED THE TOP"):
            return None
        if self.outcome == "NOT REPORTED YET":
            return "Nobody above has written anything since this was raised. Do they know?"
        d = self.warning.died
        if self.dropped:
            said = next((s.who for s in self.warning.steps if s.verdict == SAID_FIXED), None)
            tail = f" A later report from {said} says it was fixed." if said else ""
            return f"The ticket was closed without a fix ({self.dropped.source}, {self.dropped.who}).{tail} Who accepted the risk?"
        higher = next((s for s in self.seen if s.kind == "closed from higher up"), None)
        if higher:
            return f"{higher.who} closed the ticket ({higher.source}), further from the work than {self.warning.who}. Did {self.warning.who} confirm it?"
        if d is None:  # whole at the last level that wrote, and the top has not written since
            return f"Nothing from {self.warning.steps[-1].who} since then. Do they know?"
        if d.verdict == SAID_FIXED:
            return f"The report from {d.who} says it was fixed. I found no record of that from anyone close to the work. Who checked?"
        if d.verdict == REVERSED:
            return f"The report from {d.who} says go ahead. What changed, and does {self.warning.who} agree?"
        if d.verdict == SILENT:
            return f"Nothing from {d.who} mentions it, and I found no record that it was fixed. Was it dealt with, or just not passed on?"
        if d.verdict == UNSURE:
            return f"The report from {d.who} puts it in other words. Read both: is {_join(d.lost)} still clear?"
        return f"The report from {d.who} leaves out {_join(d.lost)}. Why?"


def _warnings(m: Message) -> list[str]:
    """A chat message or a ticket is about one thing, so its warnings belong together. An email or a report can cover many."""
    found = [] if m.fix else warnings_in(m.text)
    return [" ".join(found)] if len(found) > 1 and m.source.startswith(("Slack", "Jira")) else found


def _conversations(messages: list[Message]) -> list[str]:
    """A Slack thread that names exactly one ticket is the same conversation as that ticket."""
    named: dict[str, set[str]] = {}
    for m in messages:
        if m.thread.startswith("slack:"):
            named.setdefault(m.thread, set()).update(ISSUE.findall(m.text))
    return [f"jira:{next(iter(named[m.thread]))}" if len(named.get(m.thread, ())) == 1 else m.thread for m in messages]


def follow(names: list[str], messages: list[Message], alike=lambda a, b: 0.0) -> list[Trail]:
    """`messages` must be in time order. A report written before a warning cannot have dropped it, so it is not judged."""
    said = [[s for s in t.sentences(m.text)] for m in messages]
    everything = [t.topics(s) for lines in said for s in lines]

    def weight(term: str) -> float:
        return math.log(1 + len(everything) / (1 + sum(term in s for s in everything)))

    talks = _conversations(messages)

    def same_subject(w: str, line: str) -> bool:
        """Stricter than `about`: a wrong link here would hide a second warning behind the first."""
        topic = t.topics(w)
        total = sum(map(weight, topic)) or 1.0
        return alike(w, line) >= SAME or sum(map(weight, topic & t.topics(line))) / total >= SAME / 2 and len(topic & t.topics(line)) >= 2

    def related(w: str, i: int, j: int) -> list[str]:
        """What message j says about the warning in message i. Everything in the same thread or on the same ticket counts."""
        if talks[i] == talks[j]:
            return said[j]
        key = talks[i].removeprefix("jira:")
        return [s for s in said[j] if key in ISSUE.findall(s) or same_subject(w, s)]

    trails: list[Trail] = []
    taken: set[tuple[int, str]] = set()  # warnings that repeat one already being followed
    for i, m in enumerate(messages):
        if m.level >= len(names) - 1 or m.fix:
            continue
        for w in _warnings(m):
            if (i, w) in taken:
                continue
            trail = Trail(Warning_(m.who, w, [], measure(w)), m.level, m.when, m.source,
                          [Sighting(m.who, m.level, m.when, m.source, w, measure(w), "raised")])
            for j in range(i + 1, len(messages)):
                later, lines = messages[j], related(w, i, j)
                if not lines:
                    continue
                close = later.level <= m.level  # as close to the work as the person who raised it
                again = [x for x in _warnings(later) if talks[i] == talks[j] or any(same_subject(w, s) for s in t.sentences(x))]
                taken |= {(j, x) for x in again}  # passing a warning on is not raising a new one
                # "I fixed the typo" in the same thread is not a fix for this. "Fixed." is.
                fix = next((s for s in lines if t.says_fixed(s) and (len(t.topics(s)) < 2 or same_subject(w, s) or about(w, [s], weight, alike))), None)
                kind = ("closed without a fix" if later.fix == "closed" else "fixed" if (fix or later.fix) and close
                        else "closed from higher up" if later.fix else "said to be fixed" if fix else "raised again" if close and again else "mentioned")
                line = later.text if later.fix else fix or max(lines, key=lambda s: alike(w, s))
                seen = Sighting(later.who, later.level, later.when, later.source, line, measure(line), kind)
                trail.seen.append(seen)
                if kind == "fixed":
                    trail.fixed, trail.dropped = seen, None
                elif kind == "closed without a fix":
                    trail.dropped = seen
                elif kind == "raised again":
                    trail.fixed = None
            _judge(trail, names, messages, weight, alike)
            trails.append(trail)
    return sorted(trails, key=lambda x: (x.outcome != "LOST", -x.warning.measured.severity, x.when))


def _judge(trail: Trail, names: list[str], messages: list[Message], weight, alike) -> None:
    for level in range(trail.level + 1, len(names)):
        since = [m for m in messages if m.level == level and m.when > trail.when]
        before_fix = [m for m in since if not trail.fixed or m.when < trail.fixed.when]
        if before_fix:
            step = compare(trail.warning.text, "\n\n".join(m.text for m in before_fix), weight, alike)
            if trail.fixed and step.verdict == SILENT and len(since) > len(before_fix):
                step = Step("", RESOLVED)
        else:
            step = Step("", RESOLVED if trail.fixed else NO_REPORT)
        step.who = names[level]
        trail.warning.steps.append(step)
    for s in trail.seen:
        trail.where.setdefault(names[s.level], [])
        if s.source not in trail.where[names[s.level]]:
            trail.where[names[s.level]].append(s.source)
