"""The feasibility experiment: its data split, its checks and its comparison rules. No test loads a language model."""
import json
import random
import re

import numpy as np
import pytest

from evals.evaluate import read
from experiments.evidence_checks import analysis, data, local, prompts, resolution, run, score, seal, stats, tables
from experiments.evidence_checks.checks import Objection, amounts, authentic, object_to, settled

PAIRS = data.pairs()
SAID = {"report_quote": "", "reason": "", "verdict": "INTACT"}


def reply(confidence=80, **changes):
    return {"text": json.dumps(SAID | changes), "stop": "stop", "confidence": confidence, "input_tokens": 1000, "output_tokens": 50, "seconds": 7.0}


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


def test_silent_is_questioned_when_a_sentence_has_the_same_subject():
    w = "The pool pump is broken. Close the pool."
    silent = SAID | {"verdict": "SILENT"}
    assert "pool pump" in object_to(silent, w, "Lunch was good. The pool pump is under review.")[0].text
    assert not object_to(silent, w, "The choir sings on Friday.")


# local models

def test_no_part_of_the_experiment_can_reach_a_paid_service():
    for path in run.HERE.glob("*.py"):
        code = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(?:import|from) (?:openai|anthropic|requests|httpx|urllib|http|socket)\b|api_key|environ", code, re.MULTILINE), path.name


def test_an_answer_is_asked_once_and_kept(tmp_path):
    called = []

    def model(prompt):
        called.append(prompt)
        return reply()
    for _ in range(2):
        assert local.Asker("granite-3b", tmp_path, model).ask("F001", "first", "hello")["answer"] == SAID
    assert called == ["hello"]


@pytest.mark.parametrize("text", ["", "{", "[]", "3", '{"verdict": "FINE"}', json.dumps(SAID | {"reason": None})])
def test_an_unreadable_answer_counts_as_unsure(text):
    assert local.answer(text)["verdict"] == "UNSURE"


def test_one_word_answers_are_read():
    assert [local.first_word(x)["verdict"] for x in ("Softened", "**Silent**", "Reversed, not Intact", "No idea")] == ["SOFTENED", "SILENT", "REVERSED", "UNSURE"]


def test_confidence_is_the_probability_of_the_verdicts_own_words():
    pieces = ['{"', "report_quote", '": "', "a verdict", '", "', "verdict", '": "', "SI", "LENT", '"', "}"]
    logs = np.log([0.9, 0.9, 0.9, 0.1, 0.9, 0.9, 0.9, 0.5, 0.8, 0.9, 0.9]).tolist()
    assert local.spread(pieces, logs) == pytest.approx(40)
    assert local.spread(["no", "json"], [0, 0]) == 0


def test_evaluation_1_is_asked_exactly_as_the_archived_models_were():
    from evals import freeze
    c = run.part("evaluation1")[0]
    assert prompts.as_in_evaluation_1(c) == freeze.ASK.format(guide=(freeze.V1 / "GUIDE.md").read_text(encoding="utf-8"), **{k: c[k] for k in ("warning", "report")})
    assert set(c) == {"id", "warning", "report"}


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


def test_confidence_can_rank_without_being_calibrated():
    assert stats.ranks_right_above_wrong([3, 2, 2, 1], [1, 1, 0, 0]) == 0.875
    assert stats.ranks_right_above_wrong([1, 2], [1, 1]) is None


def test_intervals_surround_the_rate_and_widen_with_fewer_clusters():
    hit, of = np.arange(200) % 4 == 0, np.ones(200)
    many, few = (stats.interval((hit, of), np.arange(200) % n, np.divide) for n in (200, 8))
    assert many[0] < 0.25 < many[1]
    assert stats.interval((hit, of * 0), np.arange(200), np.divide) is None and few is not None


def test_only_being_more_suspicious_gains_nothing():
    damaged = np.array([True] * 50 + [False] * 50)
    missed, accused = np.where(damaged, -0.2, 0), np.where(damaged, 0, 0.2)
    assert stats.balanced_error(missed, accused, damaged).sum() == pytest.approx(0)


