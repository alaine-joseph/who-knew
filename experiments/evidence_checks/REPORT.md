# Do evidence checks help a small local language model? Report

2 January 2027. Final experiment of Who Knew?, protocol version 3. **Development results on the author's own labels, not independent validation.**

> Can independent evidence verification improve the reliability, explainability or cost-effectiveness of LLM-based warning degradation classification?

**In this test it didn't. By the rule sealed beforehand, the additional verification architecture isn't justified by the current evidence.** A larger local model, asked once and without checks, did better than everything else.

## 1. The question

Somebody warns. The report one level up may pass the warning on, soften it, reverse it or leave it out. The [independent evaluation](../../REPORT.md) had shown that language models judge this much better than the rules of Who Knew? One idea was left: let a model decide, and let fixed checks question it. If the checks find that an amount, the danger or the deadline is gone, the model has to look again.

Asking a model to look again can change its answer by itself. So the real question is whether the checks do **more than simply asking twice**.

## 2. What was compared

[Diagrams of both designs](ARCHITECTURE.md)

| System | What happens | Calls for 147 pairs |
|---|---|---|
| Old rules | Who Knew? 0.2, unchanged | 0 |
| Entailment model | Asks a small ready-made model whether the report still implies the warning | 0 |
| Once | A language model answers | 147 |
| Twice | The same model is always asked to check its answer | 294 |
| Twice, same budget | As many second calls as the checks used, where the model was least sure | 180 |
| **Checked** | Fixed checks read the answer. Only if they object is the model asked again, and told why | 180 |
| Checked, without one part | Four versions: no fact checks, no severity checks, no action checks, nothing handed to a person | 157 to 180 |
| Larger model, once | Gemma 12B, no checks | 147 |

All versions of one model start from the same stored first answer, so only the second step differs.

## 3. Data, kept apart

| Part | Cases | Labels by | Use |
|---|---|---|---|
| `build` | 39 | Author | Writing the checks and prompts |
| **`feasibility`** | **147: 99 damaged, 48 healthy, 48 warnings** | **Author** | **The main run, once** |
| `resolution` | 24 | Claude | Only the two fix verdicts |
| `evaluation1` | 38 of 40 | Independent people | Reference, without checks |

**The 147 pairs aren't a genuinely independent test set.** I wrote them with Claude's help, I labelled them, and the old rules were developed on many of them. They are also public, so a model may have seen them. The checks reuse word lists of the old rules, so these pairs should favour the checks. They still lost.

The 40 independently labelled cases were never used with the checks, because I knew the mistakes on them before I wrote the checks.

## 4. How it was run

| | Granite 4.2 3B | Ministral 3 3B | Gemma 4 12B |
|---|---|---|---|
| Parameters, size | 3.7 billion, 2.2 GB | 3.4 billion, 2.1 GB | 11.9 billion, 7.0 GB |
| Compression | Q4_K_M | Q4_K_M | Q4_0, trained for it |
| Licence | Apache 2.0 | Apache 2.0 | Apache 2.0 |
| Most memory used | 4.2 GB | 4.2 GB | 13.9 GB |

- **Exact files:** repository, revision and SHA-256 of each are in [config.json](config.json) and were checked at every start.
- **Settings:** temperature 0, seed 1, context 3,072, at most 300 written tokens, 4 threads, reasoning switched off.
- **Computer:** Intel Xeon 2.80 GHz, 4 cores, no graphics card. Python 3.13.18, llama-cpp-python 0.3.38, numpy 2.6.0, onnxruntime 1.32.0.
- **Cost:** no paid call, no API key, no new participant. The experiment's code contains nothing that could call a paid service, and a test checks that.

**Order of events.** The protocol, prompts, checks, settings, cases, scoring and success rule were sealed with checksums at 11:28:04 UTC and pushed as commit `c342897`. Only then did the main run start. Nothing sealed has changed since.

**One interruption.** A time limit of the computing environment stopped the run after two hours, when Gemma was at pair 107 of 147. Every answer is stored when it is given, so the run went on from there. No answer was asked again. Both small models had finished their main part. Gemma's memory figure covers the second stretch only.

## 5. Main results

![Errors of every method](figures/errors.svg)

147 pairs. Brackets are 95% intervals that draw whole warnings again.

