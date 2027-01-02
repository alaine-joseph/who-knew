"""One prompt for every model. Each request stands alone, so a second look costs and sees the same for every vendor."""
import json
from pathlib import Path

from experiments.evidence_checks.data import VERDICTS

GUIDE = (Path(__file__).parent / "GUIDE.md").read_text(encoding="utf-8")
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["verdict", "warning_quote", "report_quote", "reason", "confidence"],
    "properties": {
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "warning_quote": {"type": "string", "description": "The exact words of the warning that matter most"},
        "report_quote": {"type": "string", "description": "The exact words of the report that your verdict rests on. Empty only for SILENT"},
        "reason": {"type": "string", "description": "One short sentence"},
        "confidence": {"type": "integer", "description": "0 to 100: how likely careful people would give the same verdict"}}}
ASK = "{guide}\n\n---\n\nLabel this one case. Copy quotes word for word.\n\nWARNING:\n{warning}\n\nREPORT ABOVE IT:\n{report}"
AGAIN = "\n\n---\n\nThis was your first answer:\n{answer}\n\n{note}\n\nRead both texts once more and give your final answer. You may keep your verdict or change it."
LOOK = "Please check it."
OBJECT = ("A simple program compared the two texts word by word and noticed this:\n{objections}\n\nThe program doesn't understand other ways of saying "
          "the same thing, so it can be wrong. If it is, quote the words in the report that show it.")


def first(case: dict) -> str:
    return ASK.format(guide=GUIDE, warning=case["warning"], report=case["report"])


def second(case: dict, answer: dict, objections=()) -> str:
    note = OBJECT.format(objections="\n".join(f"- {o.text}" for o in objections)) if objections else LOOK
    return first(case) + AGAIN.format(answer=json.dumps(answer, ensure_ascii=False), note=note)
