"""Real AI summaries, labelled by people who have nothing to do with this project.

    git clone https://github.com/DISL-Lab/FineSurE-ACL24
    python -m evals.ai_summaries FineSurE-ACL24

100 news articles, 25 AI systems, and for each summary three or four people marked which key facts it kept (REALSumm, released with
key-fact labels by Song et al., ACL 2024). Articles are split in two by a hash of their id: rules were chosen on one half, and only the
other half is reported unless you add --development.
"""
import ast
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

from evals.agreement import alpha
from whoknew import meaning
from whoknew.facts import kept
from whoknew.text import level
from whoknew.trace import about


def read(file: Path) -> list[dict]:
    text = file.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return [json.loads(line) for line in text.splitlines() if line.strip()]


def plain(x):
    return ast.literal_eval(x) if isinstance(x, str) else x


def held_out(doc: str) -> bool:
    return int(hashlib.sha256(doc.encode()).hexdigest(), 16) % 2 == 1


def load(folder: Path, test: bool):
    data = folder / "dataset/realsumm"
    facts = {r["doc_id"]: r["key_facts"] for r in read(data / "human-keyfact-list.json")}
    for r in read(data / "realsumm-data.json"):
        votes = [a["key_fact_labels"] for a in plain(r["raw_annotations"]).values()]
        if held_out(r["doc_id"]) == test and all(len(v) == len(facts[r["doc_id"]]) for v in votes):
            for i, fact in enumerate(facts[r["doc_id"]]):
                yield r["doc_id"], r["model"], fact, plain(r["sentences"]), [v[i] for v in votes]


def rate(pairs) -> str:
    """Facts kept noticed / facts dropped noticed / all correct."""
    pairs = list(pairs)
    yes, no = [p for p, y in pairs if y], [p for p, y in pairs if not y]
    return f"kept facts recognised {sum(yes) / len(yes):.0%}, dropped facts noticed {1 - sum(no) / len(no):.0%}, correct {sum(p == y for p, y in pairs) / len(pairs):.0%}"


def main():
    rows = list(load(Path(sys.argv[1]), "--development" not in sys.argv))
    alike = meaning.load()
    truth = [2 * sum(v) > len(v) for *_, v in rows]
    print(f"{len(rows)} judgements, {len({r[0] for r in rows})} articles, {len({r[1] for r in rows})} AI systems\n")
    print(f"The labellers agree with each other: Krippendorff's alpha {alpha([list(map(str, map(int, v))) for *_, v in rows]):.2f}\n")
    print("Was the fact kept? Compared with the majority of the labellers:")
    print("  one labeller       ", rate((v[i], 2 * sum(rest) > len(rest)) for *_, v in rows for i in range(len(v))
                                         if 2 * sum(rest := v[:i] + v[i + 1:]) != len(rest)))
    print("  this program       ", rate(zip((kept(f, s, alike) for _, _, f, s, _ in rows), truth)))
    print("  version 0.1's rule ", rate(zip((bool(about(f, s, alike=alike)) for _, _, f, s, _ in rows), truth)))

    print("\nWhat the AI systems kept, by the labellers' own votes:")
    by_doc = defaultdict(lambda: {True: [], False: []})
    for (doc, _, fact, _, _), y in zip(rows, truth):
        by_doc[doc][level(fact) >= 2].append(y)

    def share(docs, bad):
        votes = [y for d in docs for y in by_doc[d][bad]]
        return sum(votes) / len(votes) if votes else 0.0

    docs, rng = sorted(by_doc), random.Random(0)
    gaps = sorted(share(s, True) - share(s, False) for s in ([rng.choice(docs) for _ in docs] for _ in range(2000)))
    n = len({f for _, _, f, _, _ in rows if level(f) >= 2})
    print(f"  facts about serious harm ({n} different facts): {share(docs, True):.0%} kept")
    print(f"  all other facts: {share(docs, False):.0%} kept")
    print(f"  difference: {share(docs, True) - share(docs, False):+.0%}, 95% interval {gaps[50]:+.0%} to {gaps[1949]:+.0%}")
    models = defaultdict(list)
    for (_, model, *_), y in zip(rows, truth):
        models[model].append(y)
    ranked = sorted((sum(v) / len(v), m) for m, v in models.items())
    print(f"  the best system kept {ranked[-1][0]:.0%} of facts ({ranked[-1][1]}), the worst {ranked[0][0]:.0%} ({ranked[0][1]})")


if __name__ == "__main__":
    main()
