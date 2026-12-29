from pathlib import Path

import pytest

import build_docs
from evals.cases import DEV, HELD
from evals.run import busy, score
from whoknew import INTACT, REVERSED, SILENT, SOFTENED, Layer, compare, meaning, parse, trace, warnings_in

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
    assert [s.verdict for s in hazard.steps] == [SOFTENED, SILENT]
    test, sensor = trace(parse((ROOT / "examples/737-max.md").read_text(encoding="utf-8")), alike)
    assert (test.steps[0].verdict, sensor.steps[0].verdict) == (SILENT, SOFTENED)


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


@pytest.mark.parametrize("report,lost", [
    ("The backup generator has some issues.", {"how bad it could get", "the number", "what to do about it", "the certainty"}),
    ("The backup generator failed 3 of 5 tests.", {"what to do about it"}),
])
def test_says_what_was_lost(report, lost):
    step = compare("The backup generator failed 3 of 5 tests and must be replaced.", report)
    assert step.verdict == SOFTENED and set(step.lost) == lost


def test_good_news_is_not_a_warning():
    assert warnings_in("No failures were found. The release is ready. We hired two people.") == []


def test_same_subject_is_not_the_same_warning(alike):
    assert compare("If the only person who knows the mainframe leaves, billing stops.", "Billing revenue rose 3%.",
                   alike=alike).verdict == SILENT


def test_unrelated_problems_do_not_hide_a_missing_warning(alike):
    for cases in (DEV, HELD):
        _, _, found, lost, false_alarm, base, _ = score(busy(cases), alike)
        assert found == lost and false_alarm == 0 and base == 0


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


def test_describing_a_failure_is_not_an_instruction():
    step = compare("The secondary seal cannot respond and will fail.", "The secondary seal is slow and will fail.")
    assert "what to do about it" not in step.lost