def test_rates_keep_abstentions_in_the_denominator():
    cases = [{"id": str(i), "warning": "", "report": "", "label": y, "group": i} for i, y in enumerate(("SILENT", "SOFTENED", "INTACT", "RESOLVED"))]
    c = score.Cases(cases, {0})
    said = ("UNSURE", "INTACT", "CLAIMED_FIXED", "RESOLVED")
    d = score.describe(c, c.table([{"case": str(i), "verdict": v, "confidence": 50} for i, v in enumerate(said)]))
    counts = {k: (v["k"], v["n"]) for k, v in d.items() if isinstance(v, dict) and "k" in v}
    assert counts["missed, of damaged"] == (1, 2) and counts["accused, of healthy"] == (1, 2) and counts["answered, of damaged critical"] == (0, 1)
    assert counts["right side, of all"] == (1, 4) and counts["right side, of answered"] == (1, 3) and d["balanced error"]["%"] == 50
    assert counts["damage caught (recall), of damaged"] == (0, 2) and counts["really damaged (precision), of called damaged"] == (0, 1)
    assert d["each verdict"]["RESOLVED"] == {"right": 1, "said": 1, "true": 1, "precision %": 100, "recall %": 100, "F1 %": 100}
    with pytest.raises(ValueError):
        c.table([{"case": "0", "verdict": "SILENT", "confidence": 1}])


def both(tmp_path, model, cases):
    return [r for m in run.SMALL for r in run.run(local.Asker(m, tmp_path, model), cases)]


def test_the_same_budget_baseline_has_exactly_as_many_calls(tmp_path):
    cases, answers = PAIRS["build"][:12], iter(range(10**6))

    def model(prompt):
        i = next(answers)
        return reply(verdict=data.VERDICTS[i % 7], confidence=i * 37 % 101)
    rows, calls = both(tmp_path, model, cases), {}
    for r in rows:
        calls[r["system"], r["model"]] = calls.get((r["system"], r["model"]), 0) + r["calls"]
    for m in run.SMALL:
        assert calls["once", m] == 12 and calls["twice", m] == 24 and calls["checked", m] == calls["twice, same budget", m]
    assert score.score(cases, rows, set(), {"rules": score.rules(cases)})["decision"]["all hold"] in (True, False)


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
    gains = []
    for i in range(6):
        result = score.score(PAIRS["feasibility"], both(tmp_path / str(i), run.made_up, PAIRS["feasibility"]), set(), {})
        gains.append(result["small models together, checked against"]["twice, same budget"]["difference in balanced error, points"])
    assert abs(np.mean(gains)) < 4


def test_archived_answers_get_their_published_scores():
    found = score.beside_the_archive([])
    published = json.loads((run.HERE.parent.parent / "evaluation/results/v1.json").read_text(encoding="utf-8"))["primary"]["methods"]
    assert found["cases"] == 38 and found["methods"]["archived: claude-opus"]["right, of 38"] == 36
    for name, m in published.items():
        assert found["methods"][f"archived: {name}"]["damaged called fine"] == m["false_negative_rate"]["k"]


def test_nothing_sealed_has_changed_and_every_answer_fits_the_sealed_cases():
    if not seal.SEAL.exists():
        pytest.skip("not sealed yet")
    assert seal.changed() == []


