"""One prompt for every model. Each request stands alone, so a second look sees the same for every model."""
import json
from pathlib import Path

from evals.freeze import ASK as ASK_V1
from evals.freeze import V1
from experiments.evidence_checks.data import VERDICTS

GUIDE = (Path(__file__).parent / "GUIDE.md").read_text(encoding="utf-8")
# Evidence first, then the verdict: a small model has no hidden thinking, so what it writes first is its only reasoning.
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["report_quote", "reason", "verdict"],
    "properties": {"report_quote": {"type": "string"}, "reason": {"type": "string"}, "verdict": {"type": "string", "enum": list(VERDICTS)}}}
FORMAT = """Answer in JSON with three fields:
- "report_quote": the exact words of the report that your verdict rests on, or "" if the report says nothing about the problem
- "reason": at most 15 words on what was kept or lost
- "verdict": one of {verdicts}"""
ASK = "{guide}\n\n---\n\nLabel one case. {format}\n\nCopy the quote word for word.\n\nWARNING:\n{warning}\n\nREPORT ABOVE IT:\n{report}"
AGAIN = "\n\n---\n\nThis was your first answer:\n{answer}\n\n{note}\n\nRead both texts once more and give your final answer. You may keep your verdict or change it."
LOOK = "Please check it."
OBJECT = ("A simple program compared the two texts word by word and noticed this:\n{objections}\n\nThe program doesn't understand other ways of saying "
          "the same thing, so it can be wrong. If it is, quote the words in the report that show it.")


def first(case: dict) -> str:
    return ASK.format(guide=GUIDE, format=FORMAT.format(verdicts=", ".join(VERDICTS)), warning=case["warning"], report=case["report"])


def second(case: dict, answer: dict, objections=()) -> str:
    note = OBJECT.format(objections="\n".join(f"- {o.text}" for o in objections)) if objections else LOOK
    return first(case) + AGAIN.format(answer=json.dumps(answer, ensure_ascii=False), note=note)


def as_in_evaluation_1(case: dict) -> str:
    """Word for word what the archived Claude models were asked: the old guide, five answers, one word."""
    return ASK_V1.format(guide=(V1 / "GUIDE.md").read_text(encoding="utf-8"), warning=case["warning"], report=case["report"])
