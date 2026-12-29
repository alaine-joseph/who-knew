"""Sentence vectors from all-MiniLM-L6-v2, run locally, so a reworded warning still counts as passed on."""
import unicodedata
from functools import lru_cache
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent.parent / "docs" / "model"
MAX_TOKENS = 256


def _is_punctuation(c: str) -> bool:
    return (c.isascii() and not c.isalnum() and not c.isspace()) or unicodedata.category(c).startswith("P")


def _words(text: str) -> list[str]:
    return "".join(f" {c} " if _is_punctuation(c) else c for c in text).split()


class WordPiece:
    """The BERT uncased tokenizer, small enough to run unchanged in the browser."""

    def __init__(self, vocab: str):
        self.ids = {w: i for i, w in enumerate(vocab.splitlines())}

    def encode(self, text: str) -> list[int]:
        text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
        out = [self.ids["[CLS]"]]
        for word in _words(text):
            out += self._pieces(word)
        return out[: MAX_TOKENS - 1] + [self.ids["[SEP]"]]

    def _pieces(self, word: str) -> list[int]:
        out, start = [], 0
        while start < len(word):
            for end in range(len(word), start, -1):
                piece = ("##" if start else "") + word[start:end]
                if piece in self.ids:
                    out.append(self.ids[piece])
                    start = end
                    break
            else:
                return [self.ids["[UNK]"]]
        return out


def load():
    """Returns similarity(a, b) between two sentences, from -1 to 1."""
    import numpy as np
    import onnxruntime as ort

    session = ort.InferenceSession(str(MODEL_DIR / "model.onnx"))
    names = [i.name for i in session.get_inputs()]
    tokenizer = WordPiece((MODEL_DIR / "vocab.txt").read_text(encoding="utf-8"))

    @lru_cache(maxsize=65536)
    def vector(text: str):
        ids = tokenizer.encode(text)
        feed = {"input_ids": ids, "attention_mask": [1] * len(ids), "token_type_ids": [0] * len(ids)}
        out = session.run(None, {n: np.array([feed[n]], dtype=np.int64) for n in names})[0]
        v = out[0].mean(axis=0) if out.ndim == 3 else out[0]
        return v / np.linalg.norm(v)

    return lambda a, b: float(vector(a) @ vector(b))
