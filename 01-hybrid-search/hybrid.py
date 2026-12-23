"""Four ways to rank the same sections: BM25, vectors, rank fusion, and a small router."""

from __future__ import annotations

import re

from raglab.corpus import Chunk, load_docs, load_questions, sections
from raglab.embed import VectorCache
from raglab.metrics import first_hit
from raglab.search import BM25, fuse, top

DEPTH = 50  # how many results each retriever hands to the fusion step

# A word that mixes letters with digits, or joins parts with a dot or underscore: LDG-4102,
# 3.7.1, replay.max_inflight. Plain words, plain numbers and hyphenated words do not match.
IDENTIFIER = re.compile(
    r"\b(?=[\w.-]*[A-Za-z])(?=[\w.-]*\d)[A-Za-z0-9]+(?:[-._][A-Za-z0-9]+)+\b"
    r"|\b[A-Za-z]+(?:[._][A-Za-z0-9_]+)+\b"
    r"|\b\d+\.\d+\.\d+\b"
)


class Retriever:
    def __init__(self, chunks: list[Chunk], vectors: VectorCache):
        self.chunks = chunks
        self.vectors = vectors
        self.matrix = vectors.docs([c.text for c in chunks])
        self.keyword_index = BM25([c.text for c in chunks])

    def bm25(self, query: str, k: int = DEPTH) -> list[int]:
        return self.keyword_index.search(query, k)

    def vector(self, query: str, k: int = DEPTH) -> list[int]:
        return top(self.matrix @ self.vectors.queries([query])[0], k)

    def rrf(self, query: str, k: int = DEPTH) -> list[int]:
        return fuse([self.bm25(query), self.vector(query)], k)

    def routed(self, query: str, k: int = DEPTH) -> list[int]:
        """Keyword search if the query names something exactly, vector search if it does not."""
        named = any(self.known(m.group()) for m in IDENTIFIER.finditer(query))
        return self.bm25(query, k) if named else self.vector(query, k)

    def known(self, identifier: str) -> bool:
        return identifier.lower() in self.keyword_index.postings


METHODS = ("bm25", "vector", "rrf", "routed")


def load() -> tuple[Retriever, list[dict]]:
    chunks = sections(load_docs())
    return Retriever(chunks, VectorCache("data/sections-768.npz")), load_questions()


def ranks(retriever: Retriever, method: str, questions: list[dict]) -> list[int | None]:
    """For each question, the rank of the first section that holds the whole answer."""
    found = []
    for q in questions:
        order = getattr(retriever, method)(q["question"])
        found.append(first_hit([retriever.chunks[i].covers(q) for i in order]))
    return found
