"""The feasibility experiment: its data split, its spending limit, its checks and its comparison rules. No test asks a model."""
import copy
import json
import random
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest

from evals.evaluate import read
from experiments.evidence_checks import ask, data, prompts, resolution, run, score, stats
from experiments.evidence_checks.budget import Ledger, OverBudget, price, worst
from experiments.evidence_checks.checks import Objection, amounts, authentic, object_to, settled

PAIRS = data.pairs()
CONFIG = copy.deepcopy(ask.CONFIG) | {"runs": {m: 2 for m in ask.CONFIG["models"]}}
SAID = {"verdict": "INTACT", "warning_quote": "", "report_quote": "", "reason": "", "confidence": 80}


def reply(**changes):
    return {"text": json.dumps(SAID | changes), "stop": "end", "model": "fake", "input_tokens": 1000, "output_tokens": 100, "cached_tokens": 0, "cache_write_tokens": 0}


def asker(folder, call, config=CONFIG):
    return ask.Asker(folder, config, {"anthropic": call, "openai": call}, wait=0)


# data and verdicts

def test_the_feasibility_pairs_share_nothing_with_evaluation_1():
    used = read("cases.json")["cases"]
    assert (len(PAIRS["feasibility"]), len(PAIRS["build"])) == (147, 39)
    assert not {c["warning"] for c in PAIRS["feasibility"]} & {c["warning"] for c in used + PAIRS["build"]}
    assert not {(c["warning"], c["report"]) for c in PAIRS["build"]} & {(c["warning"], c["report"]) for c in used}


def test_an_unsupported_claim_is_never_resolved():
    assert data.FROM_RULES["SAID FIXED"] == "CLAIMED_FIXED" and "RESOLVED" not in data.FROM_RULES.values()
    assert data.side("CLAIMED_FIXED") == "damaged" and data.side("RESOLVED") == "healthy" and data.side("UNSURE") == "unsure"
    assert all(v in prompts.GUIDE for v in data.VERDICTS)


def test_the_guide_gives_no_case_away():
    for c in (*PAIRS["feasibility"], *PAIRS["build"], *resolution.pairs()):
        assert c["warning"] not in prompts.GUIDE and c["report"] not in prompts.GUIDE


def test_critical_warnings_exist():
    groups = json.loads((run.HERE / "critical.json").read_text(encoding="utf-8"))["groups"]
    assert set(groups) <= {c["group"] for c in PAIRS["feasibility"]}


# checks

def test_a_quote_must_be_real_but_real_words_need_not_support_anything():
    assert authentic("The  “Pumps” are losing.", 'Today the "pumps" are losing. More soon')
    assert not authentic("pumps are failing", "the pumps are losing") and not authentic(" ", "anything")


def test_amounts_are_the_same_in_other_words():
    assert amounts("off for two days") == amounts("off for 48 hours") == {"48h"}
    assert amounts("1.4 million") == amounts("1,400,000") and amounts("40 percent") == amounts("40%") != amounts("40")


def test_checks_object_to_lost_facts_and_to_unnamed_fixes():
    w = "The tank holds 9 tonnes too much and will explode. Stop filling it today."
    groups = {o.group for o in object_to(SAID | {"report_quote": "The tank is fine"}, w, "The tank is fine.")}
    assert groups == {"facts", "severity", "action"}
    assert not object_to(SAID | {"verdict": "UNSURE"}, w, "The tank is fine.")
    fixed = SAID | {"verdict": "RESOLVED", "report_quote": "The tank is resolved"}
    assert any("what was done" in o.text for o in object_to(fixed, w, "The tank is resolved."))
    assert "facts" not in {o.group for o in object_to(SAID, w, "The tank is fine.", without=("facts",))}


def test_a_verdict_without_real_words_does_not_stand():
    assert not settled(SAID | {"report_quote": "made up"}, "the report") and settled(SAID | {"verdict": "SILENT"}, "the report")


# spending limit

def test_nothing_is_asked_until_spending_is_approved(tmp_path):
    with pytest.raises(ask.NotAllowed):
        ask.Asker(tmp_path, CONFIG | {"approved_to_spend": False})
    bad = copy.deepcopy(CONFIG) | {"approved_to_spend": True}
    bad["models"]["gpt-small"]["price_verified"] = False
    with pytest.raises(ask.NotAllowed):
        ask.Asker(tmp_path, bad)


def test_the_limit_holds_with_many_calls_at_once_and_after_a_restart(tmp_path):
    ledger = Ledger(tmp_path / "l.jsonl", {"v": 1.0})

    def one(i):
        try:
            ledger.reserve(str(i), "v", 0.3)
            return True
        except OverBudget:
            return False
    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(one, range(20))) == 3
    again = Ledger(tmp_path / "l.jsonl", {"v": 1.0})
    assert again.spent("v") == pytest.approx(0.9)
    with pytest.raises(OverBudget):
        again.reserve("x", "v", 0.3)
    again.settle(next(iter(again.held)), 0.05)
    again.reserve("x", "v", 0.3)


def test_over_the_limit_the_vendor_is_not_called(tmp_path):
    called = []
    a = asker(tmp_path, lambda *x: called.append(x), CONFIG | {"cap_usd": {"anthropic": 0.0001, "openai": 0.0001}})
    with pytest.raises(OverBudget):
        a.ask("gpt-large", "F001", "1-first", "hello")
    assert not called


def test_the_reserved_price_is_never_below_the_real_one():
    for m in CONFIG["models"].values():
        prompt = prompts.first(PAIRS["feasibility"][0])
        most = {"input_tokens": len(prompt.encode()) + ask.OVERHEAD, "output_tokens": CONFIG["max_output_tokens"], "cached_tokens": 0}
        for written in (0, most["input_tokens"]):
            assert price(m, most | {"cache_write_tokens": written}) <= worst(m, prompt, ask.OVERHEAD, CONFIG["max_output_tokens"]) + 1e-12


