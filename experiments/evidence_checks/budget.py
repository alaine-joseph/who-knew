"""A spending limit that a mistake in the code can't talk its way past. Every call is reserved at its worst price before it is made."""
import json
import threading
from pathlib import Path


class OverBudget(Exception):
    """The next call could cross the limit, so it isn't made."""


class Ledger:
    """One line per event in a file, so that the limit also holds after a crash or a restart."""

    def __init__(self, path: Path, caps: dict[str, float]):
        self.path, self.caps, self.lock, self.held = path, caps, threading.Lock(), {}
        for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
            e = json.loads(line)
            self.held[e["call"]] = (e["vendor"], e["usd"])  # a later line for the same call replaces its reservation

    def spent(self, vendor: str) -> float:
        return sum(usd for v, usd in self.held.values() if v == vendor)

    def _write(self, kind: str, call: str, vendor: str, usd: float) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"event": kind, "call": call, "vendor": vendor, "usd": usd}) + "\n")
            f.flush()
        self.held[call] = (vendor, usd)

    def reserve(self, call: str, vendor: str, usd: float) -> None:
        with self.lock:
            if call in self.held:
                raise ValueError(f"{call} was already reserved")
            if self.spent(vendor) + usd > self.caps[vendor]:
                raise OverBudget(f"{vendor}: ${self.spent(vendor):.4f} spent or reserved, next call up to ${usd:.4f}, limit ${self.caps[vendor]:.2f}")
            self._write("reserved", call, vendor, usd)

    def settle(self, call: str, usd: float) -> None:
        """The real price. A call that failed without a usage report is never settled, so its worst price stays counted."""
        with self.lock:
            self._write("paid", call, self.held[call][0], usd)


def price(model: dict, usage: dict) -> float:
    """The real price from the vendor's own token counts."""
    p = model["usd_per_million"]
    plain = usage["input_tokens"] - usage["cached_tokens"] - usage["cache_write_tokens"]
    return (plain * p["input"] + usage["cached_tokens"] * p["cached"] + usage["cache_write_tokens"] * p["cache_write"]
            + usage["output_tokens"] * p["output"]) / 1e6


def worst(model: dict, prompt: str, overhead: int, max_output: int) -> float:
    """A token is at least one byte long, so the number of bytes is a safe upper limit for the prompt. Cache writes are the dearest input."""
    p = model["usd_per_million"]
    return ((len(prompt.encode()) + overhead) * p["cache_write"] + max_output * p["output"]) / 1e6
