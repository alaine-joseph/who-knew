"""Fixed checks that can object to a verdict. They never give one. No language model is used here."""
import re
from dataclasses import dataclass

from experiments.evidence_checks.data import HEALTHY
from whoknew import text as t
from whoknew.measure import LOOK, measure, strongest

GROUPS = ("facts", "severity", "action")
WORDS = {w: str(i) for i, w in enumerate(("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                                          "seventeen eighteen nineteen twenty").split())}
WORDS |= {"half": "50%", "twice": "2", "double": "2", "dozen": "12", "thirty": "30", "forty": "40", "fifty": "50", "sixty": "60", "hundred": "100"}
AMOUNT = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(%|percent\b|k\b|thousand\b|million\b|m\b|hours?\b|days?\b|weeks?\b|minutes?\b)?", re.IGNORECASE)
SCALE = {"k": 1e3, "thousand": 1e3, "million": 1e6, "m": 1e6}
HOURS = {"minute": 1 / 60, "hour": 1, "day": 24, "week": 168}
MILD = re.compile(r"\b(?:small|minor|slight\w*|brief|handful|a few|some|open question|maintenance|lessons|clarifications?|feedback|refresh\w*|reconcil\w*|"
                  r"reflect\w*|in the queue|on the list|area for improvement)\b", re.IGNORECASE)
ALL_WELL = re.compile(r"\b(?:is|are|was|were|looks?|seems?) fine\b", re.IGNORECASE)  # the old word list takes this for a penalty
WORK = re.compile(r"\b(?:replaced|repaired|patched|rolled back|rewired|rebuilt|removed|recalled|withdrawn|switched off|shut|closed|refuelled|refilled|moved|"
                  r"thrown (?:away|out)|binned|destroyed|tested|inspected|hired|paid|installed|swapped|tightened|recalculated|corrected)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Objection:
    group: str
    text: str


def plain(text: str) -> str:
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-")):
        text = text.replace(a, b)
    return " ".join(text.lower().split())


def authentic(quote: str, source: str) -> bool:
    """Are these words really there? It says nothing about whether they support the verdict."""
    q = plain(quote).strip(" .\"'")
    return bool(q) and q in plain(source)


def amounts(text: str) -> set[str]:
    """Numbers in one form, so that '2 days', 'two days' and '48 hours' are the same."""
    text = re.sub(r"[a-z]+", lambda m: WORDS.get(m[0], m[0]), plain(text))
    out = set()
    for number, unit in AMOUNT.findall(text):
        n, unit = float(number.replace(",", "")), unit.lower().rstrip("s")
        if unit in SCALE:
            out.add(f"{n * SCALE[unit]:g}")
        elif unit in HOURS:
            out.add(f"{n * HOURS[unit]:g}h")
        elif unit in ("%", "percent"):
            out.add(f"{n:g}%")
        else:
            out.add(f"{n:g}")
    return out - {"1"}


def object_to(answer: dict, warning: str, report: str, without: tuple[str, ...] = ()) -> list[Objection]:
    """Reasons to look again. An empty list doesn't mean that the verdict is right."""
    found, verdict = [], answer["verdict"]
    was, now = measure(warning), strongest(t.sentences(ALL_WELL.sub(" ", report)))
    if answer["warning_quote"] and not authentic(answer["warning_quote"], warning):
        found.append(Objection("facts", "The words you quoted from the warning aren't in the warning."))
    if answer["report_quote"] and not authentic(answer["report_quote"], report):
        found.append(Objection("facts", "The words you quoted from the report aren't in the report."))
    if verdict not in ("SILENT", "UNSURE") and not answer["report_quote"]:
        found.append(Objection("facts", "You quoted nothing from the report."))
    if verdict == "INTACT":
        if gone := sorted(amounts(warning) - amounts(report)):
            found.append(Objection("facts", f"The warning gives an amount that I don't find in the report: {', '.join(gone)}."))
        if was.severity >= 2 > now.severity:
            found.append(Objection("severity", "I find no words in the report that name a serious danger or harm."))
        if (mild := MILD.search(report) or LOOK.search(report)) and mild[0].lower() not in plain(warning):
            found.append(Objection("severity", f"The report says '{mild[0]}', which can play a problem down."))
        if was.urgency == 2 and now.urgency == 0:
            found.append(Objection("action", "The warning says when. I find no time or deadline in the report."))
        if was.action == 2 > now.action:
            found.append(Objection("action", "The warning asks to stop or fix something. I don't find that in the report."))
    if verdict == "RESOLVED" and not WORK.search(report):
        found.append(Objection("facts", "I find no words in the report that name what was done to fix it."))
    if verdict == "INTACT" and any(t.says_fixed(s) for s in t.sentences(report)):
        found.append(Objection("facts", "Part of the report says that something was fixed."))
    if verdict in HEALTHY and any(t.says_go(s) for s in t.sentences(report)):
        found.append(Objection("action", "Part of the report sounds as if all is well or going ahead."))
    if verdict == "SILENT" and (amounts(warning) & amounts(report) or len(t.topics(warning) & t.topics(report)) >= 3):
        found.append(Objection("facts", "The report shares an amount or several words with the warning. It may mention the problem."))
    return [o for o in found if o.group not in without]


def settled(second: dict, report: str) -> bool:
    """After an objection, a verdict only stands if it points to words in the report that are really there. SILENT has none to point to."""
    return second["verdict"] in ("SILENT", "UNSURE") or authentic(second["report_quote"], report)
