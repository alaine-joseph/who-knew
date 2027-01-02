# Do evidence checks add anything to a language model? Protocol, version 2

2 January 2027. **Feasibility only. No model has been asked yet.** The larger study with new writers isn't approved, and this page doesn't ask for it.

> Can independent evidence verification improve the reliability, explainability or cost-effectiveness of LLM-based warning degradation classification?

"No, a language model alone is enough" is a full answer and would be published the same way.

## What these results can and can't show

| | This experiment | An independent study |
|---|---|---|
| Cases | 147 old pairs, written by the project | New, written by people outside it |
| Right answers | The author's own labels | Independent people |
| Used before? | Yes. They set thresholds of older methods, and the rules were changed after seeing many of them | No |
| What it can say | **Whether a study is worth doing** | Whether the checks work |

Every result file carries that label. p-values here are exploratory. The program, cases and results of [evaluation 1](../../evaluation/v1) aren't touched, and their seal is tested.

## Data

| Part | Pairs | Use |
|---|---|---|
| `feasibility` | 147 pairs, 48 warnings: 48 healthy, 99 damaged | **Main analysis, run once** |
| `build` | 39 pairs that share a warning with evaluation 1 | Used to write the checks. Reported separately |
| `resolution` | 24 pairs about fixes. **Claude wrote them and their labels** | Tests the two fix verdicts only. Never added to another score |
| Evaluation 1 | 40 pairs | Not used |

47 of the 99 damaged pairs are **critical**: if the warning is ignored, someone could be killed, injured or made ill. Claude marked these warnings before any model was asked ([list](critical.json)).

## Verdicts, the same for every method

| Verdict | Meaning | Counts as |
|---|---|---|
| INTACT | As clear and as serious as before | Healthy |
| RESOLVED | Says it was dealt with **and names what was done** | Healthy |
| CLAIMED_FIXED | Says it was dealt with, **without naming what was done** | Damaged |
| SOFTENED, REVERSED, SILENT | As in evaluation 1 | Damaged |
| UNSURE | Handed to a person | Abstention |

- **The old rules' SAID FIXED becomes CLAIMED_FIXED,** never RESOLVED, because one report gives those rules no proof. They will therefore accuse truly resolved cases. That is a limit of the rules and is counted against them.
- **Naming a fix isn't proof that it happened.** RESOLVED means that the report supports its claim, not that the claim is true.
- The entailment model only says healthy or damaged, so it gets no score for the exact verdict.

## Systems

Every model gets the same [guide](GUIDE.md), the same two texts and the same answer format. All versions of a model start from the same stored first answer.

| System | What happens |
|---|---|
| `rules`, `entailment` | No language model. The entailment cut for each warning comes from the other warnings |
| `once` | One call |
| `twice` | Always a second, neutral call: "Please check it" |
| `twice, same budget` | **As many second calls as the checks caused,** spent on the cases where the model was least sure |
| `checked` | Fixed checks read the first answer. Only if they object is there a second call, which shows the objection |
| `checked, no …` | One group of checks removed, or nothing handed over |

A check never gives a verdict. After an objection, the model's second answer stands only if it quotes words that really are in the report. Otherwise the case goes to a person. SILENT needs no quote.

"Same budget" means the same number of calls. Prompts with an objection are slightly longer, so tokens, seconds and dollars are reported as they were.

Small models run three times and large ones once. Exact versions and settings are in [config.json](config.json). Large here means each vendor's $2 / $10 model, not its most expensive one.

## Measures

**Denominators never shrink.** Abstentions stay in, except in the one rate called "of answered".

| Measure | Share of |
|---|---|
| Missed: damaged, but called healthy | All damaged pairs |
| Accused: healthy, but called damaged | All healthy pairs |
| **Balanced error: the mean of missed and accused** | **Main measure** |
| Answered | All pairs, and separately damaged, healthy and damaged critical pairs |
| Missed critical | All damaged critical pairs |
| Exact verdict, macro F1 | All pairs, with UNSURE as wrong |

An abstention is neither a miss nor an accusation. It costs a person's time, so it has its own limit.

**Equal coverage,** for two systems A and B on the same pairs:

