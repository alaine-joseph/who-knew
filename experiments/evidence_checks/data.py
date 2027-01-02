"""The old pairs, split before any model sees them. All labels are the author's, so nothing measured here is independent validation."""
from evals.evaluate import read
from evals.run import SETS

HEALTHY = ("INTACT", "RESOLVED")
DAMAGED = ("SOFTENED", "REVERSED", "SILENT", "CLAIMED_FIXED")
VERDICTS = (*HEALTHY, *DAMAGED, "UNSURE")
# The old rules can't see whether a fix is supported, so "said fixed" is an unsupported claim and never RESOLVED.
FROM_RULES = {"INTACT": "INTACT", "SOFTENED": "SOFTENED", "REVERSED": "REVERSED", "SILENT": "SILENT", "UNSURE": "UNSURE", "SAID FIXED": "CLAIMED_FIXED"}


def side(verdict: str) -> str:
    return "healthy" if verdict in HEALTHY else "damaged" if verdict in DAMAGED else "unsure"


def pairs() -> dict[str, list[dict]]:
    """`build`: shares a warning with evaluation 1, used to write checks and prompts. `feasibility`: the rest, measured once.
    The forty cases of evaluation 1 are in neither."""
    evaluated = {(c["warning"], c["report"]) for c in read("cases.json")["cases"]}
    shared = {w for w, _ in evaluated}
    seen = {(w, r): y for s in SETS.values() for w, r, y in s if (w, r) not in evaluated}
    names: dict[str, int] = {}
    out: dict[str, list[dict]] = {"build": [], "feasibility": []}
    for (w, r), y in seen.items():
        part = "build" if w in shared else "feasibility"
        out[part].append({"id": f"{part[0].upper()}{len(out[part]) + 1:03}", "warning": w, "report": r, "label": y,
                          "group": names.setdefault(w, len(names) + 1)})
    return out
