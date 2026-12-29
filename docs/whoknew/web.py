"""Glue for the browser page: Python decides, JavaScript only runs the vector model."""
import json
from dataclasses import asdict

from . import text
from .meaning import WordPiece
from .trace import ANCHORS, Layer, trace, warnings_in


def plan(layers_json: str, vocab: str) -> str:
    """Every sentence that needs a vector, already tokenized."""
    layers = json.loads(layers_json)
    needed = {s for x in layers for s in text.sentences(x["text"])} | {w for x in layers for w in warnings_in(x["text"])} | set(ANCHORS)
    tokenizer = WordPiece(vocab)
    return json.dumps({s: tokenizer.encode(s) for s in sorted(needed)})


def run(layers_json: str, vectors_json: str) -> str:
    vectors = json.loads(vectors_json)

    def alike(a: str, b: str) -> float:
        return sum(x * y for x, y in zip(vectors[a], vectors[b]))

    found = trace([Layer(**x) for x in json.loads(layers_json)], alike)
    return json.dumps([{**asdict(w), "question": w.question} for w in found])
