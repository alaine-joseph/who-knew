"""Copy the engine into docs/ and store its verdicts on the examples, so the page can never drift from the code."""
import json
import random
import shutil
from dataclasses import asdict
from pathlib import Path

from evals.fresh3 import FRESH3
from evals.fresh4 import FRESH4
from evals.fresh5 import FRESH5
from whoknew import meaning, parse, trace
from whoknew.lineage import follow
from whoknew.sources import load

ROOT = Path(__file__).parent
FILES = ["__init__.py", "text.py", "measure.py", "trace.py", "meaning.py", "web.py"]
CASES = ["challenger", "columbia", "737-max"]


def case() -> str:
    alike = meaning.load()
    found = {n: [asdict(w) for w in trace(parse((ROOT / f"examples/{n}.md").read_text(encoding="utf-8")), alike)] for n in CASES}
    names, messages, _ = load(ROOT / "examples/northwind")
    trails = [{"outcome": x.outcome, "question": x.question, "text": x.warning.text, "who": x.warning.who,
               "steps": [{"who": s.who, "verdict": s.verdict, "lost": s.lost} for s in x.warning.steps],
               "seen": [{"who": s.who, "level": names[s.level], "when": s.when.strftime("%-d %b, %H:%M"), "source": s.source, "text": s.text,
                         "kind": s.kind, "measured": asdict(s.measured)} for s in x.seen]} for x in follow(names, messages, alike)]
    return (f"window.CASES = {json.dumps(found, indent=1, ensure_ascii=False)};\n"
            f"window.TRAILS = {json.dumps(trails, indent=1, ensure_ascii=False)};\n")


def to_label() -> list[tuple[str, str, str]]:
    """Forty cases for outside labellers, in a fixed random order."""
    return random.Random(7).sample(FRESH3 + FRESH4 + FRESH5, 40)


def labels() -> str:
    """The same cases without my answers."""
    return f"window.PAIRS = {json.dumps([c[:2] for c in to_label()], indent=1, ensure_ascii=False)};\n"


if __name__ == "__main__":
    (ROOT / "docs/whoknew").mkdir(exist_ok=True)
    for f in FILES:
        shutil.copy(ROOT / "whoknew" / f, ROOT / "docs/whoknew" / f)
    (ROOT / "docs/case.js").write_text(case(), encoding="utf-8")
    (ROOT / "docs/pairs.js").write_text(labels(), encoding="utf-8")
