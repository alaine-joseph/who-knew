"""Copy the engine into docs/ and store its verdicts on the Challenger chain, so the page can never drift from the code."""
import json
import shutil
from dataclasses import asdict
from pathlib import Path

from whoknew import meaning, parse, trace

ROOT = Path(__file__).parent
FILES = ["__init__.py", "text.py", "trace.py", "meaning.py", "web.py"]


def case() -> str:
    found = trace(parse((ROOT / "examples/challenger.md").read_text(encoding="utf-8")), meaning.load())
    return "window.CASE = " + json.dumps([asdict(w) for w in found], indent=1, ensure_ascii=False) + ";\n"


if __name__ == "__main__":
    (ROOT / "docs/whoknew").mkdir(exist_ok=True)
    for f in FILES:
        shutil.copy(ROOT / "whoknew" / f, ROOT / "docs/whoknew" / f)
    (ROOT / "docs/case.js").write_text(case(), encoding="utf-8")
