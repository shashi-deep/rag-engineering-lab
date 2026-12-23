"""Compare chunking strategies:   uv run python 02-chunking-benchmark/demo.py"""

from bench import run
from chunkers import STRATEGIES

from raglab.corpus import load_docs, load_questions
from raglab.embed import VectorCache

BUDGETS = (250, 500, 1000, 2000)


def main() -> None:
    docs, questions = load_docs(), load_questions()
    cache = VectorCache("data/chunks-256.npz", dims=256)
    results = [run(name, docs, questions, cache, BUDGETS) for name in STRATEGIES]

    print(f"{len(docs)} documents, {len(questions)} questions, vector search only\n")
    print("Same number of chunks (5): the usual comparison")
    print(f"{'strategy':<22}{'chunks':>7}{'tokens each':>13}{'answered':>10}{'tokens sent':>13}")
    for r in results:
        print(
            f"{r.name:<22}{r.chunks:>7}{r.mean_tokens:>13.0f}{r.recall_k:>10.2f}{r.tokens_k:>13.0f}"
        )

    print("\nSame number of tokens: the fair comparison")
    print(f"{'strategy':<22}" + "".join(f"{f'{b} tokens':>13}" for b in BUDGETS))
    for r in results:
        print(f"{r.name:<22}" + "".join(f"{r.recall_budget[b]:>13.2f}" for b in BUDGETS))

    print("\nBest 5 chunks, by question type")
    kinds = ("identifier", "paraphrase", "mixed")
    print(f"{'strategy':<22}" + "".join(f"{kind:>13}" for kind in kinds))
    for name in STRATEGIES:
        shares = [run(name, docs, load_questions(kind), cache).recall_k for kind in kinds]
        print(f"{name:<22}" + "".join(f"{share:>13.2f}" for share in shares))


if __name__ == "__main__":
    main()
