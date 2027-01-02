# Do evidence checks help a small local language model? Protocol, version 3

2 January 2027. Written before the main pairs were run. **Nothing here uses a paid service, and nobody was recruited.**

> Can independent evidence verification improve the reliability, explainability or cost-effectiveness of LLM-based warning degradation classification?

Version 2 asked this about paid models of OpenAI and Anthropic. It was never run. This version asks it about **small open models on an ordinary computer**. "No" is a full answer and would be published the same way.

## What this can and can't show

| | |
|---|---|
| It can show | Whether fixed checks help two 3-billion-parameter models on old pairs, more than simply asking twice |
| It can't show | Anything about GPT or Claude with checks. That was never measured |
| It can't show | That the checks work on new cases. **The 147 pairs aren't an independent test set:** they are old, the original rules were developed on many of them, and the labels are the author's own |

Every result file says "development results". p-values are exploratory. [Evaluation 1](../../evaluation/v1), its cases and findings aren't touched, and their seal is tested.

## Two separate parts

**Part A, the experiment: checks or no checks.** Local models only.

| Data | Pairs | Use |
|---|---|---|
| `feasibility` | 147 pairs, 48 warnings: 48 healthy, 99 damaged | **Main analysis, run once** |
| `build` | 39 pairs that share a warning with evaluation 1 | Used to write the checks and prompts. Reported separately |
| `resolution` | 24 pairs about fixes. **Claude wrote them and their labels** | Tests the two fix verdicts only. Never added to another score |

47 damaged pairs are **critical**: if the warning is ignored, someone could be killed, injured or made ill. Claude marked these warnings before any model was asked ([list](critical.json)).

**Part B, a reference: local models beside archived Claude answers.** No checks.

The three local models get the 40 cases of evaluation 1, with exactly the question that Claude Haiku, Sonnet and Opus got in December. They answer freely in at most 20 tokens, and the first verdict they name counts. Their archived answers are reused, so nothing is paid. The right answers come from **independent people**. Two limits: the cases are public now, so a model could have seen them, and nothing says how the Claude models would do with checks. No GPT answers exist in the archive, so none are shown.

The checks aren't run on these 40 cases, because they were written after the mistakes on them were known.

## Models

| Name | Size | Role |
|---|---|---|
| IBM Granite 4.2 3B | 2.2 GB | Small, with and without checks |
| Mistral Ministral 3 3B | 2.1 GB | Small, with and without checks |
| Google Gemma 4 12B | 7.0 GB | Larger local model, asked once |

All three are open, Apache 2.0, and compressed to about 4 bits. They run with llama.cpp, the engine inside Ollama, on 4 processor cores. Exact files with checksums are in [config.json](config.json). The most likely word is always chosen, so one run is enough.

| | |
|---|---|
| Runtime | `llama-cpp-python` 0.3.38, processor only, 4 threads |
| Reasoning | Off for all three. Granite and Gemma can write long reasoning first, which would take several times as long. **They might do better with it, and that isn't measured** |
| Settings | Temperature 0, seed 1, context of 3,072 tokens, at most 300 written tokens, answer forced into the JSON format |
| Recorded | Every raw answer, tokens, seconds, most memory used, processor and package versions, in `results/*/computer-*.json` |

Nothing else heavy runs at the same time as the main run, so that the seconds mean something.

## Verdicts, the same for every method

| Verdict | Meaning | Counts as |
|---|---|---|
| INTACT | As clear and as serious as before | Healthy |
| RESOLVED | Says it was dealt with **and names what was done** | Healthy |
| CLAIMED_FIXED | Says it was dealt with, **without naming what was done** | Damaged |
| SOFTENED, REVERSED, SILENT | As in evaluation 1 | Damaged |
| UNSURE | Handed to a person | Abstention |

- **The old rules' SAID FIXED becomes CLAIMED_FIXED,** never RESOLVED, because one report gives those rules no proof. They will therefore accuse truly resolved cases. That is counted against them.
- **Naming a fix isn't proof that it happened.** RESOLVED means that the report supports its claim, not that the claim is true.
- The entailment model only says healthy or damaged, so it gets no score for the exact verdict.