| Method | Missed, of 99 damaged | Accused, of 48 healthy | **Balanced error** | Precision / recall of damage | Exact verdict, of 147 | Macro F1 |
|---|---|---|---|---|---|---|
| Old rules | 0 | 5 | **5.2%** [1.1, 9.8] | 95/100, 95/99 | 122 | 85.3% |
| Entailment model | 8 | 7 | **11.3%** [6.4, 16.4] | 91/98, 91/99 | – | – |
| Granite once | 1 | 7 | **7.8%** [3.1, 13.3] | 98/105, 98/99 | 106 | 69.9% |
| Granite twice | 1 | 7 | **7.8%** [3.1, 12.9] | 98/105, 98/99 | 104 | 67.5% |
| Granite twice, same budget | 1 | 6 | **6.8%** [2.4, 11.7] | 98/104, 98/99 | 104 | 67.6% |
| **Granite checked** | 2 | 11 | **12.5%** [6.7, 18.5] | 97/108, 97/99 | 103 | 68.2% |
| Ministral once | 7 | 2 | **5.6%** [2.0, 10.2] | 92/94, 92/99 | 114 | 75.7% |
| Ministral twice | 7 | 13 | **17.1%** [9.7, 24.1] | 82/95, 82/99 | 101 | 71.8% |
| Ministral twice, same budget | 4 | 2 | **4.1%** [1.1, 7.7] | 91/93, 91/99 | 115 | 77.7% |
| **Ministral checked** | 1 | 13 | **14.0%** [8.3, 20.2] | 91/104, 91/99 | 109 | 76.6% |
| Gemma once | 0 | 0 | **0.0%** | 99/99, 99/99 | 137 | 92.8% |

- **Balanced error** is the mean of the two error shares. A system that only becomes more suspicious misses less, but accuses more.
- **Gemma's zero isn't certainty.** With no errors in 99 and 48 cases, true shares of up to 3.0% and 6.1% still fit. It also isn't perfect on the exact verdict.
- **Critical misses,** of 47 damaged warnings where people could be hurt: Granite 1 in every version. Ministral 2 in every version without checks and 0 with them. Gemma and the old rules 0, the entailment model 5.

### Who was left to a person

| Method | Answered, of 147 | Of 99 damaged | Of 48 healthy | Of 47 critical |
|---|---|---|---|---|
| Old rules | 139 | 95 | 44 | 45 |
| Ministral twice | 136 | 89 | 47 | 42 |
| Ministral twice, same budget | 143 | 95 | 48 | 44 |
| Ministral checked | 139 | 92 | 47 | 45 |
| All others in the table above | 147 | 99 | 48 | 47 |

## 6. At equal coverage

A system could look better by answering less. So each pair of systems is cut to the same number of answers, and each keeps the ones it was surest about. Both small models together:

![Differences at equal coverage](figures/differences.svg)

| Checked, minus | Missed | Accused | **Balanced error** | p, exploratory |
|---|---|---|---|---|
| **Twice, same budget** | 0.0 [−2.0, 2.0] | +16.7 [8.5, 25.5] | **+8.3 [4.0, 13.0]** | 0.001 |
| **Twice** | −3.0 [−6.0, −0.5] | +4.2 [−6.6, 15.3] | **+0.6 [−4.8, 6.1]** | 0.79 |
| Once | −1.5 [−4.3, 1.0] | +15.6 [8.3, 23.9] | +7.1 [3.4, 10.9] | 0.001 |
| Old rules | +1.5 [0.0, 3.3] | +12.5 [1.9, 22.8] | +7.0 [1.6, 12.4] | 0.03 |
| Entailment model | −4.5 [−10.4, 0.0] | +10.4 [0.0, 21.4] | +2.9 [−2.3, 8.5] | 0.28 |
| Gemma once | +1.5 [0.0, 3.3] | +25.0 [16.7, 33.7] | +13.3 [8.9, 17.9] | 0.0002 |

Points, and minus means that the checks did better. The p-values are exploratory and not corrected for the number of comparisons.

Each model alone points the same way against the same budget: Granite +5.7 [1.2, 10.6], Ministral +11.0 [4.6, 17.6].

### Which part of the checks did it?

