"""Copy the engine into docs/ and store its verdicts on the three real cases, so the page can never drift from the code."""
import json
import shutil
from dataclasses import asdict
from pathlib import Path

from whoknew import meaning, parse, trace

ROOT = Path(__file__).parent
FILES = ["__init__.py", "text.py", "trace.py", "meaning.py", "web.py"]
CASES = ["challenger", "columbia", "737-max"]


def case() -> str:
    alike = meaning.load()
    found = {n: [asdict(w) for w in trace(parse((ROOT / f"examples/{n}.md").read_text(encoding="utf-8")), alike)] for n in CASES}
    return "window.CASES = " + json.dumps(found, indent=1, ensure_ascii=False) + ";\n"


if __name__ == "__main__":
    (ROOT / "docs/whoknew").mkdir(exist_ok=True)
    for f in FILES:
        shutil.copy(ROOT / "whoknew" / f, ROOT / "docs/whoknew" / f)
    (ROOT / "docs/case.js").write_text(case(), encoding="utf-8")
