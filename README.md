# Who Knew?

**Somebody usually knew. This finds the layer where the warning died.**

Give it what each level of an organisation wrote about the same work, or a folder with your Slack export, Jira issues, emails and reports. It follows every warning upward and says what each level did to it: passed it on, softened it, reversed it, or dropped it. It checks whether somebody close to the work really fixed the problem. Then it gives the person at the top one question to ask.

**[Take the top chair on the night before Challenger](https://alaine-joseph.github.io/who-knew/)**, using the documents in the official record. Then see [Columbia and the Boeing 737 MAX](CASE-STUDIES.md), and try it on your own reports. Nothing you paste leaves your browser.

```
"O-ring temp must be ≥ 53 °F at launch"
  Thiokol engineers' charts for NASA
  ✕ REVERSED  Thiokol management's fax to NASA  lost: the objection
  ○ SILENT    What NASA's program manager was told  lost: everything
  ASK: ... The next report up says go ahead. What changed, and does the person who raised it agree?
```

## Why this problem

People soften bad news for their boss. Do that four times and "this will fail" arrives as "on track". Status dashboards don't help, because the status is what got softened. The original sentence is usually still sitting in a document nobody at the top has read.

## Run it

```bash
git clone https://github.com/alaine-joseph/who-knew && cd who-knew
pip install -e ".[dev]"
python -m whoknew examples/challenger.md
python -m whoknew examples/northwind
```

The first example is one text file, bottom level first, with a `## Name` heading for each level. The second is a folder. The command exits with 1 if a warning was lost. The model is in the repository, so it runs offline.

## What it measures

Four things, each on its own, so "softened" always comes with a reason:

| | From | To |
|---|---|---|
| Severity | 0, nothing wrong | 3, lives or the company |
| Urgency | 0, no time given | 2, a deadline or now |
| Certainty | 0, not said | 2, stated as fact |
| Action | 0, none | 2, stop it or fix it |

| Verdict | Meaning |
|---|---|
| `INTACT` | Everything the warning had is still there |
| `SOFTENED` | Something is gone, **and** the report plays it down |
| `REVERSED` | The warning said stop, and this report says all is well |
| `SILENT` | Nothing here mentions it |
| `UNSURE` | It is said in other words, and the program can't tell whether anything was lost. Read both |
| `SAID FIXED` | This report says it was fixed, and nobody close to the work recorded that |
| `RESOLVED` | Somebody close to the work recorded the fix, so silence is fine |
| `NO REPORT` | This level has written nothing since the warning |

## Use your own Slack, Jira and email

Put these in one folder. Only `levels.txt` is required.

| What | How to get it |
|---|---|
| `levels.txt` | One line per level, closest to the work first: `Engineers: Priya Rao, Sam Lee`. Use the names people have in Slack, Jira and email |
| A folder with the Slack export | Unzip the export. It contains `users.json` and one folder per channel |
| `jira.json` or `jira.csv` | The answer of Jira's search API (add `expand=changelog` to see who closed an issue), or "Export issues" as CSV |
| `.eml` or `.mbox` files | Save them from your mail program |
| Reports as `.md` or `.txt` | Start each with `From: name` and `Date: 2026-05-07`, then an empty line |

```
LOST: "Partner API exposes customer addresses. We must close the endpoint."
  04 May 13:40  Engineers        Jira SEC-88                        raised: ...
  06 May 16:20  Managers         Jira SEC-88                        closed without a fix: Closed as "Won't Do"
  06 May 17:00  Managers         Email: Weekly engineering summary  said to be fixed: The partner API customer address issue has been resolved.
  ASK: The ticket was closed without a fix (Jira SEC-88, Tom Becker). A later report from Managers says it was fixed. Who accepted the risk?
```

A report is never blamed for a warning that came after it. A fix counts only if someone as close to the work as the person who raised it wrote it down. If the problem is raised again, it is open again. The readers were tested on small files that I made in these formats, not on a real company's data.

## Test an AI model

Reports are now often written by AI. This lets any model summarise a report three times in a row, like three managers would, and follows each warning:

```bash
python -m whoknew.relay examples/relay.txt --ai "your-ai-command" --levels 3
```

The command must read a prompt on standard input and print the answer. I tried something similar with three current Claude models and ten levels, on ten invented reports. They kept 27 to 30 of 30 serious problems, and only a few everyday ones. Sending drafts back when Who Knew? objected did **not** do better than one sentence in the prompt asking to keep serious warnings. [Details](METHODOLOGY.md#2-how-far-does-a-warning-get-when-ai-writes-every-report)

## Does it work?

**Not as well as a language model.** In January 2027 ten people labelled forty sealed cases. Five of them, drawn by a fixed rule, decide the main result. On the 38 cases where they had a majority:

| | Same verdict as people | On the 14 cases never used in development |
|---|---|---|
| This version | 20 of 38 (53%) | 9 |
| Version 0.1 | 20 of 38 (53%) | 8 |
| Claude Haiku, Sonnet, Opus with the same guide | 32, 36 and 36 of 38 (84%, 95%, 95%) | 12, 13, 13 |

- **My latest changes didn't help** (0 points, 95% interval −17 to +17, p = 1.00).
- **It doesn't add measurable value** by the rule I had set beforehand. An entailment model and a sentence-vector threshold also separated healthy from damaged warnings better.
- It called none of the 19 damaged warnings fine. But it recognised only 7 of the 19 healthy ones, accused 5 and was unsure about 7. Overall it was unsure on 9 of 38.
- People agreed only moderately (α 0.55), so none of this is firm. All ten people together give the same conclusions.

**[Read the report](REPORT.md)**, with every method, interval and limitation, or [the one-page summary](SUMMARY.md). If you need the best verdict on a single pair of texts today, ask a language model with [the guide](evaluation/v1/GUIDE.md).

### Would a language model with checks do better?

**Not in my final experiment.** Two small open models gave a verdict, and fixed checks made them look again where an amount, the danger or the deadline seemed lost. Everything ran on an ordinary processor, without paid services, and the plan was sealed first. On 147 old pairs with my own labels, so **not an independent test**:

| | Once | With checks | Same number of calls, no checks |
|---|---|---|---|
| Granite 3B, balanced error | 7.8% | 12.5% | 6.8% |
| Ministral 3B, balanced error | 5.6% | 14.0% | 4.1% |
| Gemma 12B, balanced error | **0.0%** | not tested | not tested |

The checks objected to harmless rewording, and the small models often gave in. So the extra architecture isn't justified by this evidence, and it isn't part of Who Knew? GPT and Claude were never tested with these checks. [One page](experiments/evidence_checks/SUMMARY.md) · [Report](experiments/evidence_checks/REPORT.md) · [Cases](experiments/evidence_checks/ERRORS.md)

### On labels that aren't mine

[FineSurE](https://github.com/DISL-Lab/FineSurE-ACL24) contains 2,500 summaries by 25 AI systems, and for each one, people marked which key facts it kept. I chose the rule on half of the articles. These are the results on the other half, 12,400 judgements:

| Was the fact kept? | Dropped facts noticed | Kept facts recognised | Correct |
|---|---|---|---|
| Version 0.1's rule | 16% | 98% | 52% |
| This version | 79% | 75% | 77% |
| One human labeller | 92% | 91% | 92% |

Then I fixed the rule, published [the plan](PROTOCOL.md), and ran it once on [UniSumEval](https://github.com/DISL-Lab/UniSumEval-v1.0), which it had never seen: nine kinds of text, nine other AI systems, 19,920 judgements. It was right on **79%**, against 74% for counting shared words and 53% for version 0.1. It recognised 68% of the kept facts and noticed 87% of the dropped ones.

This tests whether a fact is still in a text (`whoknew/facts.py`, used by the AI test above). It doesn't test the verdicts on hierarchies. For those I know of no public data.

**What those AI systems did:** they kept 47% of the facts about serious harm and 44% of the others. The difference is well within chance (95% interval −7 to +9 points). Bad news got no special care. The systems are from 2017 to 2020 and the texts are news articles, so this says nothing certain about today's models or about company reports.

On UniSumEval it was 40% and 43%, which is also within chance. Run them with `python -m evals.ai_summaries PATH` and `python -m evals.unseen PATH`.

### On my own cases, with my own labels

These looked better than the independent evaluation did. Trust that one.

I wrote 226 pairs of a warning and the report above it. The last 30 were written after the rules were fixed, and scored once:

| 30 clean cases | Version 0.1 | This version |
|---|---|---|
| Healthy warnings wrongly accused | 7 of 12 | 2 of 12, and 3 unsure |
| Damaged warnings called fine | 1 of 18 | 0 of 18, and 1 unsure |
| Exact verdict | 15 of 30 | 20 of 30 |

Three earlier sets were clean when I first used them, and those results were worse. They are why the rules changed:

| First run on | Exact, 0.1 → new | Wrongly accused, 0.1 → new | Called fine, 0.1 → new |
|---|---|---|---|
| Set 3, 40 cases | 24 → 31 | 4 → 4 of 12 | 1 → 0 of 28 |
| Set 4, 36 cases | 20 → 23 | 5 → 5 of 15 | 0 → 1 of 21 |
| Set 5, 30 cases | 19 → 18 | 1 → 1 of 12 | 2 → 3 of 18 |

After the clean run I changed one rule, because it called a real Boeing email fine. None of the 30 results changed. Run everything with `python -m evals.run`.

"Unsure" doesn't just hide the hard cases. On the 26 of 30 that this version answered, it was right on 20, and version 0.1 on 13.

## Where it fails

- **It accuses managers who only reworded a warning:** 5 of 19 in the independent evaluation. That isn't good enough to rely on alone.
- When it isn't sure, it says so, and a person has to read both. That was 9 of 38.
- It sees only what was written. A warning handled by phone looks the same as one that was dropped.
- It doesn't know whether a warning was right.
- English only.

So use it to decide what to ask, never to decide who to blame.

## Has this been done before?

Parts of it, and better: finding omissions in summaries, weighing them by importance, and studying what happens when AI rewrites a text again and again. [LITERATURE.md](LITERATURE.md) compares thirteen papers with this project and says what I didn't find. I make no claim to be first. If you know of related work, please open an issue.

More detail: [REPORT.md](REPORT.md), [the final experiment](experiments/evidence_checks), [DOCUMENTATION.md](DOCUMENTATION.md), [METHODOLOGY.md](METHODOLOGY.md), [LITERATURE.md](LITERATURE.md)

The model in `docs/model` is [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), Apache 2.0. The rest is MIT.
