import sys
from collections import Counter
from dataclasses import astuple
from pathlib import Path

import pytest

import build_docs
from evals.cases import DEV, HELD
from evals.run import SETS, busy, score
from whoknew import (
    INTACT,
    REVERSED,
    SAID_FIXED,
    SILENT,
    SOFTENED,
    UNSURE,
    Layer,
    compare,
    meaning,
    measure,
    parse,
    text,
    trace,
    warnings_in,
)
from whoknew.facts import kept
from whoknew.relay import relay

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def alike():
    return meaning.load()


def test_the_challenger_chain(alike):
    found = trace(parse((ROOT / "examples/challenger.md").read_text(encoding="utf-8")), alike)
    limit = next(w for w in found if "53" in w.text)
    assert [s.verdict for s in limit.steps] == [REVERSED, SILENT]
    life = next(w for w in found if "loss of human life" in w.text)
    assert life.steps[-1].verdict == SILENT
    assert all("how bad it could get" in s.lost for s in life.steps[:-1])


def test_the_other_real_cases(alike):
    (hazard,) = trace(parse((ROOT / "examples/columbia.md").read_text(encoding="utf-8")), alike)
    assert [s.verdict for s in hazard.steps] == [UNSURE, SILENT]
    test, sensor = trace(parse((ROOT / "examples/737-max.md").read_text(encoding="utf-8")), alike)
    assert (test.steps[0].verdict, sensor.steps[0].verdict) == (SILENT, UNSURE)


def test_a_warning_that_survives_is_left_alone(alike):
    said = "Do not ship the release: it leaks session tokens."
    (w,) = trace([Layer("Engineer", said), Layer("Manager", said), Layer("CEO", said)], alike)
    assert w.died is None and w.question is None


def test_names_the_layer_where_it_died(alike):
    said = "Do not ship the release: it leaks session tokens."
    layers = [Layer("Engineer", said), Layer("Lead", said), Layer("Director", "The release is approved."), Layer("CEO", "Sales grew.")]
    (w,) = trace(layers, alike)
    assert w.died.who == "Director" and w.died.verdict == REVERSED
    assert "does the person who raised it agree?" in w.question


@pytest.mark.parametrize("report,verdict,lost", [
    ("The backup generator has some issues.", SOFTENED, {"how bad it could get", "the number", "what to do about it", "the certainty"}),
    ("The backup generator failed 3 of 5 tests.", UNSURE, {"what to do about it"}),
])
def test_says_what_was_lost(report, verdict, lost):
    step = compare("The backup generator failed 3 of 5 tests and must be replaced.", report)
    assert step.verdict == verdict and set(step.lost) == lost


def test_good_news_is_not_a_warning():
    assert warnings_in("No failures were found. The release is ready. We hired two people.") == []


def test_same_subject_is_not_the_same_warning(alike):
    assert compare("If the only person who knows the mainframe leaves, billing stops.", "Billing revenue rose 3%.",
                   alike=alike).verdict == SILENT


def test_unrelated_problems_do_not_hide_a_missing_warning(alike):
    for cases in (DEV, HELD):
        n = score(busy(cases), alike)
        assert n["damaged passed"] == n["healthy flagged"] == n["healthy unsure"] == n["damaged keyword"] == 0


def test_reworded_warning_needs_the_vector_model(alike):
    pair = ("Close the bridge: it was never inspected and could collapse.", "Shut the crossing. Nobody has checked it and it may fall down.")
    assert compare(*pair).verdict == SILENT
    assert compare(*pair, alike=alike).verdict != SILENT


def test_empty_and_single_layers():
    assert parse("no headings") == [] and trace([]) == [] and trace([Layer("A", "It will fail.")]) == []
    assert compare("It will fail.", "").verdict != INTACT


def test_page_runs_the_same_code():
    for f in build_docs.FILES:
        assert (ROOT / "docs/whoknew" / f).read_bytes() == (ROOT / "whoknew" / f).read_bytes(), "run python build_docs.py"
    assert (ROOT / "docs/case.js").read_text(encoding="utf-8") == build_docs.case(), "run python build_docs.py"
    assert (ROOT / "docs/pairs.js").read_text(encoding="utf-8") == build_docs.labels(), "run python build_docs.py"


def test_describing_a_failure_is_not_an_instruction():
    step = compare("The secondary seal cannot respond and will fail.", "The secondary seal is slow and will fail.")
    assert "what to do about it" not in step.lost


def test_no_damaged_warning_is_called_fine_and_few_healthy_ones_are_accused(alike):
    totals = sum((score(cases, alike) for cases in SETS.values()), Counter())
    assert totals["damaged passed"] == 0
    assert totals["healthy flagged"] <= 12 and score(SETS["reworded 6 (CLEAN: rules frozen before it)"], alike)["healthy flagged"] <= 2


def test_it_says_so_when_it_cannot_tell(alike):
    step = compare("The night nurse is looking after 34 patients alone.", "One nurse covers 34 people overnight.", alike=alike)
    assert step.verdict in (INTACT, UNSURE)
    step = compare("The hearing aid heats up and burns the skin. Withdraw it.",
                   "Take the hearing aid off the market. People are getting burns from it.", alike=alike)
    assert step.verdict == UNSURE


@pytest.mark.parametrize("sentence,want", [
    ("The pump failed and may kill a patient; stop using it today.", (3, 2, 1, 2)),
    ("We are looking into a minor issue.", (1, 0, 1, 1)),
    ("Revenue grew 4%.", (0, 0, 0, 0)),
])
def test_the_four_measures(sentence, want):
    assert astuple(measure(sentence)) == want


@pytest.mark.parametrize("sentence,want", [
    ("The certificate was replaced and tested.", True), ("It will be fixed soon.", False), ("Not fixed yet.", False),
    ("Do not launch until it is resolved.", False), ("The leak is fixed.", True), ("It should be repaired.", False),
])
def test_a_plan_to_fix_is_not_a_fix(sentence, want):
    assert text.says_fixed(sentence) == want


def test_a_claim_of_a_fix_needs_a_record(alike):
    (w,) = trace([Layer("Engineer", "The partner API leaks customer addresses."), Layer("Manager", "The partner API leak has been resolved.")], alike)
    assert w.died.verdict == SAID_FIXED and "Who close to the work confirmed" in w.question


def test_fact_check_rule(alike):
    assert kept("Four people died in the fire.", ["A fire killed four people in Leeds, where the four died at home."], alike)
    assert not kept("Four people died in the fire.", ["The council will review its budget."], alike)
    assert not kept("Four people died in the fire.", [], alike)


def test_relay_follows_only_the_original_report():
    ai = [sys.executable, "-c", "import sys; print(sys.stdin.read().split(chr(10)*2, 1)[1].split('.')[0] + '.')"]
    layers = relay("Sales are fine. The brakes fail.", ai, 2)
    assert [x.text for x in layers] == ["Sales are fine. The brakes fail.", "Sales are fine.", "Sales are fine."]
    with pytest.raises(RuntimeError):
        relay("x", [sys.executable, "-c", "raise SystemExit(1)"], 1)