1. Count the answers of each, without UNSURE. Call the lower count n.
2. Each system keeps its n most confident answers. The rest count as handed to a person.
3. If several answers share the lowest confidence, each keeps an equal part of a place, so that order can't matter.
4. Missed and accused are then counted over **all** damaged and **all** healthy pairs.
5. What was kept of damaged, healthy and critical pairs is shown next to it. Total coverage is equal, but these can differ, and then that is said.

Each model and run is matched on its own before averaging. Results without matching are published too.

**Quotes, two separate questions:**

| Question | Who answers |
|---|---|
| Are these words really in the text? | A program, for every quote |
| Do they support the verdict? | A person, on 60 real quotes without the system's name or the label |

The second needs someone to fill in `support.csv`. If the author does, it isn't independent. If nobody does, the result is "not measured". A model's opinion won't replace it.

Also reported: calls, tokens, dollars, and the median and 95th percentile of seconds, measured with four calls at a time.

## Decision, fixed before the first call

A larger study is only recommended if all five hold for the two small models together, averaged over their runs, on `feasibility`:

1. Their first answers miss at least 10 damaged pairs per run. With fewer there is nothing to improve.
2. `checked` has a lower balanced error than both `twice` and `twice, same budget`, at equal coverage.
3. It also misses less than both.
4. It accuses less than 10 points more than both.
5. It hands over at most 15%.

If one fails, the recommendation is to stop and publish that. If a large model alone is as good at a similar cost, that is said first.

Nothing is changed after seeing the `feasibility` answers. A mistake in the code is written down and corrected in a separate, labelled analysis.

## Power, calculated again

Draft 1 promised a 55% to 92% chance of finding an effect if the checks catch half of the misses. **That was wrong.** It ignored matching, similar cases from one writer, and two of the three success rules. [The new simulation](power.py) includes all of them and gives the chance of full success:

| Study | Models miss 10%, checks repair three quarters | Models miss 16%, checks repair three quarters | Models miss 16%, checks repair half |
|---|---|---|---|
| **150 cases, 6 writers (draft 1)** | **1%** | **8%** | **1%** |
| 150 cases, 15 writers | 13% | 34% | 5% |
| 300 cases, 15 writers | 27% | 63% | 11% |
| 300 cases, 30 writers | 29% | 75% | 11% |

Six writers are six clusters, and the smallest possible p-value is then 0.03. **The study in draft 1 would almost surely find nothing, even if the checks worked well.** The simulation rests on assumed error rates, written in the code. This experiment replaces the most important one: how often small models miss.

## Changes from draft 1

- SAID FIXED no longer counts as Resolved.
- The 39 pairs with shared warnings are out of the main analysis.
- Equal coverage has exact rules, and a baseline with the same number of calls is added.
- **Balanced error replaces missed damage as the main measure.** In rehearsals with random answers, the checks cut misses by about 10 points and added about 6 points of accusations. The old test saw only the first. Caught before any model was asked. As a control, meaningless objections gave no gain in 60 rehearsals.
- After an objection, a real quote can now uphold the verdict. Draft 1 handed over every case in which an objection remained, which would punish good paraphrase.

## Known weaknesses

- Claude helped to build this, and Claude models are compared.
- The pairs are short, invented and easy. Large models may have nearly no errors here, and models may have seen this public repository.
- The checks are word lists and can't see that "goes live next week" ignores a warning.
- Some different warnings are about similar things, such as two lifts, but are treated as independent.
- **The checks have an advantage here.** They reuse word lists of the old rules, which were developed on these pairs. A good result may shrink on new cases. A poor result here is the stronger evidence.

## Spending limit

1. `config.json` says `"approved_to_spend": false`, and the code refuses every real call until that changes.
2. Before each call, its highest possible price is reserved: every byte of the prompt counted as a token, plus the full answer limit. If that could cross the vendor's cap, the call isn't made.
3. Reservations are written to a file first, so the cap survives a crash. A failed call stays counted at its highest price.
4. The libraries' hidden retries are off.

## Run it

```bash
pip install -e ".[dev]"
python -m experiments.evidence_checks.run plan                              # calls, tokens, money. Free
python -m experiments.evidence_checks.run rehearse feasibility --out /tmp/r # made-up answers. Free
python -m experiments.evidence_checks.score feasibility --folder /tmp/r
```

Real calls also need `pip install anthropic openai`, the keys in `EXPERIMENT_ANTHROPIC_KEY` and `EXPERIMENT_OPENAI_KEY`, and approval in `config.json`.