def test_an_answer_is_paid_once_and_kept(tmp_path):
    called = []

    def call(*x):
        called.append(x)
        return reply()
    assert asker(tmp_path, call).ask("gpt-small", "F001", "1-first", "hello")["answer"] == SAID
    assert asker(tmp_path, call).ask("gpt-small", "F001", "1-first", "hello")["answer"] == SAID
    assert len(called) == 1


def test_a_busy_server_is_asked_again_and_the_failed_try_stays_counted(tmp_path):
    class Busy(Exception):
        status_code = 429
    tries = []

    def call(*_):
        tries.append(1)
        if len(tries) < 3:
            raise Busy
        return reply()
    a = asker(tmp_path, call)
    e = a.ask("gpt-small", "F001", "1-first", "hello")
    top = worst(CONFIG["models"]["gpt-small"], "hello", ask.OVERHEAD, CONFIG["max_output_tokens"])
    assert a.ledger.spent("openai") == pytest.approx(2 * top + e["usd"])


@pytest.mark.parametrize("text", ["", "{", "[]", "3", '{"verdict": "FINE"}', json.dumps(SAID | {"confidence": 101}), json.dumps(SAID | {"reason": None})])
def test_an_unreadable_answer_counts_as_unsure(text):
    assert ask.answer(text)["verdict"] == "UNSURE"


# comparison rules

def test_equal_coverage_keeps_the_surest_and_splits_ties():
    assert stats.keep([90, 80, 80, 10, 99], [1, 1, 1, 1, 0], 2).tolist() == [1, 0.5, 0.5, 0, 0]
    a, b, n = stats.equal_coverage(([1, 2, 3], [1, 1, 1]), ([5, 5, 5], [1, 0, 0]))
    assert n == 1 and a.tolist() == [0, 0, 1] and b.tolist() == [1, 0, 0]
    assert stats.keep([1, 2], [0, 0], 0).tolist() == [0, 0]


def test_the_sign_flip_counts_clusters_not_cases():
    assert stats.sign_flip([1] * 60, np.arange(60)) < 0.001
    assert stats.sign_flip([1] * 60, np.arange(60) % 6) == pytest.approx(2 / 64)
    assert stats.sign_flip([0, 0], [1, 2]) == 1


def test_only_being_more_suspicious_gains_nothing():
    damaged = np.array([True] * 50 + [False] * 50)
    missed, accused = np.where(damaged, -0.2, 0), np.where(damaged, 0, 0.2)
    assert stats.balanced_error(missed, accused, damaged).sum() == pytest.approx(0)


def test_rates_keep_abstentions_in_the_denominator():
    cases = [{"id": str(i), "warning": "", "report": "", "label": y, "group": i} for i, y in enumerate(("SILENT", "SOFTENED", "INTACT", "RESOLVED"))]
    c = score.Cases(cases, {0})
    said = ("UNSURE", "INTACT", "CLAIMED_FIXED", "RESOLVED")
    d = score.describe(c, c.table([{"case": str(i), "verdict": v, "confidence": 50} for i, v in enumerate(said)]))
    assert d["missed, of damaged"] == 50 and d["accused, of healthy"] == 50 and d["answered, of damaged critical"] == 0
    assert d["right side, of all"] == 25 and d["right side, of answered"] == 33.3
    with pytest.raises(ValueError):
        c.table([{"case": "0", "verdict": "SILENT", "confidence": 1}])


def test_the_same_budget_baseline_has_exactly_as_many_calls(tmp_path):
    cases = PAIRS["build"][:12]
    answers = iter(range(10**6))

    def call(model, prompt, config):
        i = next(answers)
        return reply(verdict=data.VERDICTS[i % 7], confidence=i * 37 % 101)
    rows = run.run(asker(tmp_path, call), cases)
    calls = {}
    for r in rows:
        calls[r["system"], r["model"], r["run"]] = calls.get((r["system"], r["model"], r["run"]), 0) + r["calls"]
    for m in CONFIG["models"]:
        for n in (1, 2):
            assert calls["once", m, n] == 12 and calls["twice", m, n] == 24
            assert calls["checked", m, n] == calls["twice, same budget", m, n]
    result = score.score(cases, rows, set(), {"rules": score.rules(cases)})
    assert json.loads(json.dumps(result))["decision"]["go"] in (True, False)


def test_identical_systems_show_no_difference():
    cases = PAIRS["feasibility"]
    c = score.Cases(cases, set())
    t = c.table([{"case": x["id"], "verdict": "INTACT" if i % 3 else "SILENT", "confidence": i % 10} for i, x in enumerate(cases)])
    d = score.against(c, [t], [t])
    assert d["difference in balanced error, points"] == 0 and d["p of balanced error, exploratory"] == 1


def test_meaningless_objections_gain_nothing(tmp_path, monkeypatch):
    """The whole path from first answer to comparison must not favour the checks by itself."""
    random.seed(5)
    monkeypatch.setattr(run, "object_to", lambda *_: [Objection("facts", "x")] if random.random() < 0.6 else [])
    small = {m: v for m, v in CONFIG["models"].items() if m.endswith("small")}
    config = CONFIG | {"models": small, "runs": {m: 4 for m in small}, "workers": 1, "cap_usd": {"anthropic": 99, "openai": 99}}
    rows = run.run(asker(tmp_path, run.made_up, config), PAIRS["feasibility"])
    result = score.score(PAIRS["feasibility"], rows, set(), {})["small models together, checked against"]["twice, same budget"]
    assert abs(result["difference in balanced error, points"]) < 5
