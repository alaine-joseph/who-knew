from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from whoknew import INTACT, NO_REPORT, RESOLVED, REVERSED, SAID_FIXED, SILENT, SOFTENED, meaning
from whoknew.lineage import follow
from whoknew.sources import Message, jira, load, mail, report, slack

NORTHWIND = Path(__file__).parent.parent / "examples/northwind"
NAMES = ["Engineers", "Manager", "CEO"]


@pytest.fixture(scope="module")
def alike():
    return meaning.load()


def say(day, level, text, source="Email: x", thread=None, fix=""):
    who = ["Ann", "Bob", "Cy"][level]
    return Message(who, text, datetime(2026, 5, 1, tzinfo=timezone.utc) + timedelta(days=day), source, thread or f"{source}{day}{level}", level, fix)


def test_the_three_fates_in_the_example(alike):
    names, messages, unknown = load(NORTHWIND)
    assert len(messages) == 12 and not unknown
    billing, api, login = follow(names, messages, alike)
    assert [s.verdict for s in billing.warning.steps] == [SOFTENED, REVERSED, SILENT]
    assert {s.source.split()[0] for s in billing.seen} == {"Slack", "Jira", "Email:"}
    assert api.outcome == "LOST" and api.warning.steps[0].verdict == SAID_FIXED
    assert "closed without a fix" in api.question and "A later report from Managers says it was fixed" in api.question
    assert login.outcome == "FIXED" and login.question is None and {s.verdict for s in login.warning.steps} == {RESOLVED}


LEAK = "The partner API leaks customer addresses."


def test_only_someone_close_to_the_work_can_record_a_fix(alike):
    (x,) = follow(NAMES, [say(0, 0, LEAK), say(1, 1, "The partner API leak was fixed."), say(2, 2, "Growth was 4%.")], alike)
    assert x.outcome == "LOST" and "Who checked?" in x.question
    (x,) = follow(NAMES, [say(0, 0, LEAK), say(1, 0, "The partner API leak was fixed."), say(2, 2, "Growth was 4%.")], alike)
    assert x.outcome == "FIXED"


def test_a_warning_raised_again_after_the_fix_is_open_again(alike):
    found = follow(NAMES, [say(0, 0, LEAK), say(1, 0, "The partner API leak was fixed."), say(2, 0, "The partner API leaks customer addresses again."),
                           say(3, 1, "Hiring is ahead of plan."), say(4, 2, "Growth was 4%.")], alike)
    assert len(found) == 1 and found[0].outcome == "LOST"


def test_a_report_written_before_the_warning_is_not_blamed(alike):
    (x,) = follow(NAMES, [say(0, 1, "All quiet this week."), say(1, 0, LEAK)], alike)
    assert x.outcome == "NOT REPORTED YET" and {s.verdict for s in x.warning.steps} == {NO_REPORT}


def test_fixing_something_else_in_the_thread_is_not_a_fix(alike):
    talk = {"source": "Slack #api", "thread": "slack:api:1"}
    (x,) = follow(NAMES, [say(0, 0, LEAK, **talk), say(1, 0, "I fixed the typo in the holiday calendar.", **talk), say(2, 1, "Hiring is on plan.")], alike)
    assert x.fixed is None
    (x,) = follow(NAMES, [say(0, 0, LEAK, **talk), say(1, 0, "Fixed.", **talk), say(2, 1, "Hiring is on plan.")], alike)
    assert x.outcome == "FIXED"


def test_a_ticket_closed_by_a_manager_is_a_question(alike):
    (x,) = follow(NAMES, [say(0, 0, LEAK, "Jira API-1", "jira:API-1"), say(1, 1, 'Closed as "Done": API leak', "Jira API-1", "jira:API-1", "fixed"),
                          say(2, 2, "Growth was 4%.")], alike)
    assert x.outcome == "LOST" and "Did Ann confirm it?" in x.question


def test_a_second_warning_is_never_hidden_behind_the_first(alike):
    found = follow(NAMES, [say(0, 0, LEAK), say(1, 0, "The payroll export will overcharge 312 employees."), say(2, 2, "Growth was 4%.")], alike)
    assert len(found) == 2


def test_it_can_reach_the_top(alike):
    (x,) = follow(NAMES, [say(0, 0, LEAK), say(1, 1, LEAK), say(2, 2, LEAK)], alike)
    assert x.outcome == "REACHED THE TOP" and x.warning.steps[-1].verdict == INTACT and x.question is None


def test_slack_names_links_and_noise():
    found = slack(NORTHWIND / "slack")
    assert any(m.text == "Thanks Priya Rao, I'll raise it." for m in found)
    assert {m.source for m in found} == {"Slack #billing", "Slack #platform"}


def test_jira_json_with_rich_text_and_csv(tmp_path):
    rich = {"type": "doc", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "It leaks."}]}]}
    f = tmp_path / "jira.json"
    f.write_text(__import__("json").dumps({"issues": [{"key": "A-1", "fields": {
        "summary": "Leak", "description": rich, "reporter": {"displayName": "Ann"}, "assignee": None, "created": "2026-05-01T10:00:00.000+0200"}}]}))
    assert jira(f)[0].text == "Leak. It leaks." and jira(f)[0].when.utcoffset() == timedelta(hours=2)
    f = tmp_path / "jira.csv"
    f.write_text("Issue key,Summary,Description,Reporter,Assignee,Created,Resolved,Resolution\n"
                 "A-1,Leak,It leaks.,Ann,Bob,2026-05-01 10:00,2026-05-02 10:00,Won't Fix\n")
    assert [m.fix for m in jira(f)] == ["", "closed"]


def test_a_quoted_email_is_not_the_senders_own_words(tmp_path):
    f = tmp_path / "a.eml"
    f.write_text("From: Bob <b@x.example>\nDate: Fri, 01 May 2026 10:00:00 +0000\nSubject: Re: leak\n\nLooks fine.\n\n"
                 "On Fri, 1 May 2026, Ann wrote:\n> The API leaks addresses.\n")
    assert mail(f)[0].text == "Looks fine."


def test_a_report_without_a_date_is_refused(tmp_path):
    f = tmp_path / "r.md"
    f.write_text("All good.")
    with pytest.raises(ValueError, match="must start with"):
        report(f)


def test_people_without_a_level_are_reported(tmp_path):
    (tmp_path / "levels.txt").write_text("Engineers: Ann\nCEO: Cy\n")
    (tmp_path / "r.md").write_text("From: Zoe\nDate: 2026-05-01\n\nIt failed.\n")
    assert load(tmp_path)[1:] == ([], ["Zoe"])
