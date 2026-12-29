"""The frozen test: summaries by newer AI systems, on nine kinds of text, that the rules had never seen.

    git clone https://github.com/DISL-Lab/UniSumEval-v1.0
    python -m evals.unseen UniSumEval-v1.0

UniSumEval (Lee et al., Findings of EMNLP 2024): 225 texts, 9 summarisers, and people's majority answer to "is this key fact in the summary?".
whoknew/facts.py was fixed before this data was opened. PROTOCOL.md says what is measured. The data is not copied into this repository.
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

from evals.ai_summaries import plain, rate
from whoknew import meaning
from whoknew.facts import kept, words
from whoknew.text import level
from whoknew.trace import about

WORDS_ONLY = 0.75  # baseline: this share of the fact's words is in the summary. The best value on FineSurE's development half


def by_words(fact: str, summary: list[str]) -> bool:
    return bool(words(fact)) and len(words(fact) & set().union(*map(words, summary))) / len(words(fact)) >= WORDS_ONLY


def load(folder: Path):
    """Text, kind of text, AI system, fact, summary, was it kept?"""
    for line in (folder / "data/unisumeval_keyfact.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        facts, labels, summary = plain(r["keyfact"]), plain(r["keyfact_label"]), plain(r["sentences"])
        if facts and labels and summary and len(facts) == len(labels):
            for fact, label in zip(facts, labels):
                if label in (0, 1):
                    yield r["doc_id"], r["domain"], r["model"], fact, summary, bool(label)


def interval(docs: dict, value) -> tuple[float, float]:
    """95% interval. Whole texts are drawn, because judgements about one text are not independent."""
    names, rng = sorted(docs), random.Random(0)
    found = sorted(value([docs[rng.choice(names)] for _ in names]) for _ in range(2000))
    return found[50], found[1949]


def gap(docs: list) -> float:
    votes = {bad: [y for d in docs for y in d[bad]] for bad in (True, False)}
    return sum(votes[True]) / max(1, len(votes[True])) - sum(votes[False]) / max(1, len(votes[False]))


def main():
    rows, alike = list(load(Path(sys.argv[1]))), meaning.load()
    truth = [r[-1] for r in rows]
    mine = [kept(f, s, alike) for *_, f, s, _ in rows]
    print(f"{len(rows)} judgements, {len({r[0] for r in rows})} texts, {len({r[2] for r in rows})} AI systems, {sum(truth) / len(truth):.0%} of facts kept\n")
    print("  this program       ", rate(zip(mine, truth)))
    print("  words only         ", rate(zip((by_words(f, s) for *_, f, s, _ in rows), truth)))
    print("  version 0.1's rule ", rate(zip((bool(about(f, s, alike=alike)) for *_, f, s, _ in rows), truth)))
    docs = defaultdict(list)
    for r, p in zip(rows, mine):
        docs[r[0]].append(p == r[-1])
    low, high = interval(docs, lambda ds: sum(map(sum, ds)) / sum(map(len, ds)))
    print(f"  95% interval for this program's share correct: {low:.0%} to {high:.0%}")
    for title, column in (("kind of text", 1), ("AI system", 2)):
        print(f"\nBy {title}:")
        for name in sorted({r[column] for r in rows}):
            print(f"  {name:<28}", rate((p, r[-1]) for p, r in zip(mine, rows) if r[column] == name))

    print("\nDid bad news get special care? By the people's answers, not this program's:")
    split = defaultdict(lambda: {True: [], False: []})
    for doc, _, _, fact, _, y in rows:
        split[doc][level(fact) >= 2].append(y)
    for bad, name in ((True, "facts about serious harm"), (False, "all other facts")):
        votes = [y for d in split.values() for y in d[bad]]
        print(f"  {name}: {sum(votes) / len(votes):.0%} kept, {len(votes)} judgements, {sum(bool(d[bad]) for d in split.values())} texts")
    low, high = interval(split, gap)
    print(f"  difference: {gap(list(split.values())):+.0%}, 95% interval {low:+.0%} to {high:+.0%}")


if __name__ == "__main__":
    main()
