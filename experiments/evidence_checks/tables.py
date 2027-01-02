"""Write TABLES.md from the stored scores, so that no number is copied by hand.

    python -m experiments.evidence_checks.tables
"""
import json

from experiments.evidence_checks.figures import NAMES, name
from experiments.evidence_checks.local import CONFIG, HERE


def load(path: str) -> dict:
    return json.loads((HERE / "results" / path).read_text(encoding="utf-8"))


def table(head: list[str], rows: list[list]) -> str:
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in (head, ["---"] * len(head), *rows))


def of(d: dict | None, span: bool = False) -> str:
    if not d or not d["n"]:
        return "–"
    return f"{d['k']}/{d['n']} ({d['%']}%)" + (f" [{d['interval'][0]}, {d['interval'][1]}]" if span and d["interval"] else "")


def span(value, interval, sign: bool = True) -> str:
    f = (lambda v: f"{v:+.1f}") if sign else (lambda v: f"{v:.1f}")
    return f(value) + (f" [{f(interval[0])}, {f(interval[1])}]" if interval else "")


def errors(s: dict) -> str:
    return table(["Method", "Balanced error, %", "Missed, of damaged", "Accused, of healthy", "Precision of damage", "Recall of damage", "Exact verdict", "Macro F1, %"],
                 [[name(k), span(d["balanced error"]["%"], d["balanced error"]["interval"], False), of(d["missed, of damaged"]), of(d["accused, of healthy"]),
                   of(d["really damaged (precision), of called damaged"]), of(d["damage caught (recall), of damaged"]), of(d.get("exact verdict, of all")), d.get("macro F1 %", "–")]
                  for k, d in s["systems"].items()])


def coverage(s: dict, critical: bool) -> str:
    head = ["Method", "Answered, of all", "Of damaged", "Of healthy"] + ["Of damaged critical", "Critical misses"] * critical + ["Right side, of answered"]
    return table(head, [[name(k), *(of(d[f"answered, of {w}"]) for w in ("all", "damaged", "healthy")),
                         *([of(d["answered, of damaged critical"]), of(d["missed, of damaged critical"])] if critical else []), of(d["right side, of answered"])] for k, d in s["systems"].items()])


def cost(s: dict) -> str:
    rows = []
    for k, d in s["systems"].items():
        if "calls" in d:
            auc = d["chance that confidence ranks a right answer above a wrong one"]
            rows.append([name(k), d["calls"], f"{d['input_tokens']:,}", f"{d['output_tokens']:,}", f"{d['seconds'] / 60:.0f}", d["seconds per case, median"],
                         d["seconds per case, 95th percentile"], of(d["quote authentic, of quotes given"]), "–" if auc is None else f"{auc:.2f}"])
    return table(["Method", "Calls", "Tokens read", "Tokens written", "Minutes, all", "Seconds per pair, median", "95th percentile", "Real quotes, of quotes given", "Confidence ranks right above wrong"], rows)


def equal(s: dict) -> str:
    rows = []
    for k, d in s["small models together, checked against"].items():
        rows.append([name(k), d["answers kept by both"], *(f"{d[f'first: {w}']} / {d[f'second: {w}']}" for w in ("missed, of damaged", "accused, of healthy")),
                     *(span(d[f"difference in {w}, points"], d[f"interval of {w}"]) for w in ("missed", "accused", "balanced error")), d["p of balanced error, exploratory"]])
    return table(["Checked, compared with", "Answers kept by both", "Missed, % (checked / other)", "Accused, % (checked / other)", "Missed, difference", "Accused, difference",
                  "**Balanced error, difference**", "p, exploratory"], rows)


def each(s: dict) -> str:
    return table(["Model", "Checked, compared with", "Missed, difference", "Accused, difference", "Balanced error, difference", "p, exploratory"],
                 [[NAMES[m], k, *(span(d[f"difference in {w}, points"], d[f"interval of {w}"]) for w in ("missed", "accused", "balanced error")), d["p of balanced error, exploratory"]]
                  for m, x in s["each small model, checked against"].items() for k, d in x.items()])


def verdicts(s: dict) -> str:
    rows = []
    for k, d in s["systems"].items():
        if "each verdict" in d and "checked, " not in k:
            rows.append([name(k), *(f"{v['right']}/{v['said']}, {v['right']}/{v['true']}, {v['F1 %']}" for v in d["each verdict"].values())])
    return table(["Method", *(next(d for d in s["systems"].values() if "each verdict" in d)["each verdict"])], rows)


