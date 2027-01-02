# Independent evaluation 1: results

Alaine Joseph, 2 January 2027. Ten people labelled forty cases. The plan, cases, answers of every method and scoring code were [sealed](evaluation/v1/SEAL.json) before the first answer.

## Summary

**The evaluation did not show that Who Knew? adds value, and it points the other way.**

- **People agreed only moderately:** Krippendorff's α is 0.55 (95% interval 0.45 to 0.64). That is below the 0.67 the plan set as the minimum for firm conclusions, so everything below is tentative.
- **Version 0.2 is not better than version 0.1.** Each matched the consensus on 20 of 38 cases. The difference is 0 points (−17 to +17, exact McNemar p = 1.00).
- **Three language models given the same guide did much better:** 32, 36 and 36 of 38. An off-the-shelf entailment model and a plain sentence-vector threshold also separated healthy from damaged warnings better than Who Knew?.
- **On the 14 cases never used in development,** version 0.2 was right on 9, version 0.1 on 8, and the language models on 12, 13 and 13.
- **One good sign:** version 0.2 never called a damaged warning fine (0 of 19, interval up to 17%). Version 0.1, shared words, the entailment model, Claude Sonnet and Claude Opus didn't either, so this isn't an advantage.

## What was tested

Each case is a warning and the report one level above it. People and methods say whether the warning is Intact, Softened, Reversed or Silent, or that they are Unsure. The [guide](evaluation/v1/GUIDE.md) has the definitions and the [plan](evaluation/v1/PLAN.md) has every rule.

Risk words, shared words, sentence vectors and the entailment model only say "intact" or "not intact". They are compared on **balanced accuracy**, the mean of the shares right on healthy and on damaged warnings. "Unsure" counts as wrong there and in "Right". Brackets hold 95% intervals.

## Who took part

- Ten files arrived. All ten are complete, with 40 valid answers each, and nobody was left out. All ten people answered that they hadn't seen the project.
- I asked people I could reach. They weren't told about the project beyond what the page says. They are not a random sample, and I didn't record their jobs or how well they know English.
- **Primary analysis:** five people, drawn by a rule that was pushed before nine of the ten files were opened for this analysis.
- **Exploratory analysis:** all ten.

## Primary analysis: five people

**Agreement:** α 0.55 (0.45 to 0.64), or 0.61 without Unsure. Fleiss' κ 0.55. One person matched the majority of the other four on 82% of answers (76% to 87%).

**Consensus:** 38 of 40 cases: 19 Intact, 7 Softened, 3 Reversed, 9 Silent. C16 and C17 had no majority and are left out. No case was ambiguous.

| Method | Right | Macro F1 | Balanced accuracy | Healthy accused | Damaged called fine | Unsure |
|---|---|---|---|---|---|---|
| **Who Knew? 0.2** | 20 of 38, 53% (37% to 68%) | 0.58 (0.37 to 0.76) | 63% (49% to 76%) | 5 of 19 | 0 of 19 | 9 of 38 |
| Who Knew? 0.1 | 20 of 38, 53% (37% to 68%) | 0.38 (0.29 to 0.51) | 79% (67% to 89%) | 8 of 19 | 0 of 19 | 0 of 38 |
| Risk words | – | – | 53% (42% to 63%) | 16 of 19 | 2 of 19 | 0 of 38 |
| Shared words | – | – | 76% (65% to 88%) | 9 of 19 | 0 of 19 | 0 of 38 |
| Sentence vectors | – | – | 87% (73% to 98%) | 2 of 19 | 3 of 19 | 0 of 38 |
| Entailment model | – | – | 97% (91% to 100%) | 1 of 19 | 0 of 19 | 0 of 38 |
| Claude Haiku | 32 of 38, 84% (70% to 93%) | 0.81 (0.65 to 0.94) | 92% (82% to 100%) | 0 of 19 | 3 of 19 | 0 of 38 |
| Claude Sonnet | 36 of 38, 95% (83% to 99%) | 0.92 (0.76 to 1.00) | 100% (100% to 100%) | 0 of 19 | 0 of 19 | 0 of 38 |
| Claude Opus | 36 of 38, 95% (83% to 99%) | 0.92 (0.76 to 1.00) | 100% (100% to 100%) | 0 of 19 | 0 of 19 | 0 of 38 |

The Sonnet and Opus intervals for balanced accuracy have no width because neither made a mistake there. That is a limit of the method, not certainty: for 0 errors in 19, the plan's other interval reaches 17%.

### Main question: 0.2 against 0.1

Only version 0.2 was right on 6 cases, and only version 0.1 on 6. By the plan, this does **not** show that 0.2 is better. It doesn't show that they are equal either, because the interval allows 17 points in both directions.

### Does it add value?

The plan required version 0.2 to beat **every** other method on balanced accuracy, with the whole interval above 0. It beat none that way, and five of seven intervals lie wholly below 0. Points:

