import argparse
import json
import sys
from dataclasses import asdict, astuple, fields
from pathlib import Path

from . import meaning
from .measure import SCALES, Measure
from .trace import INTACT, NO_REPORT, RESOLVED, SILENT, Warning_, parse, trace

MARK = {"INTACT": "●", "SOFTENED": "◐", "REVERSED": "✕", "SILENT": "○", "UNSURE": "?", "SAID FIXED": "!", "RESOLVED": "✓", "NO REPORT": "·"}


def change(was: Measure, now: Measure) -> str:
    """The measures that dropped: `severity 3→1, action 2→0`."""
    return ", ".join(f"{f.name} {a}→{b}" for f, a, b in zip(fields(Measure), astuple(was), astuple(now)) if b < a)


def show(w: Warning_) -> None:
    print(f'\n"{w.text}"\n  {w.who}')
    for s in w.steps:
        note = f"  lost: {', '.join(s.lost)}" if s.lost else ""
        drop = change(w.measured, s.measured) if s.verdict not in (INTACT, SILENT, RESOLVED, NO_REPORT) else ""
        print(f"  {MARK[s.verdict]} {s.verdict:<10} {s.who}{note}{f'  [{drop}]' if drop else ''}")


def chain(a) -> int:
    layers = parse(a.path.read_text(encoding="utf-8"))
    if len(layers) < 2:
        print("Need at least two layers, each under a '## Name' heading.", file=sys.stderr)
        return 2
    found = trace(layers, meaning.load())
    if a.json:
        print(json.dumps([{**asdict(w), "question": w.question} for w in found], indent=2, ensure_ascii=False))
    else:
        for w in found:
            show(w)
            if w.question:
                print(f"  ASK: {w.question}")
        dead = sum(w.died is not None for w in found)
        print(f"\n{len(found)} warnings raised. {dead} did not reach {layers[-1].who} whole.")
        print("Measures: " + ", ".join(f"{k} 0-{len(v) - 1}" for k, v in SCALES.items()) + ".")
    return 1 if any(w.died for w in found) else 0


def folder(a) -> int:
    from .lineage import follow
    from .sources import load

    names, messages, unknown = load(a.path)
    trails = follow(names, messages, meaning.load())
    if a.json:
        print(json.dumps([{**asdict(x), "outcome": x.outcome, "question": x.question} for x in trails], indent=2, ensure_ascii=False, default=str))
    else:
        for x in trails:
            print(f'\n{x.outcome}: "{x.warning.text}"')
            for s in x.seen:
                print(f"  {s.when:%d %b %H:%M}  {names[s.level]:<16} {s.source:<34} {s.kind}: {s.text.splitlines()[0][:90]}")
            print("  " + "   ".join(f"{MARK[s.verdict]} {s.who} {s.verdict}" for s in x.warning.steps))
            if x.question:
                print(f"  ASK: {x.question}")
        lost = sum(x.outcome == "LOST" for x in trails)
        print(f"\n{len(messages)} messages, {len(trails)} warnings, {lost} lost on the way up.")
        if unknown:
            print(f"Ignored, because they are not in levels.txt: {', '.join(unknown)}")
    return 1 if any(x.outcome == "LOST" for x in trails) else 0


def main() -> int:
    p = argparse.ArgumentParser(prog="whoknew", description="Find the layer where a warning died.")
    p.add_argument("path", type=Path, help="a chain of reports in one file, or a folder with levels.txt, Slack, Jira, emails and reports")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    return folder(a) if a.path.is_dir() else chain(a)


if __name__ == "__main__":
    sys.exit(main())