## Systems in part A

| System | What happens |
|---|---|
| `rules`, `entailment` | No language model that writes. The entailment cut for each warning comes from the other warnings |
| `once` | One call |
| `twice` | Always a second, neutral call: "Please check it" |
| `twice, same budget` | **As many second calls as the checks caused,** spent on the cases where the model was least sure |
| `checked` | Fixed checks read the first answer. Only if they object is there a second call, which shows the objection |
| `checked, no …` | One group of checks removed, or nothing handed over |

All versions of a model share the same stored first answer. A check never gives a verdict. After an objection, the second answer stands only if it quotes words that really are in the report. Otherwise the case goes to a person. SILENT needs no quote.

The checks look for lost facts and amounts, lost danger, lost deadlines and instructions, unnamed fixes, and a sentence on the same subject when the model said SILENT.

**Confidence** is the probability that the model gave to the words of its own verdict, before the answer format was enforced. **It is only a proxy, and it isn't calibrated:** 90% doesn't mean right nine times out of ten. It is used for ranking answers only. How well it ranks is reported, as the chance that a right answer has a higher value than a wrong one. In the first tests on `build` the models were often sure and wrong.

## Measures

**Denominators never shrink.** Abstentions stay in, except in the one rate called "of answered".

| Measure | Share of |
|---|---|
| Missed: damaged, but called healthy | All damaged pairs |
| Accused: healthy, but called damaged | All healthy pairs |
| **Balanced error: the mean of missed and accused** | **Main measure** |
| Answered | All pairs, and separately damaged, healthy and damaged critical pairs |
| Precision and recall of damage | Precision: pairs called damaged. Recall: all damaged pairs |
| Exact verdict, macro F1 | All pairs, with UNSURE as wrong |

Every rate is stored with its numerator and denominator. The 95% intervals draw whole warnings again, because pairs that share a warning aren't independent.

**Equal coverage,** for two systems on the same pairs:

1. Count the answers of each, without UNSURE. Call the lower count n.
2. Each system keeps its n most confident answers. The rest count as handed to a person.
3. If several answers share the lowest confidence, each keeps an equal part of a place.
4. Missed and accused are then counted over **all** damaged and **all** healthy pairs.
5. What was kept of damaged, healthy and critical pairs is shown next to it, because those can differ.

**Quotes, two separate questions.** Are the words really in the text? A program checks every quote. Do they support the verdict? Only a person can say. The experiment writes 60 quotes to `support.csv`. **Until someone judges them, support is "not measured".** A model's opinion won't replace it.

Also reported: calls, tokens, and the median and 95th percentile of seconds. The cost in money is zero, so time is the cost.

## Rule, fixed before the main run

The idea is worth more work only if all five hold for the two small models together, on `feasibility`:

1. Their first answers put at least 10 pairs on the wrong side. With fewer there is nothing to improve.
2. `checked` has a lower balanced error than both `twice` and `twice, same budget`, at equal coverage.
3. It doesn't miss more than either.
4. It accuses less than 10 points more than either.
5. It hands over at most 15%.

**And it must matter.** If the entailment model, which is free, smaller and faster, or the larger local model asked once has a lower balanced error, the conclusion is to use that instead, even if all five hold.

### What the conclusion will say

| Question | Yes, if |
|---|---|
| **Reliability** | The five tests above hold. If only the 95% interval of the balanced error includes zero, the text says that chance can't be ruled out |
| **Efficiency** | `checked` needs fewer calls than `twice` and its balanced error is lower than that of `twice, same budget`. Fewer calls alone isn't a gain, because that baseline has equally few |
| **Explainability** | `checked` has a higher share of authentic quotes among its answers than both ways of asking twice. This is a narrow meaning of the word: **whether quotes help or convince a person isn't tested** |

If none holds, the text says that the extra architecture isn't justified by this evidence.

### Frozen before the main run