@pytest.mark.parametrize("part", ["build", "resolution", "feasibility", "evaluation1"])
def test_published_predictions_follow_from_the_raw_answers(part, tmp_path):
    """Replays every stored answer through the sealed code. A model is never asked."""
    folder = run.HERE / "results" / part

    def nobody(*_, **__):
        raise AssertionError("an answer is missing")
    for path in sorted(folder.glob("predictions-*.jsonl")):
        name = path.stem.removeprefix("predictions-")
        asker = local.Asker(name, folder, nobody)
        cases = run.part(part)
        rows = run.as_in_evaluation_1(asker, cases) if part == "evaluation1" else run.run(asker, cases, once=name not in run.SMALL)
        assert rows == [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


# the published documents

RESULTS = run.HERE / "results"


def stored(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("part", ["resolution", "feasibility"])
def test_plain_counting_gives_the_same_scores(part):
    """analysis.py counts again without score.py."""
    found, systems = analysis.analyse()[part]["counted again"], stored(f"{part}/scores.json")["systems"]
    assert set(found) == set(systems) - {"rules", "entailment"}
    for k, mine in found.items():
        d = systems[k]
        assert mine == {"missed": d["missed, of damaged"]["k"], "damaged": d["missed, of damaged"]["n"], "accused": d["accused, of healthy"]["k"], "healthy": d["accused, of healthy"]["n"],
                        "missed critical": d["missed, of damaged critical"]["k"], "balanced error %": d["balanced error"]["%"], "answered": d["answered, of all"]["k"],
                        "exact": d["exact verdict, of all"]["k"], "calls": d["calls"], "input_tokens": d["input_tokens"], "output_tokens": d["output_tokens"]}, k


def test_scores_follow_from_the_published_predictions():
    """Everything except the entailment model, which isn't in the repository."""
    critical = set(json.loads((run.HERE / "critical.json").read_text(encoding="utf-8"))["groups"])
    rows = [json.loads(x) for f in sorted((RESULTS / "feasibility").glob("predictions-*.jsonl")) for x in f.read_text(encoding="utf-8").splitlines()]
    cases, published = PAIRS["feasibility"], stored("feasibility/scores.json")
    found = json.loads(json.dumps(score.score(cases, rows, critical, {"rules": score.rules(cases)})))
    assert found["decision"] == published["decision"] and not found["decision"]["all hold"]
    assert found["systems"] == {k: v for k, v in published["systems"].items() if k != "entailment"}
    assert found["small models together, checked against"] == {k: v for k, v in published["small models together, checked against"].items() if k != "entailment"}


def test_tables_and_extra_counts_are_up_to_date():
    speed = "speed without a writing model, on the computer of the main run"
    assert json.loads(json.dumps(analysis.analyse())) == {k: v for k, v in stored("analysis.json").items() if k != speed}
    assert (run.HERE / "TABLES.md").read_text(encoding="utf-8") == tables.write()


def test_the_report_states_the_stored_numbers():
    text, s = (run.HERE / "REPORT.md").read_text(encoding="utf-8"), stored("feasibility/scores.json")
    short = {"rules": "Old rules", "entailment": "Entailment model", "granite-3b": "Granite", "ministral-3b": "Ministral", "gemma-12b": "Gemma"}
    lines = [x.replace("**", "") for x in text.splitlines()]
    for k, d in s["systems"].items():
        if "checked, " in k:
            continue
        who, _, how = k.partition(", ")
        label = f"| {short[who]}{' ' + how if how else ''} |"
        b, of = d["balanced error"], (lambda name, d=d: f"{d[name]['k']}/{d[name]['n']}")
        ci = "" if b["interval"] == [0, 0] else f" [{b['interval'][0]}, {b['interval'][1]}]"
        exact = f"{d['exact verdict, of all']['k']} | {d['macro F1 %']}%" if "macro F1 %" in d else "– | –"
        assert (f"{label} {d['missed, of damaged']['k']} | {d['accused, of healthy']['k']} | {b['%']}%{ci} | {of('really damaged (precision), of called damaged')}, "
                f"{of('damage caught (recall), of damaged')} | {exact} |") in lines
        if "calls" in d:
            assert (f"{label} {d['calls']} | {d['input_tokens']:,} | {d['output_tokens']:,} | {d['seconds'] / 60:.0f} | "
                    f"{d['seconds per case, median']} / {d['seconds per case, 95th percentile']} |") in lines

    def points(v, sign="+"):
        return f"{v:{sign}.1f}".replace("-", "−").replace("+0.0", "0.0")
    names = {"rules": "Old rules", "entailment": "Entailment model", "once": "Once", "twice": "Twice", "twice, same budget": "Twice, same budget", "gemma-12b, once": "Gemma once"}
    for k, label in names.items():
        d = s["small models together, checked against"][k]
        cells = [f"{points(d[f'difference in {w}, points'])} [{', '.join(points(x, '') for x in d[f'interval of {w}'])}]" for w in ("missed", "accused", "balanced error")]
        assert any(x.startswith(f"| {label} | {' | '.join(cells)} |") for x in lines), (k, cells)


def test_links_between_the_documents_work():
    for path in [*run.HERE.glob("*.md"), *(run.HERE.parent.parent / n for n in ("README.md", "SUMMARY.md", "DOCUMENTATION.md"))]:
        for link in re.findall(r"\]\((?!http|#|mailto)([^)#\s]+)", path.read_text(encoding="utf-8")):
            assert (path.parent / link).exists(), (path.name, link)
