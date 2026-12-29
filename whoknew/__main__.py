import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from . import meaning
from .trace import INTACT, parse, trace

MARK = {"INTACT": "●", "SOFTENED": "◐", "REVERSED": "✕", "SILENT": "○"}


def main() -> int:
    p = argparse.ArgumentParser(prog="whoknew", description="Find the layer where a warning died.")
    p.add_argument("file", type=Path, help="a chain of reports, bottom layer first, each under a '## Name' heading")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    layers = parse(a.file.read_text(encoding="utf-8"))
    if len(layers) < 2:
        print("Need at least two layers, each under a '## Name' heading.", file=sys.stderr)
        return 2
    found = trace(layers, meaning.load())
    if a.json:
        print(json.dumps([{**asdict(w), "question": w.question} for w in found], indent=2, ensure_ascii=False))
    else:
        for w in found:
            print(f'\n"{w.text}"\n  {w.who}')
            for s in w.steps:
                note = "" if s.verdict == INTACT else f"  lost: {', '.join(s.lost)}"
                print(f"  {MARK[s.verdict]} {s.verdict:<9} {s.who}{note}")
            if w.question:
                print(f"  ASK: {w.question}")
        dead = sum(w.died is not None for w in found)
        print(f"\n{len(found)} warnings raised. {dead} did not reach {layers[-1].who} whole.")
    return 1 if any(w.died for w in found) else 0


if __name__ == "__main__":
    sys.exit(main())
