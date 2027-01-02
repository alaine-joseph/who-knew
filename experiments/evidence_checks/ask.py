"""Calls to the models. Nothing here runs unless config.json says that spending was approved and every price was checked."""
import json
import os
import threading
import time
import uuid
from pathlib import Path

from experiments.evidence_checks.budget import Ledger, price, worst
from experiments.evidence_checks.data import VERDICTS
from experiments.evidence_checks.prompts import SCHEMA

HERE = Path(__file__).parent
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
OVERHEAD = 1000  # tokens that vendors may add for the answer format
TRIES = 4
UNREADABLE = {"verdict": "UNSURE", "warning_quote": "", "report_quote": "", "reason": "no usable answer", "confidence": 0}


class NotAllowed(Exception):
    """Spending wasn't approved, or a price wasn't checked."""


def allowed(config: dict) -> None:
    if not config["approved_to_spend"]:
        raise NotAllowed("approved_to_spend is false in config.json")
    if unchecked := [m["id"] for m in config["models"].values() if not m["price_verified"]]:
        raise NotAllowed(f"price not checked on the vendor's own page: {', '.join(unchecked)}")


def anthropic_call(model: str, prompt: str, config: dict, client=None) -> dict:
    if client is None:
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["EXPERIMENT_ANTHROPIC_KEY"], max_retries=0, timeout=120)  # a hidden retry could be billed twice
    r = client.messages.create(model=model, max_tokens=config["max_output_tokens"], messages=[{"role": "user", "content": prompt}],
                               output_config={"effort": config["effort"], "format": {"type": "json_schema", "schema": SCHEMA}})
    text = next((b.text for b in reversed(r.content) if b.type == "text"), "") if r.stop_reason == "end_turn" else ""
    return {"text": text, "stop": r.stop_reason, "model": r.model, "input_tokens": r.usage.input_tokens,
            "output_tokens": r.usage.output_tokens, "cached_tokens": 0, "cache_write_tokens": 0}  # caching is off unless asked for


def openai_call(model: str, prompt: str, config: dict, client=None) -> dict:
    if client is None:
        import openai
        client = openai.OpenAI(api_key=os.environ["EXPERIMENT_OPENAI_KEY"], max_retries=0, timeout=120)
    r = client.responses.create(model=model, input=prompt, max_output_tokens=config["max_output_tokens"], reasoning={"effort": config["effort"]}, store=False,
                                text={"format": {"type": "json_schema", "name": "verdict", "strict": True, "schema": SCHEMA}})
    return {"text": r.output_text if r.status == "completed" else "", "stop": r.status, "model": r.model,
            "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens,
            "cached_tokens": r.usage.input_tokens_details.cached_tokens, "cache_write_tokens": r.usage.input_tokens_details.cache_write_tokens}


CALL = {"anthropic": anthropic_call, "openai": openai_call}


def answer(text: str) -> dict:
    """The model's answer, or UNSURE if it can't be read."""
    try:
        a = json.loads(text)
        ok = a["verdict"] in VERDICTS and all(isinstance(a[k], str) for k in ("warning_quote", "report_quote", "reason")) and 0 <= a["confidence"] <= 100
    except (ValueError, KeyError, TypeError):
        ok = False
    return a if ok else dict(UNREADABLE)


class Asker:
    """Asks, pays and keeps every raw answer. The same question for the same model is never paid for twice."""

    def __init__(self, folder: Path, config: dict = CONFIG, call=None, wait: float = 5):
        if call is None:
            allowed(config)
        self.config, self.call, self.raw, self.wait = config, call or CALL, folder / "raw.jsonl", wait
        self.ledger = Ledger(folder / "ledger.jsonl", config["cap_usd"])
        self.lock, self.done = threading.Lock(), {}
        for line in self.raw.read_text(encoding="utf-8").splitlines() if self.raw.exists() else []:
            e = json.loads(line)
            self.done[e["model_name"], e["case"], e["step"]] = e

    def ask(self, name: str, case: str, step: str, prompt: str) -> dict:
        if kept := self.done.get((name, case, step)):
            return kept
        m = self.config["models"][name]
        for attempt in range(TRIES):
            call = f"{name}/{case}/{step}/{uuid.uuid4().hex[:8]}"
            self.ledger.reserve(call, m["vendor"], worst(m, prompt, OVERHEAD, self.config["max_output_tokens"]))
            start = time.monotonic()
            try:
                r = self.call[m["vendor"]](m["id"], prompt, self.config)
                break
            except Exception as error:  # a busy server: try again, and keep the failed try counted at its worst price
                status = getattr(error, "status_code", 0)
                if attempt == TRIES - 1 or not (status == 429 or status >= 500):
                    raise
                time.sleep(self.wait * 2 ** attempt)
        seconds = time.monotonic() - start
        usd = price(m, r)
        self.ledger.settle(call, usd)
        e = {"model_name": name, "case": case, "step": step, **r, "seconds": round(seconds, 3), "usd": usd, "answer": answer(r["text"])}
        with self.lock, self.raw.open("a", encoding="utf-8") as f:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
        self.done[name, case, step] = e
        return e
