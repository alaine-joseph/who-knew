"""The published results, recalculated from the published number of votes, and the draw."""
import json
import re
from pathlib import Path

import pytest

from evals import evaluate as ev
from evals.study import draw

ROOT = Path(__file__).parent.parent
SAVED = (ROOT / "evaluation/results/v1.json").read_text(encoding="utf-8")
RESULTS, KEY, METHODS = json.loads(SAVED), ev.read("key.json")["cases"], ev.read("predictions.json")


def consensus(part):
    votes = RESULTS[part]["consensus"]["votes"]
    found = {i: ev.consensus([a for a, n in v.items() for _ in range(n)]) for i, v in votes.items()}
    return {i: y for i, y in found.items() if y in ev.CLASSES}


@pytest.mark.parametrize("part,people", [("primary", 5), ("exploratory", 10)])
def test_published_scores_follow_from_the_published_votes(part, people):
    r, truth = RESULTS[part], consensus(part)
    assert all(sum(v.values()) == people for v in r["consensus"]["votes"].values())
    groups = {n: [i for i in truth if KEY[i]["warning_group"] == n] for n in {KEY[i]["warning_group"] for i in truth}}
    for name, m in METHODS.items():
        assert json.loads(json.dumps(ev.score(m["answers"], truth, groups))) == r["methods"][name], name
    new, old = (METHODS[m]["answers"] for m in (ev.MAIN, ev.BEFORE))
    better, worse = (sum(a[i] == y != b[i] for i, y in truth.items()) for a, b in ((new, old), (old, new)))
    assert (better, worse, ev.mcnemar(better, worse)) == tuple(r["before_and_after"][k] for k in ("only_new_right", "only_old_right", "p"))


@pytest.mark.parametrize("part", ["primary", "exploratory"])
def test_the_two_groups_of_cases_add_up(part):
    unseen, used = RESULTS[part]["parts"].values()
    assert (unseen["cases"], used["cases"]) == (14, 26)
    for name, m in RESULTS[part]["methods"].items():
        for k in ("false_positive_rate", "false_negative_rate", "abstention"):
            assert unseen["methods"][name][k]["k"] + used["methods"][name][k]["k"] == m[k]["k"]


def test_the_draw_ignores_answers_and_order():
    everyone = [{"id": f"test-{i}", "answers": {"C01": "INTACT"}} for i in range(10)]
    other = [{"id": p["id"], "answers": {"C01": "SILENT"}} for p in reversed(everyone)]
    assert [p["id"] for p in draw(everyone)] == [p["id"] for p in draw(other)] and len(draw(everyone)) == 5


def test_no_person_can_be_picked_out():
    assert "votes" not in RESULTS["each_person"]["report_without_the_farthest"]["consensus"]
    for name in ("REPORT.md", "SUMMARY.md", "README.md", "METHODOLOGY.md", "evaluation/results/v1.json"):
        assert not re.search(r"\bP-[0-9A-Z]{6}\b", (ROOT / name).read_text(encoding="utf-8")), name
