"""Read what an organisation actually has: a Slack export, Jira issues, emails and reports, as dated messages from people."""
import csv
import email
import email.policy
import html
import json
import mailbox
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import getaddresses, parsedate_to_datetime
from pathlib import Path

DONE = {"done", "fixed", "resolved", "complete", "completed"}


@dataclass
class Message:
    who: str
    text: str
    when: datetime
    source: str  # "Slack #billing", "Jira BILL-212", "Email: Friday plan", "Report: board.md"
    thread: str = ""  # messages in one Slack thread or on one Jira issue are about the same thing
    level: int = -1
    fix: str = ""  # Jira only: "fixed" when the issue was closed as done, "closed" when it was closed without a fix


def when(value: str) -> datetime:
    value = re.sub(r"([+-]\d\d)(\d\d)$", r"\1:\2", value.strip().replace("Z", "+00:00"))
    found = datetime.fromisoformat(value)
    return found if found.tzinfo else found.replace(tzinfo=timezone.utc)


def slack(folder: Path) -> list[Message]:
    """An unzipped workspace export: users.json, and one folder per channel with one file per day."""
    users = {u["id"]: u.get("real_name") or u.get("profile", {}).get("real_name") or u.get("name", u["id"])
             for u in json.loads((folder / "users.json").read_text(encoding="utf-8"))}
    out = []
    for day in sorted(folder.glob("*/*.json")):
        channel = day.parent.name
        for m in json.loads(day.read_text(encoding="utf-8")):
            if m.get("type") != "message" or m.get("subtype") or not m.get("text"):
                continue  # joins, topic changes and bots
            text = re.sub(r"<@(\w+)(?:\|[^>]*)?>", lambda x: users.get(x[1], x[1]), m["text"])
            text = html.unescape(re.sub(r"<(?:[^>|]+\|)?([^>]+)>", r"\1", text))
            out.append(Message(users.get(m.get("user"), "unknown"), text, datetime.fromtimestamp(float(m["ts"]), timezone.utc),
                               f"Slack #{channel}", f"slack:{channel}:{m.get('thread_ts', m['ts'])}"))
    return out


def _plain(body) -> str:
    """Jira Cloud returns rich text as a tree. Older versions return a string."""
    if isinstance(body, str):
        return body
    if not isinstance(body, dict):
        return ""
    inner = "".join(_plain(x) for x in body.get("content", []))
    return body.get("text", "") + inner + ("\n" if body.get("type") in ("paragraph", "heading", "listItem") else "")


def jira(file: Path) -> list[Message]:
    """The JSON that Jira's search API returns, or the CSV from "Export issues"."""
    if file.suffix == ".csv":
        return _jira_csv(file)
    out = []
    for issue in json.loads(file.read_text(encoding="utf-8"))["issues"]:
        key, f = issue["key"], issue["fields"]
        source, thread = f"Jira {key}", f"jira:{key}"

        def name(field, f=f):
            return (f.get(field) or {}).get("displayName", "unknown")

        out.append(Message(name("reporter"), f"{f['summary'].rstrip('.')}. {_plain(f.get('description')).strip()}", when(f["created"]), source, thread))
        for c in (f.get("comment") or {}).get("comments", []):
            out.append(Message(c["author"]["displayName"], _plain(c["body"]).strip(), when(c["created"]), source, thread))
        if f.get("resolutiondate"):
            how = (f.get("resolution") or {}).get("name", "Done")
            closer = _closer(issue) or name("assignee")
            out.append(_closed(closer, f["summary"], how, when(f["resolutiondate"]), source, thread))
    return out


def _closer(issue: dict) -> str | None:
    """Who really closed it, if the export includes the issue's history."""
    who = None
    for h in (issue.get("changelog") or {}).get("histories", []):
        if any(i.get("field") == "resolution" and i.get("toString") for i in h.get("items", [])):
            who = h["author"]["displayName"]
    return who


def _closed(who: str, summary: str, how: str, at: datetime, source: str, thread: str) -> Message:
    return Message(who, f'Closed as "{how}": {summary}', at, source, thread, fix="fixed" if how.lower() in DONE else "closed")


def _jira_csv(file: Path) -> list[Message]:
    out = []
    with file.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            source, thread = f"Jira {row['Issue key']}", f"jira:{row['Issue key']}"
            out.append(Message(row["Reporter"], f"{row['Summary'].rstrip('.')}. {row.get('Description') or ''}".strip(), when(row["Created"]), source, thread))
            if row.get("Resolved"):
                out.append(_closed(row.get("Assignee") or "unknown", row["Summary"], row.get("Resolution") or "Done", when(row["Resolved"]), source, thread))
    return out


def _mail(m, name: str) -> Message:
    who, address = getaddresses([str(m["from"])])[0]
    part = m.get_body(preferencelist=("plain", "html"))
    text = part.get_content() if part else ""
    if part and part.get_content_type() == "text/html":
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    # The quoted message below a reply is somebody else's text: reading it would credit this sender with the warning.
    text = re.split(r"(?m)^(?:On .{5,200}wrote:|-{2,} ?Original Message ?-{2,}|From: .+)\s*$", text)[0]
    text = "\n".join(line for line in text.splitlines() if not line.startswith(">")).split("\n-- \n")[0]
    return Message(who or address, text.strip(), parsedate_to_datetime(str(m["date"])).astimezone(timezone.utc),
                   f"Email: {m['subject'] or name}", f"mail:{name}")


def mail(file: Path) -> list[Message]:
    parse = email.message_from_bytes
    if file.suffix == ".eml":
        return [_mail(parse(file.read_bytes(), policy=email.policy.default), file.name)]
    return [_mail(parse(m.as_bytes(), policy=email.policy.default), f"{file.name}:{i}") for i, m in enumerate(mailbox.mbox(file))]


def report(file: Path) -> Message:
    """A text or markdown file that starts with `From: name` and `Date: 2026-05-08`."""
    head, _, body = file.read_text(encoding="utf-8").partition("\n\n")
    meta = {k.strip().lower(): v.strip() for k, _, v in (line.partition(":") for line in head.splitlines())}
    if not {"from", "date"} <= meta.keys():
        raise ValueError(f"{file.name} must start with 'From: name' and 'Date: YYYY-MM-DD', then an empty line")
    return Message(meta["from"], body.strip(), when(meta["date"]), f"Report: {file.name}", f"report:{file.name}")


def levels(file: Path) -> tuple[list[str], dict[str, int]]:
    """`Engineers: Priya Rao, Sam Lee`, one line per level, closest to the work first."""
    names, people = [], {}
    for line in file.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            level, _, members = line.partition(":")
            for person in filter(None, map(str.strip, members.split(","))):
                people[person.lower()] = len(names)
            names.append(level.strip())
    return names, people


def load(folder: Path) -> tuple[list[str], list[Message], list[str]]:
    """Level names, every message in time order, and the people who are not in levels.txt."""
    names, people = levels(folder / "levels.txt")
    out: list[Message] = []
    for item in sorted(folder.iterdir()):
        if item.is_dir() and (item / "users.json").exists():
            out += slack(item)
        elif item.name.lower().startswith("jira") and item.suffix in (".json", ".csv"):
            out += jira(item)
        elif item.suffix in (".eml", ".mbox"):
            out += mail(item)
        elif item.suffix in (".md", ".txt") and item.name != "levels.txt":
            out.append(report(item))
    for m in out:
        m.level = people.get(m.who.lower(), -1)
    unknown = sorted({m.who for m in out if m.level < 0})
    return names, sorted((m for m in out if m.level >= 0), key=lambda m: m.when), unknown
