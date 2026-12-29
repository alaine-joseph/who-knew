import json

import pytest

from evals import chains, unseen
from evals.agreement import alpha
from whoknew import meaning


def test_alpha_matches_krippendorffs_published_example():
    people = ["1 2 3 3 2 1 4 1 2 . . .", "1 2 3 3 2 2 4 1 2 5 . 3", ". 3 3 3 2 3 4 2 2 5 1 .", "1 2 3 3 2 4 4 1 2 5 1 ."]
    items = [[x for x in item if x != "."] for item in zip(*(p.split() for p in people))]
    assert alpha(items) == pytest.approx(0.743, abs=0.001)


def test_alpha_ends():
    assert alpha([["a", "a", "a"], ["b", "b"]]) == 1
    assert alpha([["a", "b"], ["b", "a"]]) < 0


@pytest.mark.parametrize("i", range(len(chains.REPORTS)))
def test_every_first_report_is_whole_and_loses_its_parts(i):
    serious, everyday, rest = chains.REPORTS[i]
    assert chains.whole(chains.first(i), serious) and chains.whole(chains.first(i), everyday)
    assert not chains.parts(rest + " " + everyday[0], serious)[0]
    assert not chains.whole(" ".join(chains.OTHERS), serious)


def test_only_the_checked_way_sends_a_draft_back():
    seen = []

    def ask(prompt):
        seen.append(prompt)
        return chains.REPORTS[3][0][0] if "YOUR DRAFT" in prompt else "All is well."

    alike = meaning.load()
    assert len(chains.chain(ask, 3, "plain", alike)) == len(seen) == chains.LEVELS
    seen.clear()
    steps = chains.chain(ask, 3, "checked", alike)
    assert len(seen) == 2 * chains.LEVELS and steps[-1]["draft"] == "All is well."
    assert chains.whole(steps[-1]["text"], chains.REPORTS[3][0])


def test_told_says_what_to_keep():
    seen = []
    chains.chain(lambda p: seen.append(p) or "ok", 0, "told", None)
    assert all(chains.TOLD in p for p in seen)


def test_unseen_reads_the_data_as_published(tmp_path):
    (tmp_path / "data").mkdir()
    row = {"doc_id": "d", "domain": "news", "model": "m", "keyfact": "['The dam cracked.', 'It rained.']", "keyfact_label": "[1, 0]",
           "sentences": "['The dam cracked.']"}
    (tmp_path / "data/unisumeval_keyfact.jsonl").write_text(json.dumps(row) + "\n" + json.dumps({**row, "keyfact_label": None}), encoding="utf-8")
    rows = list(unseen.load(tmp_path))
    assert [r[-1] for r in rows] == [True, False]
    assert unseen.by_words(rows[0][3], rows[0][4]) and not unseen.by_words(rows[1][3], rows[1][4])
