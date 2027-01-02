"""Freeze everything that decides a result, before the main run.

    python -m experiments.evidence_checks.seal write      once, refuses to overwrite
    python -m experiments.evidence_checks.seal check
"""
import hashlib
import json
import sys
from datetime import datetime, timezone

from experiments.evidence_checks.local import HERE
from experiments.evidence_checks.run import part

ROOT = HERE.parent.parent
FILES = [HERE / f for f in ("PROTOCOL.md", "GUIDE.md", "config.json", "critical.json", "checks.py", "data.py", "local.py", "prompts.py", "resolution.py", "run.py", "score.py", "stats.py")]
FILES += [ROOT / f for f in ("evals/nli.py", "evals/freeze.py", "evals/evaluate.py", "whoknew/text.py", "whoknew/measure.py", "whoknew/trace.py", "whoknew/meaning.py")]
SEAL = HERE / "SEAL.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def now() -> dict:
    cases = {p: digest(json.dumps(part(p), ensure_ascii=False, sort_keys=True).encode()) for p in ("build", "resolution", "feasibility", "evaluation1")}
    return {"files": {str(f.relative_to(ROOT)): digest(f.read_bytes()) for f in FILES}, "cases": cases}


def changed() -> list[str]:
    sealed, found = json.loads(SEAL.read_text(encoding="utf-8")), now()
    return [f"{k}: {n}" for k in found for n in {*sealed[k], *found[k]} if sealed[k].get(n) != found[k].get(n)]


if __name__ == "__main__":
    if sys.argv[1:] == ["write"]:
        with SEAL.open("x", encoding="utf-8") as f:
            json.dump({"sealed": datetime.now(timezone.utc).isoformat(timespec="seconds")} | now(), f, indent=1)
            f.write("\n")
    elif sys.argv[1:] == ["check"]:
        sys.exit("\n".join(changed()) or 0)
    else:
        sys.exit(__doc__)
