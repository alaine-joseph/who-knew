"""A ready-made entailment model as a comparison: does the report entail the warning?

The model is cross-encoder/nli-deberta-v3-small (Apache 2.0) in the 8-bit ONNX version of huggingface.co/Xenova/nli-deberta-v3-small.
Sentences are paired as in SummaC's zero-shot method (Laban et al., 2022), with the direction turned round: SummaC asks whether the source
supports the summary, and here the question is whether the report still says what the warning said. Needs `pip install tokenizers`.
"""
from functools import cache
from pathlib import Path

import numpy as np

from whoknew.text import sentences

ENTAILMENT = 1  # id2label in the model's config.json: contradiction, entailment, neutral


def entailment(folder: Path):
    import onnxruntime
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    session = onnxruntime.InferenceSession(str(folder / "onnx/model_quantized.onnx"), providers=["CPUExecutionProvider"])
    names = {i.name for i in session.get_inputs()}

    @cache
    def one(premise: str, hypothesis: str) -> float:
        e = tokenizer.encode(premise, hypothesis)
        feed = {"input_ids": e.ids, "attention_mask": e.attention_mask, "token_type_ids": e.type_ids}
        logits = session.run(None, {n: np.array([v], dtype=np.int64) for n, v in feed.items() if n in names})[0][0]
        p = np.exp(logits - logits.max())
        return float(p[ENTAILMENT] / p.sum())

    def value(warning: str, report: str) -> float:
        return float(np.mean([max(one(p, s) for p in [*sentences(report), report]) for s in sentences(warning) or [warning]]))
    return value
