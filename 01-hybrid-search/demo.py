"""Compare the four methods:   uv run python 01-hybrid-search/demo.py"""

from statistics import mean

from hybrid import METHODS, load, ranks

from raglab.metrics import interval, recall_at, reciprocal

EXAMPLES = ["LDG-4120", "How quickly must we wipe someone who invokes their right to be forgotten?"]


def heading(chunk) -> str:
    title, _, body = chunk.text.partition("\n\n")
    return f"{title} > {body.split(chr(10), 1)[0].lstrip('# ')}"[:58]


def main() -> None:
    retriever, questions = load()
    print(f"{len(retriever.chunks)} sections, {len(questions)} questions\n")
    for query in EXAMPLES:
        print(f"query: {query}")
        answer = next(q for q in questions if q["question"] == query)
        for method in ("bm25", "vector"):
            print(f"  {method}")
            for rank, i in enumerate(getattr(retriever, method)(query, 3), 1):
                chunk = retriever.chunks[i]
                mark = "  <- answer" if chunk.covers(answer) else ""
                print(f"    {rank}. {heading(chunk)}{mark}")
        print()

    print(f"{'type':<12}{'n':>4}  {'method':<8}{'recall@1':>9}{'recall@5':>9}", end="")
    print(f"{'95% interval':>15}{'MRR':>7}")
    for kind in ("identifier", "paraphrase", "mixed", "all"):
        group = [q for q in questions if kind in (q["type"], "all")]
        for method in METHODS:
            found = ranks(retriever, method, group)
            at5 = [recall_at(r, 5) for r in found]
            low, high = interval(at5)
            at1 = mean(recall_at(r, 1) for r in found)
            mrr = mean(reciprocal(r) for r in found)
            print(f"{kind:<12}{len(group):>4}  {method:<8}{at1:>9.2f}{mean(at5):>9.2f}", end="")
            print(f"{f'{low:.2f} to {high:.2f}':>15}{mrr:>7.2f}")
        print()


if __name__ == "__main__":
    main()