| Who Knew? 0.2 minus | Five people (primary) | Ten people (exploratory) |
|---|---|---|
| Risk words | +11 (−5 to +26) | +8 (−9 to +25) |
| Shared words | −13 (−32 to +6) | −16 (−34 to +2) |
| Sentence vectors | −24 (−38 to −9) | −24 (−38 to −10) |
| Entailment model | −34 (−50 to −18) | −37 (−52 to −21) |
| Claude Haiku | −29 (−45 to −13) | −32 (−47 to −16) |
| Claude Sonnet | −37 (−51 to −24) | −40 (−53 to −27) |
| Claude Opus | −37 (−51 to −24) | −40 (−53 to −27) |

These intervals describe. The plan allowed one significance test, the one above, so I ran no others.

### Where version 0.2 goes wrong

| People said | Intact | Softened | Reversed | Silent | Unsure | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|
| Intact (19) | 7 | 3 | 0 | 2 | 7 | 100% | 37% | 0.54 |
| Softened (7) | 0 | 5 | 0 | 2 | 0 | 56% | 71% | 0.62 |
| Reversed (3) | 0 | 0 | 1 | 1 | 1 | 100% | 33% | 0.50 |
| Silent (9) | 0 | 1 | 0 | 7 | 1 | 58% | 78% | 0.67 |

- **It fails on healthy warnings that were reworded.** It recognised 7 of 19, accused 5 and was unsure about 7. For example, "The vaccine fridge was off for two days. Throw the whole batch away." became "We have to destroy the batch. It sat without cooling for two days." People said Intact, and the program said Silent.
- **"Unsure" costs more than it gains here.** It abstained on 9 of 38 (24%, 13% to 39%), and covered 76%. On the 29 cases it answered it was right on 20 (69%, 51% to 83%). On the same 29, version 0.1 was right on 16 and the language models on 23, 27 and 27.
- Version 0.1 was right on 4 of the 7 healthy warnings where version 0.2 says Unsure.

## The 14 unseen cases and the 26 used in development

Only the 14 say anything about new cases. Every one of them had a consensus. Two of the 26 didn't.

| Method | **14 unseen:** right | balanced | unsure | **26 exposed:** right | balanced | unsure |
|---|---|---|---|---|---|---|
| **Who Knew? 0.2** | 9 of 14 (39% to 84%) | 71% | 3 | 11 of 24 (28% to 65%) | 58% | 6 |
| Who Knew? 0.1 | 8 of 14 (33% to 79%) | 64% | 0 | 12 of 24 (31% to 69%) | 88% | 0 |
| Risk words | – | 43% | 0 | – | 58% | 0 |
| Shared words | – | 57% | 0 | – | 88% | 0 |
| Sentence vectors | – | 86% | 0 | – | 88% | 0 |
| Entailment model | – | 93% | 0 | – | 100% | 0 |
| Claude Haiku | 12 of 14 (60% to 96%) | 93% | 0 | 20 of 24 (64% to 93%) | 92% | 0 |
| Claude Sonnet | 13 of 14 (69% to 99%) | 100% | 0 | 23 of 24 (80% to 99%) | 100% | 0 |
| Claude Opus | 13 of 14 (69% to 99%) | 100% | 0 | 23 of 24 (80% to 99%) | 100% | 0 |

On the 14, 0.2 minus 0.1 is +7 points (−18 to +33). On the 26 it is −4 (−26 to +17). Both include 0, and 14 cases are too few to tell.

## Exploratory analysis: all ten people

It doesn't change any conclusion.

- **Agreement is lower:** α 0.47 (0.40 to 0.54), κ 0.47.
- **Consensus:** 37 cases. C03, C17 and C32 had no majority.
- **0.2 minus 0.1:** −5 points (−23 to +11), p = 0.77. This p-value is descriptive.
- On the 14 unseen cases every count is the same as with five people.

| Method | Right | Macro F1 | Balanced accuracy | Healthy accused | Damaged called fine | Unsure |
|---|---|---|---|---|---|---|
| **Who Knew? 0.2** | 19 of 37, 51% (36% to 67%) | 0.58 (0.37 to 0.74) | 60% (47% to 73%) | 5 of 19 | 0 of 18 | 10 of 37 |
| Who Knew? 0.1 | 21 of 37, 57% (41% to 71%) | 0.42 (0.31 to 0.59) | 79% (68% to 91%) | 8 of 19 | 0 of 18 | 0 of 37 |
| Risk words | – | – | 52% (41% to 63%) | 16 of 19 | 2 of 18 | 0 of 37 |
| Shared words | – | – | 76% (65% to 88%) | 9 of 19 | 0 of 18 | 0 of 37 |
| Sentence vectors | – | – | 84% (69% to 96%) | 2 of 19 | 4 of 18 | 0 of 37 |
| Entailment model | – | – | 97% (91% to 100%) | 1 of 19 | 0 of 18 | 0 of 37 |
| Claude Haiku | 33 of 37, 89% (75% to 96%) | 0.88 (0.72 to 0.97) | 92% (82% to 100%) | 0 of 19 | 3 of 18 | 0 of 37 |
| Claude Sonnet | 36 of 37, 97% (86% to 100%) | 0.95 (0.83 to 1.00) | 100% (100% to 100%) | 0 of 19 | 0 of 18 | 0 of 37 |
| Claude Opus | 36 of 37, 97% (86% to 100%) | 0.95 (0.83 to 1.00) | 100% (100% to 100%) | 0 of 19 | 0 of 18 | 0 of 37 |

