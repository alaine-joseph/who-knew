# Who Knew? documentation

## The problem

Every company has a chain of reports. An engineer writes a sentence, a manager summarises it, a director summarises that. Each person has a reason to make it a little calmer. The person at the top decides using the last version.

The clearest record of this is the [Rogers Commission report](https://www.nasa.gov/history/rogersrep/v1ch5.htm) on the Challenger accident. It says those who made the launch decision "were unaware of the initial written recommendation of the contractor advising against the launch at temperatures below 53 degrees Fahrenheit".

## How it works

1. **Split.** `parse` turns the file into layers. `text.sentences` splits each into sentences or list items.
2. **Find warnings.** `warnings_in` keeps a sentence if it names a serious consequence, tells someone to stop or fix something, or gives a number with a mild risk word. Good news is skipped. A sentence starting with "The result" or "This" is joined to the one before it.
3. **Look for it in every layer above.** A sentence is about the same thing if it shares enough of the warning's rarer words, shares two topic words, or has a similar meaning (a sentence-vector similarity of at least 0.33). Risk words don't count as topic words, so one "risk" never matches another.
4. **Compare.** The matching sentences are checked for what the warning had.

| Verdict | Meaning |
|---|---|
| INTACT | Consequence, number, instruction and certainty all still there |
| SOFTENED | Same subject, but one or more of those is gone, and it says which |
| REVERSED | The warning said stop, and this layer says go |
| SILENT | Nothing in this layer is about it |

5. **Ask.** The warning died at the first layer after the last INTACT one. `question` turns that into one question.

## The files

| File | What it does |
|---|---|
| `whoknew/text.py` | Word lists and sentence reading: topics, seriousness, numbers, stop and go |
| `whoknew/meaning.py` | Tokenizer and the local MiniLM model |
| `whoknew/trace.py` | `Layer`, `parse`, `warnings_in`, `compare`, `trace` |
| `whoknew/web.py` | Entry points for the browser page |
| `whoknew/__main__.py` | Command line, with `--json` |
| `evals/cases.py`, `evals/run.py` | Labelled cases and scoring |
| `build_docs.py` | Copies the engine into `docs/`. A test fails if the copy is out of date |
| `docs/index.html` | The page. Python runs in the browser through Pyodide, the model through ONNX Runtime Web |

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

- **Rules decide, the model only matches.** A verdict that may reflect on a person must be explainable. The model answers one question, "is this about the same thing?", and rules give the reasons.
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

## What I would add next

1. Reports from real organisations, labelled by someone other than me.
2. A better check for reworded consequences, to bring false alarms down.
3. The same trace for chains of AI agents, where each one summarises the last.
