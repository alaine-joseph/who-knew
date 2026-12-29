"""The answers in this file are made up to test the arithmetic. They are not responses from people, and none are stored in the repository."""
import copy
import json
import re
from pathlib import Path

import pytest

from evals import evaluate as ev
from evals import freeze
from evals.agreement import alpha, fleiss, kappa
from evals.run import SETS

ROOT = Path(__file__).parent.parent
CASES, KEY, METHODS = (freeze.read(f"{n}.json") for n in ("cases", "key", "predictions"))
IDS = [c["id"] for c in CASES["cases"]]
PAGE = (ROOT / "docs/label.html").read_text(encoding="utf-8")
GUIDE = (freeze.V1 / "GUIDE.md").read_text(encoding="utf-8")


def someone(name, answers, seen=False):
    return {"id": name, "seen": seen, "answers": answers}


def three(answers):
    return [someone(f"test-{i}", dict(answers)) for i in range(3)]


# ---------- frozen ----------

def test_nothing_changed_after_sealing():
    """If this fails, don't edit SEAL.json. Put the change into evaluation/v2 and give the engine a new version."""
    seal, now = freeze.read("SEAL.json"), freeze.checksums()
    assert now["frozen"] == seal["frozen"]
    assert now["scoring"] == seal["scoring"]
    version = re.search(r'version = "(.+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))[1]
    if version == seal["engine_version"]:
        assert now["engine"] == seal["engine"], "the rules changed without a new version number"


def test_the_stored_answers_are_what_the_frozen_engine_says():
    from whoknew import compare, meaning
    alike = meaning.load()
    if freeze.checksums()["engine"] == freeze.read("SEAL.json")["engine"]:
        assert METHODS[ev.MAIN]["answers"] == {c["id"]: compare(c["warning"], c["report"], alike=alike).verdict for c in CASES["cases"]}


def test_every_method_answered_every_case():
    assert len(IDS) == len(set(IDS)) == 40
    for name, m in METHODS.items():
        assert list(m["answers"]) == IDS, name
        assert set(m["answers"].values()) <= {*freeze.VERDICTS, "NOT INTACT"}, name


def test_the_cases_are_still_my_labelled_pairs():
    known = {(w, r): y for s in SETS.values() for w, r, y in s}
    assert all(known[c["warning"], c["report"]] == KEY["cases"][c["id"]]["author"] for c in CASES["cases"])
    assert sum(not k["used_in_development"] for k in KEY["cases"].values()) == 14


def test_thresholds_come_from_other_warnings():
    used = {c["warning"] for c in CASES["cases"]}
    assert len(freeze.development()) == 147 and not used & {w for w, *_ in freeze.development()}


# ---------- the page ----------

def test_the_page_gives_nothing_away():
    data = (ROOT / "docs/cases.js").read_text(encoding="utf-8")
    shown = json.loads(data.removeprefix("window.EVALUATION = ").rstrip(";\n"))
    assert shown == CASES and all(set(c) == {"id", "warning", "report"} for c in shown["cases"])
    assert re.findall(r'<script src="([^"]+)"', PAGE) == ["cases.js"]
    assert not re.search(r"fetch\(|XMLHttpRequest|sendBeacon|https?://|key\.json|predictions", PAGE)


def test_page_and_guide_have_the_same_examples_and_none_is_a_case():
    rows = [r.strip("| ").split(" | ") for r in GUIDE.split("## Examples")[1].splitlines() if r.startswith("| ")][1:]
    assert len(rows) == 9 and {r[2] for r in rows} == {"Intact", "Softened", "Reversed", "Silent", "Unsure"}
    everything = {t for s in SETS.values() for w, r, _ in s for t in (w, r)}
    for warning, report, _, why in rows:
        assert all(t in PAGE for t in (warning, report, why))
        assert not {warning, report} & everything
    for rule in re.findall(r"^\d\. (.+)$", GUIDE, re.MULTILINE):
        assert rule.replace("'", "’") in PAGE


# ---------- the arithmetic ----------

def test_agreement_measures_match_published_examples():
    people = ["1 2 3 3 2 1 4 1 2 . . .", "1 2 3 3 2 2 4 1 2 5 . 3", ". 3 3 3 2 3 4 2 2 5 1 .", "1 2 3 3 2 4 4 1 2 5 1 ."]
    assert alpha([[x for x in item if x != "."] for item in zip(*(p.split() for p in people))]) == pytest.approx(0.743, abs=0.001)
    table = ["0 0 0 0 14", "0 2 6 4 2", "0 0 3 5 6", "0 3 9 2 0", "2 2 8 1 1", "7 7 0 0 0", "3 2 6 3 0", "2 5 3 2 2", "6 5 2 1 0", "0 2 2 3 7"]
    assert fleiss([[str(i) for i, n in enumerate(map(int, r.split())) for _ in range(n)] for r in table]) == pytest.approx(0.210, abs=0.001)
    assert kappa(list("aabb"), list("abbb")) == pytest.approx(0.5)


def test_agreement_without_enough_data():
    assert alpha([["a"], []]) is None and fleiss([]) is None and fleiss([["a", "b"], ["a"]]) is None


@pytest.mark.parametrize("votes,want", [
    (["INTACT", "INTACT", "SILENT"], "INTACT"), (["INTACT", "SOFTENED", "SILENT"], None), (["INTACT", "INTACT", "SILENT", "SILENT"], None),
    (["UNSURE", "UNSURE", "INTACT"], "UNSURE"), (["INTACT"], None), ([], None), (["INTACT", "INTACT", "SILENT", "SOFTENED"], None)])
def test_consensus_follows_the_plan(votes, want):
    assert ev.consensus(votes) == want


def test_wilson_and_mcnemar_match_known_values():
    assert ev.wilson(0, 10) == pytest.approx((0, 0.2775), abs=0.001) and ev.wilson(8, 10) == pytest.approx((0.4902, 0.9433), abs=0.001)
    assert ev.mcnemar(10, 2) == pytest.approx(0.0386, abs=0.0001) and ev.mcnemar(9, 3) > 0.05 and ev.mcnemar(0, 0) == 1


def test_a_method_scored_against_itself_is_perfect():
    truth = {i: k["author"] for i, k in KEY["cases"].items()}
    s = ev.score(truth, truth, {n: [i] for n, i in enumerate(IDS)})
    assert s["accuracy"]["value"] == s["macro_f1"]["value"] == s["balanced_accuracy"]["value"] == s["coverage"]["value"] == 1
    assert s["false_positive_rate"]["k"] == s["false_negative_rate"]["k"] == s["abstention"]["k"] == 0


def test_unsure_counts_as_wrong_but_not_as_an_accusation():
    truth = {"a": "INTACT", "b": "INTACT", "c": "SOFTENED", "d": "SILENT"}
    s = ev.score({"a": "UNSURE", "b": "SILENT", "c": "INTACT", "d": "SILENT"}, truth, {1: ["a", "b"], 2: ["c"], 3: ["d"]})
    assert (s["false_positive_rate"]["k"], s["false_positive_rate"]["n"]) == (1, 2)
    assert (s["false_negative_rate"]["k"], s["false_negative_rate"]["n"]) == (1, 2)
    assert (s["accuracy"]["k"], s["accuracy"]["n"], s["selective_accuracy"]["n"]) == (1, 4, 3)
    assert s["balanced_accuracy"]["value"] == pytest.approx(0.25)
    assert s["classes"]["REVERSED"]["f1"] is None and s["classes"]["SILENT"]["precision"] == 0.5
    assert s["confusion"]["INTACT"] == {"UNSURE": 1, "SILENT": 1}


# ---------- the whole script ----------

def test_the_whole_report_when_everybody_agrees_with_one_method(capsys):
    r = ev.evaluate(three(METHODS["claude-opus"]["answers"]))
    assert r["agreement"]["krippendorff_alpha"]["value"] == r["agreement"]["fleiss_kappa"]["value"] == 1
    assert r["methods"]["claude-opus"]["accuracy"]["value"] == 1 and not r["adds_value"]
    b = r["before_and_after"]
    new, old = (r["methods"][m]["accuracy"]["k"] for m in (ev.MAIN, ev.BEFORE))
    assert b["only_new_right"] - b["only_old_right"] == new - old
    ev.show(r)
    assert "NOT MET" in capsys.readouterr().out
    json.dumps(r)


def test_ties_and_ambiguous_cases_are_listed_and_left_out(capsys):
    people = three({i: "INTACT" for i in IDS})
    for p, a in zip(people, ("INTACT", "SOFTENED", "SILENT")):
        p["answers"]["C01"] = a
    people[0]["answers"]["C02"] = people[1]["answers"]["C02"] = "UNSURE"
    del people[0]["answers"]["C03"], people[1]["answers"]["C03"]
    r = ev.evaluate(people)
    assert r["consensus"]["no_majority"] == ["C01", "C03"] and r["consensus"]["ambiguous"] == ["C02"]
    assert r["methods"][ev.MAIN]["accuracy"]["n"] == 37 and r["agreement"]["fleiss_kappa"]["cases"] == 39
    assert r["methods"][ev.MAIN]["false_negative_rate"]["value"] is None
    ev.show(r)


def test_who_is_left_out():
    people = three({i: "SILENT" for i in IDS})
    late = [someone("few", {i: "INTACT" for i in IDS[:29]}), someone("knew-it", {i: "INTACT" for i in IDS}, seen=True)]
    r = ev.evaluate(people + late)
    assert r["people"] == {"files": 5, "too_few_answers": 1, "had_seen_project": 1, "used": 3}
    assert "stopped" in ev.evaluate(people[:2] + late)


def test_the_result_does_not_depend_on_the_order_of_files():
    people = three(METHODS["claude-haiku"]["answers"])
    people[1]["answers"]["C05"] = "UNSURE"
    a, b = ev.evaluate(people), ev.evaluate(copy.deepcopy(people[::-1]))
    assert a["methods"] == b["methods"] and a["agreement"] == b["agreement"]


def file(tmp_path, name="a.json", **change):
    data = {"evaluation_version": 1, "participant_id": "test-1", "seen_project_before": "no",
            "responses": [{"case_id": i, "position": n + 1, "answer": "INTACT"} for n, i in enumerate(IDS)]} | change
    path = tmp_path / name
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.mark.parametrize("change", [
    {"evaluation_version": 2}, {"participant_id": ""}, {"seen_project_before": None}, {"responses": [{"case_id": "C99", "answer": "INTACT"}]},
    {"responses": [{"case_id": "C01", "answer": "FINE"}]}, {"responses": [{"case_id": "C01", "answer": "INTACT"}] * 2}])
def test_a_damaged_file_is_refused(tmp_path, change):
    with pytest.raises(ev.Bad):
        ev.people([file(tmp_path, **change)], set(IDS))


def test_missing_and_broken_files_get_a_message(tmp_path, monkeypatch):
    broken = tmp_path / "broken.json"
    broken.write_text("{", encoding="utf-8")
    for path in (tmp_path / "none.json", broken):
        monkeypatch.setattr("sys.argv", ["evaluate", str(path)])
        with pytest.raises(SystemExit, match="Not scored"):
            ev.main()


def test_the_same_person_twice_is_refused(tmp_path):
    with pytest.raises(ev.Bad, match="participant id"):
        ev.people([file(tmp_path), file(tmp_path, "b.json")], set(IDS))


def test_csv_and_json_say_the_same(tmp_path):
    csv = tmp_path / "a.csv"
    csv.write_text("evaluation_version,participant_id,seen_project_before,case_id,position,answer\n"
                   + "".join(f"1,test-1,no,{i},{n + 1},INTACT\n" for n, i in enumerate(IDS)), encoding="utf-8")
    assert ev.people([csv], set(IDS)) == ev.people([file(tmp_path)], set(IDS))


def test_no_responses_are_stored_in_the_repository():
    import subprocess
    tracked = subprocess.run(["git", "ls-files", "evaluation/responses"], cwd=ROOT, capture_output=True, text=True, check=False).stdout.split()
    assert tracked in ([], ["evaluation/responses/README.md"])