def archive(s: dict) -> str:
    def value(x):
        return "–" if x is None else x
    order = sorted(s["methods"].items(), key=lambda kv: (-(kv[1]["right, of 38"] or 0), -kv[1]["balanced accuracy, %"]))
    return table(["Method", "Same verdict, of 38", "Macro F1, %", "Damaged called fine, of 19", "Healthy accused, of 19", "Unsure, of 38", "Balanced accuracy, %"],
                 [[k.split(": ")[1] + (" (local, new)" if k.startswith("local") else " (archived)"), *(value(v[x]) for x in
                   ("right, of 38", "macro F1 %", "damaged called fine", "healthy accused", "unsure", "balanced accuracy, %"))] for k, v in order])


def looks(a: dict) -> str:
    moves = [f"{x} to {y}" for x in ("right", "wrong") for y in ("right", "wrong", "unsure")]
    return table(["Method", "Second looks", "Wrong first answers", *(m.capitalize() for m in moves)],
                 [[name(k), v["second looks"], v["wrong first answers"], *(v.get(m, 0) for m in moves)] for k, v in a["what a second look did"].items()])


def objections(a: dict) -> str:
    keys = ("raised", "first answer was wrong", "right answer became wrong or unsure", "exact verdict was wrong", "exact verdict became right", "exact verdict became wrong")
    return table(["Objection", "Raised", "First answer was on the wrong side", "Right side became wrong or unsure", "Exact verdict was wrong", "Exact verdict became right", "Exact verdict became wrong"],
                 [[k, *(v[x] for x in keys)] for k, v in sorted(a["objections of both small models"].items(), key=lambda kv: -kv[1]["raised"])])


def computers() -> str:
    rows = []
    for m in CONFIG["models"]:
        for p in ("feasibility", "evaluation1", "resolution"):
            c = load(f"{p}/computer-{m}.json")
            rows.append([NAMES[m], p, c["answers"], c["hours of inference"], c["most memory used, GB"], c["finished"]])
    return table(["Model", "Part", "Stored answers", "Hours of inference", "Most memory, GB", "Finished"], rows)


def write() -> str:
    main, fixes, people, extra = load("feasibility/scores.json"), load("resolution/scores.json"), load("evaluation1/scores.json"), load("analysis.json")
    build = load("build/scores.json")
    parts = [
        ("# Every table\n\nWritten by `tables.py` from the files in `results/`. **Parts 1, 2 and 4 are development results on the author's or Claude's own labels.** Only part 3 has the labels of independent people. "
        "Square brackets are 95% intervals that draw whole warnings again. They are [0, 0] where nothing went wrong, which isn't certainty: see the upper limits in part 5. "
        "Unsure stays in every denominator, except where a column says otherwise. Explanations are in the [report](REPORT.md)."),
        "## 1. Main part: 147 old pairs, the author's labels, not an independent test set",
        "### Errors", errors(main), "### Coverage", coverage(main, True), "### Cost, quotes and confidence", "Tokens read include the guide, which the engine doesn't calculate again each time.", cost(main),
        "### Checked against everything, at equal coverage, both small models together", "Minus means that the checks did better.", equal(main),
        "### Each small model", each(main), "### Each exact verdict", "Each cell: right of said, right of true, F1 in %.", verdicts(main),
        "## 2. 24 fix pairs, written and labelled by Claude", "### Errors", errors(fixes), "### Coverage", coverage(fixes, False), "### Each exact verdict", verdicts(fixes),
        "## 3. 38 cases with the labels of independent people. Reference only, no checks", "Archived answers are from December 2026. No method here uses evidence checks, and no GPT model was asked.", archive(people),
        "## 4. 39 pairs used to write the checks and prompts", errors(build),
        "## 5. Extra counts, made after the results were seen",
        "### What a second look did to the side of the first answer, 147 pairs", looks(extra["feasibility"]), "### The same on the 24 fix pairs", looks(extra["resolution"]),
        "### What the checks objected to, both small models, 147 pairs", "One second look can have several objections.", objections(extra["feasibility"]),
        "### How large an error rate fits zero errors of Gemma 12B", table(["Errors", "Up to, % (one-sided 95%, as if cases were independent)"], [[k, v] for k, v in extra["highest error rate that fits gemma-12b's zero errors, %"].items()]),
        "### Speed without a writing model", table(["Method", "Seconds per pair, median", "Seconds, 146 pairs"], [[NAMES[k], v["seconds per pair, median"], v["seconds, all"]] for k, v in extra["speed without a writing model, on the computer of the main run"].items()]),
        "## 6. The runs", computers()]
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    (HERE / "TABLES.md").write_text(write(), encoding="utf-8")
