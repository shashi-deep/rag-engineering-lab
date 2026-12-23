"""Compare two indexes on the same questions and decide whether the new one may take over."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from index import Index, switch

from raglab.corpus import Chunk

MAX_DROP = 0.05  # largest loss in recall@5 accepted for any one question type


@dataclass
class Row:
    kind: str
    questions: int
    old: float
    new: float
    lost: int  # answered before, not answered now
    gained: int

    @property
    def passed(self) -> bool:
        # A drop of exactly MAX_DROP passes. In floats, 35/60 - 32/60 is slightly more than 0.05.
        return self.old - self.new <= MAX_DROP + 1e-9


def hits(index: Index, embedder, chunks: list[Chunk], questions: list[dict]) -> list[bool]:
    vectors = embedder.queries([q["question"] for q in questions])
    return [
        any(chunks[i].covers(q) for i in index.search(v, 5))
        for q, v in zip(questions, vectors, strict=True)
    ]


def compare(old_hits: list[bool], new_hits: list[bool], questions: list[dict]) -> list[Row]:
    rows = []
    for kind in dict.fromkeys(q["type"] for q in questions):
        pairs = [
            (a, b)
            for a, b, q in zip(old_hits, new_hits, questions, strict=True)
            if q["type"] == kind
        ]
        rows.append(
            Row(
                kind,
                len(pairs),
                sum(a for a, _ in pairs) / len(pairs),
                sum(b for _, b in pairs) / len(pairs),
                sum(a and not b for a, b in pairs),
                sum(b and not a for a, b in pairs),
            )
        )
    return rows


def migrate(alias: Path, name: str, rows: list[Row]) -> bool:
    """Switch only if every question type passed. The old index stays in place either way."""
    if not all(row.passed for row in rows):
        return False
    switch(alias, name)
    return True