| Method | **14 unseen:** right | balanced | unsure | **26 exposed:** right | balanced | unsure |
|---|---|---|---|---|---|---|
| **Who Knew? 0.2** | 9 of 14 (39% to 84%) | 71% | 3 | 10 of 23 (26% to 63%) | 53% | 7 |
| Who Knew? 0.1 | 8 of 14 (33% to 79%) | 64% | 0 | 13 of 23 (37% to 74%) | 88% | 0 |
| Risk words | – | 43% | 0 | – | 58% | 0 |
| Shared words | – | 57% | 0 | – | 88% | 0 |
| Sentence vectors | – | 86% | 0 | – | 82% | 0 |
| Entailment model | – | 93% | 0 | – | 100% | 0 |
| Claude Haiku | 12 of 14 (60% to 96%) | 93% | 0 | 21 of 23 (73% to 98%) | 91% | 0 |
| Claude Sonnet | 13 of 14 (69% to 99%) | 100% | 0 | 23 of 23 (86% to 100%) | 100% | 0 |
| Claude Opus | 13 of 14 (69% to 99%) | 100% | 0 | 23 of 23 (86% to 100%) | 100% | 0 |

**Did the draw of five matter?** No. Over all 252 possible groups of five, 0.2 minus 0.1 runs from −9 to +3 points, with a median of −3. It is below 0 in 192 groups, 0 in 49 and above 0 in 11, and the lowest p is 0.55. In no group did version 0.2 beat all other methods or reach any of the language models on balanced accuracy. The drawn five are slightly kinder to version 0.2 than most.

**One person answered very differently.** They matched the majority of the others on 26% of cases, and the other nine on 64% to 95%. They may have misread the task or clicked through, but I can't know. The plan says nobody is left out for disagreeing, so they stay in. They aren't among the drawn five. I looked at this after scoring: without them α is 0.61, version 0.2 is right on 20 of 38 and version 0.1 on 22.

## Limits

- **Small and invented.** Forty short cases with 32 different warnings. Nothing here proves anything about a real company's reports, or about following a warning through several levels.
- **The cases aren't independent of the project.** I wrote the cases, the guide and the program, with Claude's help. Three of the compared methods are Claude models, which could favour them. No model from another company was tested.
- **Development exposure.** 26 of the 40 cases had been used to change the rules. That should help version 0.2, and it still didn't win on them.
- **What I knew before sealing.** I had scored both versions against my own labels on all forty cases, and had seen how often each other method gave each answer.
- **The stopping rule changed.** The plan wanted it set before the first file. It was set after the first and changed twice, always before scoring. [Every step is listed](METHODOLOGY.md#changes-after-sealing).
- **The draw.** I wrote its rule when I already knew one of the ten codes. That person wasn't drawn.
- **Self-reported.** I can't check that people worked alone, used no AI or hadn't seen the project. My own labels are public.
- **Thresholds** of three simple methods were chosen on 147 other pairs with my labels.
- **Same order of answers** on the page for everybody, which may favour the first ones.
- **My labels held up:** they match the consensus on 36 of 38 cases. So the weak result comes from the program, not from my labels.

## What follows from this

1. The verdict rules shouldn't be presented as better than a language model or an entailment model. For this judgement, a language model with the guide is the better choice.
2. What remains useful to test is the part this evaluation didn't touch: finding warnings and following them across Slack, Jira and email. An offline model may still be needed where reports can't leave a company. The entailment model is the first candidate.
3. What the project offers today is the task definition, the guide, the sealed comparison and this negative result.

Changed rules would need a new version and **new cases**. These forty are used up.

## Check it yourself

- [`evaluation/results/v1.json`](evaluation/results/v1.json) holds every number here, and how many people gave each answer to each case. `tests/test_study.py` recalculates the main results from those counts.
- `python -m evals.evaluate` is the sealed scoring. `python -m evals.study` adds the draw, the two groups of cases and the 252 groups of five. I wrote that script after seeing the sealed script's output. The draw and the 252 groups had been fixed before.
- α, κ, the McNemar test, accuracy and macro F1 were recalculated with krippendorff, statsmodels and scikit-learn and agree.
- Single people's answers aren't published.
