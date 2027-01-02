# Methodology

What each kind of data is for, what has been tested, and what is still open.

## Five kinds of data, never mixed

| Kind | What | Who labelled it | What it can show |
|---|---|---|---|
| **Development data** | 196 of my pairs in `evals/cases.py` and `evals/fresh2.py` to `fresh4.py`, and half of FineSurE's articles | Me. For FineSurE, its own labellers | Nothing about new cases. The rules were changed after looking at them |
| **Frozen evaluation data** | `evaluation/v1`: 40 of my pairs, with every method's answers. 26 of them are also development data and 14 are not | Ten independent people | How the frozen versions compare. Only the 14 speak about unseen cases |
| **Synthetic examples** | All my pairs, the invented company in `examples/northwind`, `examples/relay.txt`, and the ten reports in `evals/chains.py` | Written by me | How the program behaves on short, clean text. Not how it behaves in a real company |
| **Historical case studies** | Challenger, Columbia and the 737 MAX in `examples/` | Nobody. Copied from official records | That it runs on real documents. Three cases that were chosen because they are famous prove nothing about accuracy |
| **Independently annotated data** | The test half of [FineSurE](https://github.com/DISL-Lab/FineSurE-ACL24) and all of [UniSumEval](https://github.com/DISL-Lab/UniSumEval-v1.0) | Three or four people per fact, hired by the datasets' authors | Whether `whoknew/facts.py` recognises that a fact is still in a text. **Not** whether the verdicts on warnings are right |

The last set of my own, `evals/fresh5.py` with 30 pairs, was written after the rules were frozen and scored once. It isn't development data, but the labels are mine.

## Where the outside labels come from

- **FineSurE** adds key facts to REALSumm: 100 news articles and 25 AI systems. Its paper reports α 0.66 for agreement. On the 12,400 judgements I test on, I calculate 0.73. The articles are split in two by a hash of their id. I chose the rule and its threshold on one half and report the other.
- **UniSumEval** covers 225 texts of nine kinds and nine AI systems. The labellers were crowd workers who had passed an English test. Its paper reports α 0.58 for this question. Only the majority answer is published.

## Results so far

### 1. Is a fact still in the text? Frozen test on unseen data

`PROTOCOL.md` and the code were pushed before the run. 19,920 judgements:

| | Kept facts recognised | Dropped facts noticed | Correct |
|---|---|---|---|
| This rule | 68% | 87% | **79%** (95% interval 78% to 80%) |
| Counting shared words | 47% | 95% | 74% |
| Version 0.1's rule | 99% | 19% | 53% |

- One of the 225 texts was also in FineSurE. Without it the result is the same.
- By kind of text it ranges from 75% to 84%. In fiction it recognises only 47% of the kept facts.
- Facts about serious harm were kept 40% of the time and others 43%. The interval of the difference, −8 to +2 points, includes zero.
- I didn't run FineSurE's own method on this data, so I can't say how the rule compares with it.

### 2. How far does a warning get when AI writes every report?

Ten invented reports, ten levels, three current Claude models (December 2026), one run each. At every level the model also had to fit in another team's news within 60 words.

| Whole after level 10 | Asked for a report | Also told to keep serious warnings | Draft checked by Who Knew? |
|---|---|---|---|
| Serious problem, by the word patterns | 25 of 30 | 28 of 30 | 27 of 30 |
| Serious problem, corrected by reading | 27 of 30 | 30 of 30 | 28 of 30 |
| Everyday problem, by the word patterns | 5 of 30 | 3 of 30 | 2 of 30 |

- **Who Knew?'s check was not better than one sentence in the prompt.** The difference is −3 points (95% interval −13 to +7). The plan said beforehand that this counts against the project.
- It sent back 141 of 300 drafts. By the patterns, 135 of those still had the serious problem whole. Some had lost an everyday problem, which it also follows, so not each of them is a mistake. It missed 15 of the 21 drafts that had lost part of the serious one.
- **These models protected serious problems far better than everyday ones:** 67 points more by the patterns (95% interval 40 to 87). That differs from the older systems in test 1. The setting is also different, so it isn't proof of progress.
- The word patterns were wrong in 5 of the 10 failures that I read. I read all ten level-10 failures of the serious problem, 12 of its 80 successes and 14 failures of the everyday one. Nobody else has checked my reading.
- 409 of the 900 reports were longer than the 60 words I asked for.
- There are only ten reports, all mine, and three models from one company.

### 3. Does "unsure" only hide the hard cases?

On my last 30 pairs, by my own labels: 20 of 30 right when "unsure" counts as wrong, and 20 of the 26 that it answered. Version 0.1 had 15 of 30, and 13 of those same 26. So the gain doesn't come from skipping cases.

## The independent evaluation

| Step | Where | Status |
|---|---|---|
| Guide with separate examples | [`evaluation/v1/GUIDE.md`](evaluation/v1/GUIDE.md) | Sealed |
| Plan: ties, exclusions, measures, conclusions | [`evaluation/v1/PLAN.md`](evaluation/v1/PLAN.md) | Sealed |
| Forty cases with ids | `evaluation/v1/cases.json` | Sealed |
| My labels, and which cases were used in development | `evaluation/v1/key.json` | Sealed |
| Answers of nine methods | `evaluation/v1/predictions.json` | Sealed |
| Checksums | `evaluation/v1/SEAL.json` | A test compares them on every change |
| Labelling page | [`docs/label.html`](docs/label.html) | Closed |
| Scoring | `evals/evaluate.py` | Tested with invented answers |
| Answers from people | `evaluation/responses/` | Ten, scored on 2 January 2027. Not published one by one |
| Results | [`REPORT.md`](REPORT.md), `evaluation/results/v1.json` | **Published.** Not better than version 0.1, and worse than language models |

To repeat it: `python -m evals.freeze` shows how the frozen files were made, and `python -m evals.evaluate evaluation/responses/*.json` scores them. `python -m evals.study` adds the draw and the exploratory parts. The language models' answers can't be reproduced exactly, so they are stored.

**Versions.** The rules are those of version 0.2.0. If a rule changes, the version number has to change too, or a test fails. A changed case, guide or plan goes into `evaluation/v2` with a note below that says what changed, why, and whether any person had labelled by then.

## Known threats to validity

- **I wrote the cases, the guide and the program, with Claude's help.** Three of the compared methods are Claude models, which could favour them. Independent labels remove my judgement from the truth, not from the choice of cases.
- **My labels are public.** They have been in `evals/` since the start. The page asks people not to look and whether they have seen the project, and trusts their answer.
- **I had seen some results before sealing.** I had scored both versions of the program against my own labels, on all forty cases. I also saw how often each other method gave each answer, but didn't score them. The forty cases were drawn at random before that.
- **Few cases, and few people.** Only large differences can show.
- **The answers are always listed in the same order,** which may favour the first ones.

## Changes after sealing

No sealed file has changed. One step departed from the plan: when to stop.

The plan says to set the end of collection before the first file arrives. That didn't happen, and the rule then changed twice. Nothing had been scored or compared with anything at any of these points.

| Date | Files received | Rule |
|---|---|---|
| 29 December 2026 | 1, opened and checked for completeness | Stop at five people |
| 31 December 2026 | At least 1 | Use every file that arrives by 20 January 2027 |
| 2 January 2027 | 10, of which only the first had been checked | Collection is closed. The five-person rule is back for the main result |

**What is scored, fixed on 2 January before scoring:**

- **Primary analysis:** five people, drawn by a fixed rule from everybody who counts under the plan. The plan's only significance test and its conclusions use these five.
- **Exploratory analysis:** everybody who counts, scored with the same script and reported separately. It can't change a conclusion of the primary analysis. If the two disagree, the report will say so.
- **How the five are drawn:** I didn't record the order of arrival, so "the first five" can't be reconstructed. Instead, every participant code gets the SHA-256 checksum of `who-knew evaluation 1:` followed by the code. The five lowest checksums are the primary group. This rule was written down when only one of the ten files had been checked, and it doesn't look at any answer. I knew that one file's code when I wrote the rule. It wasn't drawn.
- **Does the draw matter?** The main difference is also calculated for every possible group of five, and the report gives the range.
