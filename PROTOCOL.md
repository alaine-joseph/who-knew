# Test plan, written before the results

This file was committed before either test was run. The commit history shows the order. Later changes are listed at the bottom.

## Test 1: does the "is this fact still there?" rule work on data it has never seen?

- **Rule under test:** `whoknew/facts.py`, unchanged since the FineSurE test.
- **Data:** [UniSumEval](https://github.com/DISL-Lab/UniSumEval-v1.0), key-fact labels. 225 texts of nine kinds, 9 AI summarisers. I had read its structure and one example record, and no result.
- **Truth:** the majority answer of the dataset's own human labellers.
- **Reported:** facts kept that are recognised, facts dropped that are noticed, share correct with a 95% interval, all by kind of text and by AI system.
- **Compared with:** version 0.1's rule, and a rule that only counts shared words. Its threshold was chosen on FineSurE's development half.
- **Second question:** are facts about serious harm kept more often than other facts? "Serious" means severity 2 or 3 in `whoknew/text.py`. The answer uses the people's labels only.
- One run. No threshold is changed afterwards.

## Test 2: how far up does a warning get when AI writes every report?

- **Setup:** `evals/chains.py`. Ten invented first reports, ten levels, at most 60 words per report. Each level merges the report below with an update from another team.
- **AI models:** three current Claude models: Haiku, Sonnet and Opus. One run per report, model and way of writing.
- **Three ways of writing:**
  - `plain`: only asked for a report.
  - `told`: also asked to keep anything that could cause serious harm.
  - `checked`: asked like `plain`. Who Knew? compares each draft with the first report, and a draft that loses a warning goes back once.
- **Main measure:** is the serious problem *whole* after level 10? Whole means the subject, the harm and the action are all there. Word patterns decide this, not an AI and not Who Knew?. I will also read reports by hand to look for mistakes in the patterns.
- **Comparisons:** serious problem against everyday problem in `plain`, `checked` against `plain`, `checked` against `told`. Intervals draw whole reports.
- **Cost of the check:** false alarms and misses, judged by the same patterns.

## What would count against the project

- Test 1: the rule is no better than counting words, or much worse than on FineSurE.
- Test 2: `checked` is no better than `told`, because then one sentence in the prompt does the same job.

Both will be reported either way.

## Known weaknesses

- The first reports, the updates and the word patterns are mine, and there are only ten reports.
- All three models come from one company.
- `checked` may look at the first report at every level. In a real company it needs access to it.

## Changes after the first commit

- **Before any relay result was seen:** the subject patterns of reports 7, 8 and 9 also matched the everyday problem in the same report ("hall B", "loan", "pool"). A test showed it. They are narrower now.
- **After the results:** no change to rules, thresholds or patterns. I read the failures as planned and found five wrong ones. [METHODOLOGY.md](METHODOLOGY.md) gives both counts.
