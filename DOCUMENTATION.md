# Who Knew? documentation

## The problem

Every company has a chain of reports. An engineer writes a sentence, a manager summarises it, a director summarises that. Each person has a reason to make it a little calmer. The person at the top decides using the last version.

The clearest record of this is the [Rogers Commission report](https://www.nasa.gov/history/rogersrep/v1ch5.htm) on the Challenger accident. It says those who made the launch decision "were unaware of the initial written recommendation of the contractor advising against the launch at temperatures below 53 degrees Fahrenheit".

## How it works

1. **Read.** `parse` splits one file into levels. `sources.load` reads a folder with Slack, Jira, emails and reports into dated messages, and gives each person the level from `levels.txt`.
2. **Find warnings.** `warnings_in` keeps a sentence if it names a serious consequence, tells someone to stop or fix something, or gives a number with a mild risk word. Good news and finished fixes are skipped.
3. **Find the subject in every level above.** A sentence is about the same thing if it shares enough of the warning's rarer words, shares two topic words, or has a similar meaning (similarity of at least 0.33).
4. **Measure.** `measure` gives severity, urgency, certainty and action for the warning and for the sentences that match it.
5. **Compare.** What dropped is what was lost.
6. **Ask.** One question, about the first level that didn't pass the warning on whole.

### Softened, or only said differently?

The first version accused a manager whenever it failed to find the danger in the report. Often the danger was there in words it didn't know. Now `SOFTENED` needs evidence that the report plays the warning down: a mild word ("issue"), a hedge ("some", "might"), or a tone closer to "a small inconsistency was noted" than to "people could be killed". Tone is measured by comparing the sentence with eleven fixed example sentences. Without such evidence the verdict is `UNSURE`.

`UNSURE` also covers the opposite case. If the program doesn't recognise what makes a warning serious, it has nothing to look for, and must not report that nothing was lost.

### Fixed, or only said to be fixed?

`says_fixed` accepts "was replaced" and rejects "will be fixed" and "until it is fixed". The fix then has to come from someone at the level of the person who raised the warning, or below. These don't count:

- a manager's "resolved", without a record from closer to the work: `SAID FIXED`
- a ticket closed as "Won't Do" or "Duplicate": closed without a fix
- a ticket closed as "Done" by someone further from the work: a question for the person who raised it
- a fix for something else in the same thread

If the warning is raised again after the fix, it is open again.

### One subject across many places

A Slack thread that names exactly one ticket is treated as the same conversation as that ticket. Elsewhere a line belongs to a warning if it names the ticket or is clearly about the same subject. This test is stricter than step 3, because a wrong link could hide a second warning behind the first.

## The files

| File | What it does |
|---|---|
| `whoknew/text.py` | Word lists and sentence reading |
| `whoknew/measure.py` | The four measures |
| `whoknew/meaning.py` | Tokenizer and the local MiniLM model |
| `whoknew/trace.py` | `parse`, `warnings_in`, `compare`, `trace`: one chain of reports |
| `whoknew/sources.py` | Readers for Slack, Jira, email and reports |
| `whoknew/lineage.py` | `follow`: one trail per warning across all sources |
| `whoknew/facts.py` | `kept`: is this fact still in the summary? |
| `whoknew/relay.py` | Lets an AI summarise a report repeatedly and follows the warnings |
| `whoknew/web.py`, `whoknew/__main__.py` | The browser page and the command line, with `--json` |
| `evals/cases.py`, `evals/fresh2.py` to `fresh5.py`, `evals/run.py` | My labelled cases and scoring. The commit history shows that each set came before the change it tested |
| `evals/ai_summaries.py` | The benchmark on FineSurE's labels |
| `evals/unseen.py` | The frozen test on UniSumEval |
| `evals/chains.py`, `evals/chains.json` | Ten levels of AI-written reports, and everything the models wrote |
| `evaluation/v1/` | The sealed guide, plan, cases and answers of every method |
| `evals/freeze.py`, `evals/nli.py` | How those files were made |
| `evals/study.py`, `evaluation/results/v1.json` | The draw of five, both analyses and every published number. See [REPORT.md](REPORT.md) |
| `docs/label.html` | Blind labelling for other people |
| `evals/evaluate.py`, `evals/agreement.py` | Scoring against people, with agreement measures and intervals |
| `experiments/evidence_checks/` | The final experiment: sealed plan, code, every raw answer, report. The program doesn't use it |
| `build_docs.py` | Copies the engine into `docs/`. A test fails if the copy is out of date |

## Use it from Python

```python
from whoknew import Layer, meaning, trace

found = trace([
    Layer("Engineer", "Do not ship the release: it leaks session tokens."),
    Layer("Director", "The release is approved."),
], meaning.load())
print(found[0].died.verdict, found[0].question)
```

Without `meaning.load()` it matches words only, which is faster and much worse at reworded text.

## Design decisions

- **Rules decide, the model only compares.** A verdict that may reflect on a person must be explainable. The model answers "is this about the same thing?" and "does this sound serious or minor?". Rules give the verdict and the reasons.
- **Accuse only on evidence.** Not recognising something is the program's failure, not the manager's.
- **The original sentence is always shown.** The reader can disagree with the program in a second.
- **The output is a question.** The program can't see phone calls or fixes, so it doesn't claim anyone hid anything.
- **It runs locally.** These are the most sensitive documents a company has.

## The Challenger chain

Everything in `examples/challenger.md` is copied from the report. Differences to know about:

- The engineer's text is two excerpts from the memo of 31 July 1985, as quoted in [chapter VI](https://www.nasa.gov/history/rogersrep/v1ch6.htm). It went to his own vice president, not to NASA.
- The charts and the fax were transcribed from images in chapter V. I used the lines of the charts that carry the concern, not all of them.
- The program manager's layer is testimony about a phone call, not a document. It starts mid-sentence in the original, after "I informed Mr. Aldrich that".
- The top layer on the page is one spoken answer. It isn't part of the program's input.
- The report describes long discussions between these documents. The program sees only the text.

## Limits

See "Where it fails" in the README. Also: the test cases are short and mine, one long real chain is not proof, and the 0.33 threshold was chosen on those cases.

## What I tried that didn't help

Comparing texts word by word with the model's word vectors was barely better than counting shared words on the FineSurE development half (75% correct against 74%). It would also have made the page slower. I left it out.

## The final experiment

After the [independent evaluation](REPORT.md) one idea was left: let a language model give the verdict, and let fixed checks question it. I tested it with small open models on an ordinary processor. It didn't help, and a larger local model alone did better. The code is in [`experiments/evidence_checks`](experiments/evidence_checks), apart from the program, which doesn't use it. Start with [one page](experiments/evidence_checks/SUMMARY.md) or [the diagrams of both designs](experiments/evidence_checks/ARCHITECTURE.md).

| | Status |
|---|---|
| Following warnings through reports, Slack, Jira and email, in Python and in the browser | Works, tested on small files that I made |
| Verdicts by rules | Work, but matched independent people on only 20 of 38 cases |
| A language model with evidence checks | Experiment only. It made two small models worse |
| Claude or GPT with evidence checks | Never tested |
| Use on a company's real reports | Never tested |

**Development ends here.** The program stays as published. If you need the best verdict on a pair of texts, ask a strong language model with [the guide](evaluation/v1/GUIDE.md).
