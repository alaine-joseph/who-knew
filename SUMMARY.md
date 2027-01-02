# Who Knew? in one page

**Question.** Somebody warned. Did the warning survive in the report one level up, or was it softened, reversed or dropped?

**What I built.** A Python tool that reads reports, Slack, Jira and email, follows each warning upward and explains every verdict. It runs offline and in the browser.

**How I tested it.** I sealed the cases, the predictions of nine methods, the scoring code and the success criteria before anybody answered. Then ten people labelled 40 cases without seeing any predictions. Five of them, drawn by a fixed rule, decide the result. All ten are a separate check.

**What I found.**

| Main result, five people | Matched their consensus, 38 cases | On the 14 unseen cases |
|---|---|---|
| Who Knew? 0.2 | 20 (53%) | 9 |
| Who Knew? 0.1 | 20 (53%) | 8 |
| Claude Haiku, Sonnet, Opus with the same guide | 32, 36, 36 (84%, 95%, 95%) | 12, 13, 13 |

- My improved rules were **not better** than the old ones (0 points, 95% interval −17 to +17, p = 1.00).
- Language models and an off-the-shelf entailment model did **better** than my rules.
- My program never called a damaged warning fine (0 of 19), but it recognised only 7 of 19 healthy ones that were reworded. It said "unsure" on 24% of cases.
- People agreed only moderately (α 0.55), so all of this is tentative.

**What I take from it.** My own tests had looked better: 20 of 30 against 15 of 30. Independent people and stronger comparisons changed the conclusion. I would now use a language model for the verdict, or an entailment model where data can't leave the company, and test the tracing across sources next.

**Limits.** Forty short, invented cases that I wrote with Claude's help, 26 of them used in development. Three of the methods are Claude models. The stopping rule changed twice before scoring. [Full report](REPORT.md)

## For a CV

> Built a tool that traces how warnings get lost between reporting levels, and compared nine methods with independent human labels in a sealed evaluation (ten annotators, five of them in the primary analysis). Published the negative result: language models matched the human consensus on 84–95% of cases, my rules on 53%.
