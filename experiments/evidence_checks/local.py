"""Open models on this computer. There is no network code here, so nothing can cost money.

Every raw answer is kept in a file, and the same question is never asked twice. Download the models first, see PROTOCOL.md.
"""
import hashlib
import json
import math
import re
import time
from pathlib import Path

from experiments.evidence_checks.data import VERDICTS
from experiments.evidence_checks.prompts import SCHEMA

HERE = Path(__file__).parent
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
UNREADABLE = {"report_quote": "", "reason": "no usable answer", "verdict": "UNSURE"}


ONE_WORD = re.compile(r"\b(intact|softened|reversed|silent|unsure)\b", re.IGNORECASE)


def answer(text: str) -> dict:
    """The model's answer, or UNSURE if it can't be read."""
    try:
        a = json.loads(text)
        ok = a["verdict"] in VERDICTS and all(isinstance(a[k], str) for k in UNREADABLE)
    except (ValueError, KeyError, TypeError):
        ok = False
    return {k: a[k] for k in UNREADABLE} if ok else dict(UNREADABLE)


def first_word(text: str) -> dict:
    """For the question of evaluation 1, which is answered freely: the first verdict that the model names, or UNSURE."""
    found = ONE_WORD.search(text)
    return UNREADABLE | ({"reason": "", "verdict": found[0].upper()} if found else {})


def spread(pieces: list[str], logs: list[float]) -> float:
    """Probability, 0 to 100, that the model gave to the verdict it wrote: the product over the verdict's own tokens."""
    text, found = "".join(pieces), None
    for found in re.finditer(r'"verdict"\s*:\s*"([A-Z_]+)', text):
        pass
    if not found:
        return 0.0
    at, total = 0, 0.0
    for piece, log in zip(pieces, logs, strict=True):
        if at < found.end(1) and at + len(piece) > found.start(1):
            total += log
        at += len(piece)
    return 100 * math.exp(total)


def no_reasoning(llm):
    """Every model answers directly. Granite's own template opens a block for reasoning, and an enforced format would then start inside that block."""
    from llama_cpp.llama_chat_format import Jinja2ChatFormatter
    token = llm._model.token_get_text
    chat = Jinja2ChatFormatter("{%- set enable_thinking = false -%}" + llm.metadata["tokenizer.chat_template"],
                               eos_token=token(llm.token_eos()), bos_token=token(llm.token_bos()), stop_token_ids=[llm.token_eos()])
    if chat(messages=[{"role": "user", "content": "hello"}]).prompt.rstrip().endswith("<think>"):
        raise ValueError("the reasoning block is still open")
    return chat.to_chat_handler()


def load(name: str, folder: Path):
    """A function from a prompt to a raw answer."""
    import llama_cpp
    import numpy as np
    m, path = CONFIG["models"][name], folder / CONFIG["models"][name]["file"]
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != m["sha256"]:
            raise ValueError(f"{path.name} isn't the file named in config.json")
    llm = llama_cpp.Llama(str(path), n_ctx=CONFIG["context"], n_threads=CONFIG["threads"], seed=CONFIG["seed"], verbose=False)
    llm.chat_handler = no_reasoning(llm)
    full = llama_cpp.LlamaGrammar.from_json_schema(json.dumps(SCHEMA), verbose=False)

    def ask(prompt: str, one_word: bool = False) -> dict:
        kept: list = []  # for each written token: itself and its log probability, before the answer format is enforced

        def watch(ids, scores):
            if watch.last is not None:
                kept.append((int(ids[-1]), float(watch.last[ids[-1]])))
            top = scores - scores.max()
            watch.last = top - np.log(np.exp(top).sum())
            return scores
        watch.last = None
        start = time.monotonic()
        r = llm.create_chat_completion([{"role": "user", "content": prompt}], grammar=None if one_word else full, temperature=CONFIG["temperature"],
                                       max_tokens=20 if one_word else CONFIG["max_output_tokens"], logits_processor=llama_cpp.LogitsProcessorList([watch]))
        text = r["choices"][0]["message"]["content"] or ""
        pieces = [llm.detokenize([i], special=True).decode("utf-8", "ignore") for i, _ in kept]
        return {"text": text, "stop": r["choices"][0]["finish_reason"], "confidence": round(spread(pieces, [p for _, p in kept]), 4),
                "input_tokens": r["usage"]["prompt_tokens"], "output_tokens": r["usage"]["completion_tokens"], "seconds": round(time.monotonic() - start, 3)}
    return ask


class Asker:
    """Asks one model and keeps every raw answer, so that an interrupted run goes on where it stopped."""

    def __init__(self, name: str, folder: Path, ask):
        self.name, self.ask_model, self.raw = name, ask, folder / f"raw-{name}.jsonl"
        folder.mkdir(parents=True, exist_ok=True)
        lines = self.raw.read_text(encoding="utf-8").splitlines() if self.raw.exists() else []
        self.done = {(e["case"], e["step"]): e for e in map(json.loads, lines)}

    def ask(self, case: str, step: str, prompt: str, **options) -> dict:
        if (case, step) not in self.done:
            r = self.ask_model(prompt, **options)
            e = {"case": case, "step": step, **r, "answer": (first_word if options.get("one_word") else answer)(r["text"])}
            with self.raw.open("a", encoding="utf-8") as f:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
            self.done[case, step] = e
        return self.done[case, step]
