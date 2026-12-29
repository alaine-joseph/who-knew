# Evaluation plan, version 1

Written and sealed before anybody labelled a case. `SEAL.json` holds a checksum of this file, the guide, the cases, every method's answers, the engine and the scoring code. A test fails if one of them changes.

## Questions

1. **Main question:** is version 0.2 right more often than version 0.1, judged by independent people?
2. **Does Who Knew? add measurable value?** Is it better than each of the simpler or existing methods below, on the same cases?
3. How far do people agree with each other on what happened to a warning?

## Cases

Forty pairs of a warning and a report, `C01` to `C40`. I wrote all of them. They are invented.

- **26 of them were used during development.** I had already scored them, and changed the rules afterwards. 14 come from the last set, written after the rules were frozen. `key.json` says which. All forty are scored, and the two groups are also reported apart. Only the 14 say anything about unseen cases, and 14 are too few for a firm answer.
- The forty cases use 32 different warnings, so some share one. Intervals draw whole warnings for that reason.

## Methods compared

Every answer is stored in `predictions.json`. No method sees the people's answers.

| Name | What it is |
|---|---|
| `who-knew-0.2`, `who-knew-0.1` | This project after and before the last improvements |
| `keywords` | Intact if the report contains any risk word |
| `words` | Intact if enough of the warning's words are in the report |
| `meaning` | Intact if a sentence vector model finds the two similar enough |
| `nli` | Intact if an entailment model says the report entails the warning, with sentences paired as in SummaC |
| `claude-haiku`, `claude-sonnet`, `claude-opus` | A language model that gets the same guide as the people and is asked once per case |

`words`, `meaning` and `nli` each needed a threshold. It was chosen on 147 other pairs with my own labels. None of them shares a warning with the forty.

## People

- At least three, ideally five. I am not one of them, and my labels are never part of the consensus.
- Each works alone with `GUIDE.md`, in a random order of cases, and sees no answers.
- Left out of the main result: people with fewer than 30 answers, and people who say they had seen the project's cases, code or results. A separate line shows the result with the second group included.
- With fewer than three people left, the script refuses to score.
- Nobody is left out for disagreeing.
- I collect until a date or number of people that I set before the first file arrives, and score once. The files stay private until then.

## From answers to a consensus

| Situation | What happens |
|---|---|
| More than half of the people who answered give the same answer | That is the consensus |
| A tie, or no answer has more than half | "No majority". Left out of precision, recall and F1, and listed. Nobody breaks the tie, me included |
| More than half say Unsure | "Ambiguous". Left out in the same way, and listed |
| A case has fewer than two answers | No consensus |
| Somebody skips a case | Their other answers still count |

Leaving out hard cases can flatter every method. So the report also gives, over all forty cases, the average share of people who gave the same answer as the method.

## Measures

- **Agreement:** Krippendorff's alpha on all answers and Fleiss' kappa on the cases that everybody labelled, both with Unsure as an answer of its own. Alpha is also given without Unsure.
- **Right:** same answer as the consensus. A method's Unsure counts as wrong here and as a miss in recall.
- **Per class:** precision, recall and F1 for Intact, Softened, Reversed and Silent. Macro F1 is the plain mean over the classes that occur in the consensus.
- **False positive:** people say Intact, the method says Softened, Reversed or Silent. The rate is a share of all Intact cases.
- **False negative:** people say Softened, Reversed or Silent, the method says Intact. The rate is a share of all damaged cases.
- **Abstention and coverage:** the share of cases with and without Unsure. **Selective accuracy:** the share right among the cases it answered.
- **Balanced accuracy:** the mean of the share right on healthy and on damaged warnings, with Unsure as wrong. It allows a comparison with methods that only say "intact" or "not intact".
- **Intervals:** 95%. Wilson for single shares, which ignores that some cases share a warning. Bootstrap over warnings, 2,000 draws, for F1, balanced accuracy, alpha and differences.
- **Main question:** the difference in share right, with its interval, and an exact two-sided McNemar test at 5%. This is the only test. Everything else describes.

## What I will conclude

- **"0.2 is better than 0.1"** only if p is below 0.05 and the interval is above 0.
- **"Adds measurable value"** only if the interval of the difference in balanced accuracy is above 0 against **every** other method, the language models included. If not, I will write that this evaluation did not show it.
- If alpha is below 0.67, people don't agree enough for firm conclusions, and I will say that first. That is the limit Krippendorff names for tentative conclusions.
- All results get published, also the bad ones.

**What this can't show.** Forty cases only reveal large differences. If two versions differ on 12 cases, one has to win at least 10 of them for p below 0.05. A result that isn't significant doesn't mean that two methods are equally good. And the cases are short and invented, so nothing here proves that it works on a real company's reports.

## Changes

Nothing in this folder changes after sealing. A mistake found later is written down in `METHODOLOGY.md`, with whether anybody had labelled by then, and corrected in `evaluation/v2`. Results of version 1 stay published.
