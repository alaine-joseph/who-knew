# The final experiment in one page

**Question.** A language model says whether a warning survived in the report one level up. Does it get better if fixed checks compare its verdict with the two texts and object where they see a problem?

**Method.** Two small open models (Granite 4.2 3B and Ministral 3 3B) and a larger one (Gemma 4 12B) ran on an ordinary processor. Nothing was paid and nobody was recruited. The protocol, prompts, checks, cases, scoring and success rule were sealed and pushed before the main run on 147 pairs. The strictest comparison gave each model **as many second calls as the checks used**, but spent them where the model itself was least sure.

**Result. The checks didn't help, and by the sealed rule the extra architecture isn't justified.**

| 147 old pairs | Missed, of 99 damaged | Accused, of 48 healthy | Balanced error |
|---|---|---|---|
| Granite 3B once → with checks | 1 → 2 | 7 → 11 | 7.8% → 12.5% |
| Ministral 3B once → with checks | 7 → 1 | 2 → 13 | 5.6% → 14.0% |
| **Gemma 12B, once, no checks** | **0** | **0** | **0.0%** |
| Old rules of Who Knew? | 0 | 5, and 4 unsure | 5.2% |
| Entailment model | 8 | 7 | 11.3% |

- **Reliability: no.** At equal coverage, both small models together had a balanced error 8.3 points higher with checks than with the same number of calls (95% interval 4.0 to 13.0).
- **Efficiency: no.** The checks needed 39% fewer calls than always asking twice, but the same number of calls was better spent without them.
- **Explainability: no gain found.** Every quote by every method was really in the text. Whether a quote supports its verdict wasn't judged by a person.
- **One thing worked.** Ministral made 9 wrong first answers. The checks flagged 7 of them, and all 7 were corrected. But they also flagged 26 right ones, and 20 of those became wrong or unsure.

**Why.** The checks look for words, so they object when a manager says the same thing differently. Small models often gave in to a wrong objection.

**Beside independent people.** On the 38 cases of the published evaluation, one question and no checks: Gemma 12B agreed with people on 35, Granite 3B on 32, Ministral 3B on 24. The archived answers of Claude Haiku, Sonnet and Opus had 32, 36 and 36. Who Knew? 0.2 had 20.

**Limits.** The 147 pairs aren't an independent test set: I wrote the labels, and the old rules were developed on many of the pairs. They are short and easy, and a model may have seen them in this public repository. Two small models aren't all small models. **GPT and Claude were never tested with these checks.**

**Recommendation.** Keep the published program as it is, don't add the checks, and use a stronger model alone where one fits. [Full report](REPORT.md) · [Cases](ERRORS.md) · [All tables](TABLES.md)