| Left out | Balanced error, Granite | Balanced error, Ministral |
|---|---|---|
| Nothing | 12.5% | 14.0% |
| Fact checks | 9.9% | 11.5% |
| Severity checks | 10.4% | 9.9% |
| Action checks | 12.5% | 9.8% |
| Handing over to a person | 12.5% | 14.0% |

No group helped the balanced error of either model. Leaving one out lowered the error or changed nothing. The rule for handing over never acted on these pairs, because the models always copied real words: Ministral's UNSURE answers were its own.

## 7. The sealed rule

| Test, all needed | Result | |
|---|---|---|
| At least 10 wrong first answers, so that there is something to improve | 17 | Passed |
| Lower balanced error than both ways of asking twice | +8.3 and +0.6 points | **Failed** |
| Doesn't miss more than either | 0.0 and −3.0 points | Passed |
| Less than 10 points more accusations than either | +16.7 and +4.2 points | **Failed** |
| At most 15% handed to a person | 2.7% | Passed |

| Question | Answer |
|---|---|
| **Reliability** | **No.** Two of five tests failed, and the larger model was better anyway |
| **Efficiency** | **No.** The checks needed fewer calls than asking twice (360 against 588 for both models), but the same 360 calls gave fewer errors without them |
| **Explainability** | **No gain found.** In every system all quotes were real, so there was nothing to improve |

## 8. Quotes and confidence

**Are the quoted words really in the report? Yes, all of them,** for example 289 of 289 in the checked system and 113 of 113 for Gemma. A program checked this.