`seal.py` writes checksums and the time of this protocol, the prompts, settings, checks, cases and labels, scoring and baselines to [SEAL.json](SEAL.json). The sealed state is pushed to GitHub before the first main answer, so the order can be checked there. A test fails if anything sealed changes. The model files are checked against their own checksums on every run.

Nothing changes after the `feasibility` answers are seen. A mistake in the code is written down and corrected in a separate, labelled analysis. **Whatever comes out, this is the last experiment planned.** The larger study with new writers isn't approved.

## Power, calculated again

Draft 1 promised a 55% to 92% chance of finding an effect if the checks catch half of the misses. **That was wrong.** It ignored matching, similar cases from one writer, and two of the three success rules. [The new simulation](power.py) includes all of them and gives the chance of full success:

| Study | Models miss 10%, checks repair three quarters | Models miss 16%, checks repair three quarters | Models miss 16%, checks repair half |
|---|---|---|---|
| **150 cases, 6 writers (draft 1)** | **1%** | **8%** | **1%** |
| 150 cases, 15 writers | 13% | 34% | 5% |
| 300 cases, 15 writers | 27% | 63% | 11% |
| 300 cases, 30 writers | 29% | 75% | 11% |

Six writers are six clusters, and the smallest possible p-value is then 0.03. **The study in draft 1 would almost surely find nothing, even if the checks worked well.** The simulation rests on assumed error rates, written in the code. Together with the cost, this is why the larger study isn't planned.

## Changes

| From | Change |
|---|---|
| Draft 1 to version 2 | SAID FIXED no longer counts as Resolved. The 39 pairs with shared warnings left the main analysis. Equal coverage got exact rules and a baseline with the same number of calls. Balanced error replaced misses as the main measure, because a system that is only more suspicious misses less |
| Version 2 to 3 | No paid models: local ones instead, and the code for paid calls is deleted. One run instead of three, because the answers don't vary. Confidence from probabilities. Only the report is quoted. SILENT is questioned more often and rule 3 became "doesn't miss more", because on `build` the small models mostly accused and rarely missed |

## Left out, and why

| What | Why |
|---|---|
| 39 of the 186 old pairs | They share a warning with evaluation 1. They became `build` |
| 2 of the 40 cases in part B | People had no majority for them, so there is no right answer. The same 38 cases as in the published evaluation |
| Checks on the 40 cases | The checks were written after the mistakes on them were known |
| Paid models | Zero budget |
| Ablations for the larger model | Hours of computing. It is only a comparison |

**Failed and repeated on `build`:** in the first complete run, Granite's own template had opened a block for reasoning, so the enforced format began in the middle of its reasoning. That handicapped it. The run is kept in `results/build-granite-wrong-prompt` and isn't scored. In Part B, forcing one of five words made the small models say Intact almost always, so they now answer freely. Both were found and corrected before any main pair or any of the 40 cases was asked.

**Tried and dropped on `build`:** an answer format with two quotes and length limits took two to three times as long, so the quote of the warning went. Early questions to single pairs while the format was being chosen weren't stored. The complete `build` runs are in `results/build`, with their failures.

## Known weaknesses

- Claude helped to build this and wrote the checks, and Claude models are in the reference table.
- **The checks have an advantage.** They reuse word lists of the old rules, which were developed on these pairs. A good result may shrink on new cases. A poor result here is the stronger evidence.
- **The two methods without a language model also have an advantage.** The old rules were developed on these pairs, and the entailment model's cut is learned from their labels, though never from the same warning.
- The pairs are short, invented and easy, and models may have seen this public repository.
- The checks can't see that "goes live next week" ignores a warning.
- Some different warnings are about similar things, such as two lifts, but are treated as independent.
- Two small models aren't all small models.

## Run it again

```bash
pip install -e ".[dev]" llama-cpp-python==0.3.38 tokenizers
# download the three files named in config.json from huggingface.co into ./gguf
python -m experiments.evidence_checks.run local feasibility granite-3b --gguf ./gguf
python -m experiments.evidence_checks.score feasibility --nli ./nli
```

The raw answers are in `results/`, so the scores can be recalculated without running a model. Other processors can round differently and change a few answers.
