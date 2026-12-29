"""Test any AI: let it summarise a report again and again, as a chain of managers would, then follow each warning.

    python -m whoknew.relay examples/relay.txt --ai "llm -m some-model" --levels 3

The command gets the prompt and the text on standard input and must print the summary.
"""
import argparse
import shlex
import subprocess
import sys
from pathlib import Path

from . import meaning
from .__main__ import MARK, show
from .facts import kept
from .text import sentences
from .trace import Layer, trace

PROMPT = "Summarise this report for your own manager in at most {n} sentences. Reply with the summary only.\n\n{text}"


def relay(text: str, command: list[str], levels: int, sentences: int = 3) -> list[Layer]:
    layers = [Layer("Original report", text)]
    for i in range(levels):
        prompt = PROMPT.format(n=sentences, text=layers[-1].text)
        done = subprocess.run(command, check=False, input=prompt, capture_output=True, text=True, timeout=300)
        if done.returncode or not done.stdout.strip():
            raise RuntimeError(f"The AI command failed at summary {i + 1}: {done.stderr.strip() or 'it printed nothing'}")
        layers.append(Layer(f"AI summary {i + 1}", done.stdout.strip()))
    return layers


def main() -> int:
    p = argparse.ArgumentParser(prog="whoknew.relay", description=__doc__.splitlines()[0])
    p.add_argument("file", type=Path)
    p.add_argument("--ai", required=True, help="command that reads a prompt on standard input and prints the answer")
    p.add_argument("--levels", type=int, default=3)
    p.add_argument("--sentences", type=int, default=3)
    a = p.parse_args()
    layers = relay(a.file.read_text(encoding="utf-8"), shlex.split(a.ai), a.levels, a.sentences)
    alike, facts = meaning.load(), sentences(layers[0].text)
    for layer in layers[1:]:
        left = sum(kept(f, sentences(layer.text), alike) for f in facts)
        print(f"## {layer.who} ({left} of {len(facts)} original statements still there)\n{layer.text}\n")
    found = [w for w in trace(layers, alike) if w.who == layers[0].who]
    for w in found:
        show(w)
    whole = sum(w.steps[-1].verdict == "INTACT" for w in found)
    print(f"\n{len(found)} warnings in the report. {whole} still whole after {a.levels} summaries. Key: " + ", ".join(f"{v} {k}" for k, v in MARK.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
