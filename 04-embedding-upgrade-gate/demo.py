"""Break search silently, detect it, then gate an upgrade:
uv run python 04-embedding-upgrade-gate/demo.py"""

import copy
import tempfile
from pathlib import Path
from statistics import mean

from embedders import Nomic, WordHash
from gate import compare, hits, migrate
from index import Index, current, switch

from raglab.corpus import load_docs, load_questions, sections


def main() -> None:
    chunks, questions = sections(load_docs()), load_questions()
    texts = [c.text for c in chunks]
    nomic = Nomic()
    index = Index(texts, nomic)
    before = hits(index, nomic, chunks, questions)

    print("1. Changes that raise no error\n")
    half = copy.deepcopy(index)
    half.backfill(slice(0, len(texts) // 2), texts, WordHash())
    cases = [
        ("nothing changed", index, nomic),
        ("client lost the query prefix", index, Nomic(query_prefix="")),
        ("client uses another model, also 768 numbers", index, WordHash()),
        ("server swapped the model, same name", index, WordHash(claims=nomic.settings)),
        ("re-indexing job stopped half way", half, nomic),
    ]
    for name, used, embedder in cases:
        found = hits(used, embedder, chunks, questions)
        by_type = "  ".join(f"{r.kind} {r.new:.2f}" for r in compare(before, found, questions))
        print(f"{name}: recall@5 {mean(found):.2f}  ({by_type})")
        for problem in used.check(embedder) or ["check passed"]:
            print(f"    {problem}")

    print("\n2. Upgrades, built next to the old index and compared question by question")
    with tempfile.TemporaryDirectory() as folder:
        alias = Path(folder) / "alias.json"
        switch(alias, "nomic-768")
        for name, embedder in {
            "word-hash": WordHash(),
            "nomic-256": Nomic(dims=256),
            "nomic-512": Nomic(dims=512),
        }.items():
            candidate = Index(texts, embedder)
            rows = compare(before, hits(candidate, embedder, chunks, questions), questions)
            print(f"\n{name}, {candidate.vectors.shape[1]} numbers per vector")
            for r in rows:
                print(
                    f"    {r.kind:<11}{r.old:.2f} -> {r.new:.2f}   lost {r.lost:>2}, "
                    f"gained {r.gained:>2}   {'ok' if r.passed else 'WORSE'}"
                )
            done = migrate(alias, name, rows)
            print(f"    {'switched' if done else 'refused'}, searches go to {current(alias)}")


if __name__ == "__main__":
    main()
