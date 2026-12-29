# Who Knew?

**Somebody usually knew. This finds the layer where the warning died.**

Give it what each level of an organisation wrote about the same work, from the person closest to it up to the top. It follows every warning upward and says what each layer did to it: passed it on, softened it, reversed it, or dropped it. Then it gives the person at the top one question to ask.

**[Take the top chair on the night before Challenger](https://alaine-joseph.github.io/who-knew/)**, using the documents in the official record. Then see [Columbia and the Boeing 737 MAX](CASE-STUDIES.md), and try it on your own reports. Nothing you paste leaves your browser.

```
"O-ring temp must be ≥ 53 °F at launch"
  Thiokol engineers' charts for NASA
  ✕ REVERSED  Thiokol management's fax to NASA  lost: the objection
  ○ SILENT    What NASA's program manager was told  lost: everything
  ASK: ... The next report up says go ahead. What changed, and does the person who raised it agree?
```

## Why this problem

People soften bad news for their boss. Do that four times and "this will fail" arrives as "on track". Status dashboards don't help, because the status is what got softened. The original sentence is usually still sitting in a document nobody at the top has read.

## Run it

```bash
git clone https://github.com/alaine-joseph/who-knew && cd who-knew
pip install -e ".[dev]"
python -m whoknew examples/challenger.md
```

A chain is one text file, bottom layer first, with a `## Name` heading for each layer. The command exits with 1 if a warning didn't reach the top whole. The model is in the repository, so it runs offline.

## Does it work?

I wrote every test case myself, as pairs of a warning and the report above it. They are small sets. Run them with `python -m evals.run`.

| Test set | Exact verdict | Damaged warnings caught | Same, by keyword check | False alarms |
|---|---|---|---|---|
| Same vocabulary | 36/36 | 27/27 | 19/27 | 0/9 |
| Same vocabulary, report also mentions an unrelated problem | 36/36 | 27/27 | 0/27 | 0/9 |
| Reworded (used during development) | 7/16 | 8/8 | 8/8 | 2/8 |
| Reworded (fresh) | 19/24 | 16/16 | 16/16 | 3/8 |
| Reworded (fresh), report also mentions an unrelated problem | 19/24 | 16/16 | 0/16 | 3/8 |

- **First try on the fresh reworded set** was 19/24 exact, 14/16 caught and 2/8 false alarms. I then fixed an error it exposed, so the current numbers for that set are no longer a clean held-out result.
- **The keyword check** flags a report that contains no risk word at all. On one-line reports it does as well as my engine at reworded warnings. It stops working as soon as the report mentions any other problem, which real reports do.
- **The first version matched words only** and scored 0/16 on reworded warnings. That is why there is a language model in it.

## Where it fails

- **It accuses too easily when a manager rewords a warning.** That is the false alarm column, and the most important weakness.
- It compares text. A warning handled by phone looks the same as one that was dropped.
- It doesn't know whether a warning was right.
- English only, and it relies on a list of words for how serious something sounds.

So use it to decide what to ask, never to decide who to blame.

## Has this been done before?

I looked before building. There are tools that compare project status with live metrics, tools that check what AI agents claim, and recent research on instructions getting lost between AI agents. I didn't find one that follows a single warning through layers of reports and names the layer where it was lost. If you know of one, please open an issue.

More detail: [DOCUMENTATION.md](DOCUMENTATION.md)

The model in `docs/model` is [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), Apache 2.0. The rest is MIT.
