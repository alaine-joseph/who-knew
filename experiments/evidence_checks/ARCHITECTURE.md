# How the original and the hybrid work

**Result: the hybrid did worse, see the [report](REPORT.md). It was never built into the program.**

Both answer the same question: **a warning went up one level. Is it still in the report, or was it softened, reversed or dropped?**

## The original: rules decide

This is Who Knew? 0.2, as published and evaluated. Nothing in this experiment changed it.

```mermaid
flowchart TD
    A[Warning and the report above it] --> B[Find the sentences about the same subject]
    M[(Small sentence-vector model)] -.-> B
    B -->|none| S[SILENT]
    B -->|some| C[Measure severity, urgency, certainty and action<br>with word lists, in the warning and in the report]
    C --> D[Compare: what dropped?]
    D --> E{Evidence that the report<br>plays it down?}
    E -->|all still there| I[INTACT]
    E -->|yes| F[SOFTENED, REVERSED or SAID FIXED]
    E -->|can't tell| U[UNSURE]
```

- **Strength:** every verdict comes with its reason, it runs in the browser, and the same input always gives the same output.
- **Weakness:** a word list doesn't know most ways of saying something. In the independent evaluation it recognised only 7 of 19 healthy warnings.

## The hybrid: a model decides, rules object

This exists only in this experiment.

```mermaid
flowchart TD
    A[Warning and report] --> P[Local language model<br>quotes the report, gives a reason, then a verdict]
    P --> F[First answer]
    F --> K{Fixed checks.<br>Any objection?}
    A --> K
    K -->|no| OK[First answer stands]
    K -->|yes| R[Same model sees its answer and the objections,<br>and answers again]
    R --> Q{Are the quoted words<br>really in the report?}
    Q -->|yes, or SILENT| N[Second answer stands]
    Q -->|no| H[UNSURE: a person decides]
```

Three groups of checks, each removed once in the ablations:

| Group | Objects, for example, when |
|---|---|
| Facts | The quote isn't in the report. An amount is gone. The model says SILENT, but a sentence has the same subject. "Resolved" without saying what was done |
| Severity | The model says INTACT, but the danger words are gone or a word like "minor" appears |
| Action | The model says INTACT, but the deadline or the instruction is gone |

## What each comparison isolates

```mermaid
flowchart LR
    F[Same stored first answer] --> O[once<br>keep it]
    F --> T[twice<br>always ask again, neutrally]
    F --> B[twice, same budget<br>ask again as often as the checks did,<br>where the model was least sure]
    F --> C[checked<br>ask again where the checks object,<br>and say why]
```

- `checked` against `once`: does the whole idea do anything?
- `checked` against `twice`: does it do more than asking again every time?
- `checked` against `twice, same budget`: **do the checks know better than the model itself where to look?** This is the strictest question, because both use the same number of calls.

## Design decisions and their price

| Decision | Why | Price |
|---|---|---|
| Checks object, but never decide | The old rules were often wrong about reworded warnings. An objection can be answered, a verdict can't | It depends on the model listening |
| The model writes its quote first and its verdict last | A small model without hidden reasoning can only use what it has already written | 40 to 60 more tokens per answer |
| The answer format is enforced | No unreadable answers | A format can also steer a model. That happened once in development, see the protocol |
| All systems share one first answer | Differences come only from the second step | None |
| A wrong quote after an objection means UNSURE | An invented quote is no evidence | Fewer answers |
| Small local models | No cost, no data leaves the computer, and anyone can repeat it | Results don't carry over to large models |