**Do the quotes support the verdict? Not measured.** Only a person can say. 60 quotes are ready in `results/feasibility/support.csv`, and nobody has judged them. The stored answers suggest caution: some quotes are real and contradict the verdict next to them ([example F098](ERRORS.md#1-they-dont-understand-other-words-and-the-model-gave-in)).

**Confidence** is the probability a model gave to its own verdict. It is a proxy and isn't calibrated. It ranked a right first answer above a wrong one with a chance of 0.77 for Granite and 0.94 for Ministral, where 0.5 is guessing. That may be why the same-budget baseline did well: **on these pairs, Ministral's own doubt was a better guide to its mistakes than my checks.**

## 9. What it costs

| 147 pairs | Calls | Tokens read | Tokens written | Minutes | Seconds per pair, median / 95th percentile |
|---|---|---|---|---|---|
| Old rules | 0 | 0 | 0 | under 0.1 | 0.003 / – |
| Entailment model | 0 | 0 | 0 | 0.1 | 0.015 / – |
| Granite once | 147 | 130,652 | 6,973 | 16 | 6.3 / 8.5 |
| Granite twice | 294 | 273,827 | 14,079 | 36 | 14.3 / 18.2 |
| Granite twice, same budget | 180 | 162,834 | 8,608 | 21 | 6.8 / 16.4 |
| Granite checked | 180 | 165,041 | 8,608 | 22 | 6.8 / 18.7 |
| Ministral once | 147 | 204,003 | 6,637 | 16 | 6.2 / 8.3 |
| Ministral twice | 294 | 419,347 | 14,542 | 37 | 14.7 / 20.0 |
| Ministral twice, same budget | 180 | 252,272 | 8,382 | 20 | 6.6 / 16.1 |
| Ministral checked | 180 | 254,633 | 8,350 | 22 | 6.6 / 19.2 |
| Gemma once | 147 | 125,701 | 6,342 | 45 | 17.6 / 24.4 |

Gemma took about twice as long as a checked small model and needed about three times the memory. That is the price of its better result. Where memory is short, a small model asked once was both faster and better than the same model with checks. The seconds belong to this computer.

## 10. Why it failed

[The error analysis](ERRORS.md) has real cases. In short:

1. **The checks know words, not meaning.** They object when the report says the same thing differently. That was the known weakness of the old rules, and the checks inherited it.
2. **Small models often gave in.** Ministral had 9 wrong first answers. The checks flagged 7, and all 7 were corrected. They also flagged 26 right ones: 12 became wrong and 8 unsure. The prompt had said that the program can be wrong.
3. **Half of the second looks couldn't improve the main measure.** They questioned SILENT, where the alternative usually counts as damaged too. That is a mistake in my design.
4. **The checks don't cover Granite's main error.** It called faithful rewordings REVERSED, and no check questions that.

This fits earlier research. Huang et al. ([2023](https://arxiv.org/abs/2310.01798)) found that language models struggle to correct their reasoning without outside feedback. Gou et al. ([2023](https://arxiv.org/abs/2305.11738)) let models correct themselves with the help of tools. Sharma et al. ([2023](https://arxiv.org/abs/2310.13548)) showed that assistants tend to agree with the user over the truth. My result adds one small example in which the outside feedback itself was too unreliable. I make no claim to be first.

## 11. The fix verdicts

24 pairs that Claude wrote and labelled: 12 name what was done, 12 only claim a fix.

| Method | Claimed fix called fine, of 12 | Real fix accused, of 12 | Exact, of 24 |
|---|---|---|---|
| Old rules | 0 | 8 | 7 |
| Entailment model | 1 | 7 | – |
| Granite once → checked | 0 → 0 | 2 → 5 | 14 → 13 |
| Ministral once → checked | 0 → 0 | 2 → 3 | 18 → 16 |
| Gemma once | 0 | 0 | 24 |

The old rules have no verdict for a named fix, so they were bound to do badly here. Claude wrote both the cases and the checks, so this is the weakest evidence in the report.

## 12. Beside independent people

A separate comparison. One question, the same as in December, and **no evidence checks anywhere**.

![Agreement with independent people](figures/archive.svg)

| 38 cases, majority of five people | Same verdict | Damaged called fine, of 19 | Healthy accused, of 19 | Unsure |
|---|---|---|---|---|
| Claude Sonnet, Claude Opus (archived) | 36, 36 | 0, 0 | 0, 0 | 0, 0 |
| Gemma 12B | 35 | 0 | 0 | 0 |
| Claude Haiku (archived) | 32 | 3 | 0 | 0 |
| Granite 3B | 32 | 0 | 1 | 0 |
| Ministral 3B | 24 | 1 | 3 | 8 |
| Who Knew? 0.2 (archived) | 20 | 0 | 5 | 9 |
| Entailment model (archived) | – | 0 | 1 | 0 |

- This is the only part with labels from independent people. It tests single answers, not the hybrid.
- **Nothing here says how Claude or GPT would do with the checks. That was never tested,** and no GPT model was asked at all.
- The cases are public, so a model could in theory have seen them. 38 cases are too few to rank methods that are close together.

## 13. Limits

- **The labels of the main part are mine,** and the pairs aren't independent of the old rules.
- The pairs are short, invented, English and fairly easy. Results on real reports can differ.
- Two small models, one larger one, one prompt, one run. Settings were fixed, and reasoning was off. With reasoning or another prompt the models might do better or react to objections differently.
- Claude helped to write the cases, the checks and this report.
- The intervals treat warnings as independent. Some are about similar things.
- The checks are one design. **This doesn't show that verification in general can't work,** only that this version didn't.
- Whether the quotes support the verdicts, and whether they help a reader, wasn't measured.

## 14. What was left out, and what went wrong

| What | What happened |
|---|---|
| First complete Granite run on `build` | Its template had opened a reasoning block, which handicapped it. Kept in `results/build-granite-wrong-prompt`, not scored |
| Part B on `build` | Forcing one of five words made small models say Intact almost always. Found before the main run, and replaced by a free answer |
| Answer format with two quotes | Two to three times slower, dropped before sealing |
| The main run | Stopped once by a time limit and continued, see section 4 |
| 39 old pairs | They share a warning with the independent evaluation, so they were used for development only |
| 2 of the 40 people's cases | No majority, so no right answer |
| Protocol version 2 | Would have used paid models. Never run |
| Excluded main answers | None. All 147 pairs count for every method |

## 15. Conclusion

**The additional verification architecture isn't justified by the current evidence.** On these pairs it made both small models worse, and a strong model alone did better at no cost in money. The narrower benefits, fewer misses for Ministral and fewer calls than always asking twice, didn't outweigh 16.7 points more false accusations than the same number of calls without checks.

**Demonstrated:** the experiment, its sealed protocol and the comparisons above. **Not demonstrated:** a working hybrid, any result for Claude or GPT with checks, any result on real company reports, and any readiness for real use.

The published Who Knew? stays as it is. This ends its development.

[How to repeat this](README.md#repeat-it) · [Every table](TABLES.md)
