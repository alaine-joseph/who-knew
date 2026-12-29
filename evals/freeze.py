"""Freeze the forty cases and every method's answers before people label them.

    python -m evals.freeze cases                          evaluation/v1/cases.json and key.json
    python -m evals.freeze predict who-knew-0.2           ... or keywords, words, meaning
    python -m evals.freeze predict who-knew-0.1 --engine PATH      a checkout of commit 8a9ae6a
    python -m evals.freeze predict claude-haiku --ai "command"     an AI with the same guide as the people
    python -m evals.freeze predict nli --model DIR        a ready-made entailment model (see METHODOLOGY.md)
    python -m evals.freeze seal                           checksums of everything above and of the engine

After sealing, none of these files may change. A new version goes into evaluation/v2, with its reasons.
"""
import argparse
import hashlib
import json
import random
import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
V1 = ROOT / "evaluation/v1"
VERDICTS = ("INTACT", "SOFTENED", "REVERSED", "SILENT", "UNSURE")
FROZEN = ("GUIDE.md", "PLAN.md", "cases.json", "key.json", "predictions.json")
ENGINE = ("facts.py", "meaning.py", "measure.py", "text.py", "trace.py")
SCORING = ("evals/evaluate.py", "evals/agreement.py")
ASK = ("{guide}\n\n---\n\nLabel this one case. Reply with one word only: Intact, Softened, Reversed, Silent or Unsure.\n\n"
       "WARNING:\n{warning}\n\nREPORT ABOVE IT:\n{report}")


def write(name: str, data) -> None:
    (V1 / name).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def read(name: str):
    return json.loads((V1 / name).read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def cases() -> None:
    from evals.fresh3 import FRESH3
    from evals.fresh4 import FRESH4
    from evals.fresh5 import FRESH5
    chosen = random.Random(7).sample(FRESH3 + FRESH4 + FRESH5, 40)
    warnings = list(dict.fromkeys(c[0] for c in chosen))
    ids = [f"C{i:02}" for i in range(1, len(chosen) + 1)]
    write("cases.json", {"version": 1, "cases": [{"id": i, "warning": c[0], "report": c[1]} for i, c in zip(ids, chosen)]})
    write("key.json", {"note": "Not for labellers. The author's own label, and whether the rules were changed after this case had been scored.",
                       "cases": {i: {"author": c[2], "used_in_development": c not in FRESH5, "warning_group": warnings.index(c[0]) + 1}
                                 for i, c in zip(ids, chosen)}})


def development() -> list[tuple[str, str, str]]:
    """Author-labelled pairs that are not among the forty and share no warning with them. Thresholds of the simple methods come from here."""
    from evals.run import SETS
    used = {c["warning"] for c in read("cases.json")["cases"]}
    return [c for s in SETS.values() for c in s if c[0] not in used]


def threshold(value) -> float:
    """The cut that separates INTACT from the rest best: the highest mean of the two hit rates."""
    pairs = [(value(w, r), y == "INTACT") for w, r, y in development()]
    yes, no = [v for v, y in pairs if y], [v for v, y in pairs if not y]
    return max((round(sum(v >= t for v in yes) / len(yes) + sum(v < t for v in no) / len(no), 6), t) for t in (i / 100 for i in range(1, 100)))[1]


def simple(value):
    cut = threshold(value)
    return (lambda w, r: "INTACT" if value(w, r) >= cut else "NOT INTACT"), f"INTACT if the score is at least {cut:.2f}, chosen on {len(development())} other pairs"


def method(name: str, a):
    """A function from (warning, report) to an answer, and one line about it."""
    if a.ai:
        guide = (V1 / "GUIDE.md").read_text(encoding="utf-8")

        def ask(warning, report):
            done = subprocess.run(shlex.split(a.ai), check=True, input=ASK.format(guide=guide, warning=warning, report=report),
                                  capture_output=True, text=True, timeout=180)
            word = re.sub(r"\W", "", done.stdout).upper()
            return word if word in VERDICTS else "INVALID"
        return ask, "One question per case, asked once, with GUIDE.md as the only instruction"
    if a.engine:
        sys.path.insert(0, a.engine)
    if a.model:
        from evals.nli import entailment
        value = entailment(Path(a.model))
        fixed, about = simple(value)
        return fixed, "Probability that the report entails the warning. " + about
    from whoknew import compare, meaning
    if a.engine:
        import whoknew
        assert Path(whoknew.__file__).is_relative_to(Path(a.engine).resolve()), whoknew.__file__
    if name.startswith("who-knew"):
        alike = meaning.load()
        return (lambda w, r: compare(w, r, alike=alike).verdict), "The rules of this version, unchanged"
    if name == "keywords":
        from whoknew.text import level
        return (lambda w, r: "INTACT" if level(r) else "NOT INTACT"), "INTACT if the report contains any risk word"
    if name == "words":
        from whoknew.facts import words
        return simple(lambda w, r: len(words(w) & words(r)) / max(1, len(words(w))))
    if name == "meaning":
        from whoknew.text import sentences
        alike = meaning.load()
        return simple(lambda w, r: max(alike(w, s) for s in [*sentences(r), r]))
    raise SystemExit(f"unknown method {name}")


def predict(name: str, a) -> None:
    answer, about = method(name, a)
    chosen = read("cases.json")["cases"]
    with ThreadPoolExecutor(6 if a.ai else 1) as pool:
        found = list(pool.map(lambda c: answer(c["warning"], c["report"]), chosen))
    path = V1 / "predictions.json"
    saved = read("predictions.json") if path.exists() else {}
    saved[name] = {"about": about, "answers": {c["id"]: v for c, v in zip(chosen, found)}}
    write("predictions.json", saved)
    print(f"{name}: {len(found)} answers saved")


def checksums() -> dict:
    return {"frozen": {f: digest(V1 / f) for f in FROZEN}, "engine": {f: digest(ROOT / "whoknew" / f) for f in ENGINE},
            "scoring": {f: digest(ROOT / f) for f in SCORING}}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("what", choices=["cases", "predict", "seal"])
    p.add_argument("name", nargs="?")
    p.add_argument("--ai")
    p.add_argument("--engine")
    p.add_argument("--model")
    a = p.parse_args()
    if (V1 / "SEAL.json").exists():
        raise SystemExit("evaluation/v1 is sealed. Changes go into a new version.")
    if a.what == "cases":
        cases()
    elif a.what == "predict":
        predict(a.name, a)
    else:
        version = re.search(r'version = "(.+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))[1]
        write("SEAL.json", {"evaluation": 1, "engine_version": version, "sealed": a.name, **checksums()})


if __name__ == "__main__":
    main()
