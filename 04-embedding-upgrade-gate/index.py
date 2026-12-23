"""A vector index that knows which embedder made it, and refuses to answer for another one."""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from pathlib import Path

import numpy as np
from embedders import Settings

from raglab.search import top

# Fixed texts that are embedded again whenever a process opens the index. They have nothing to do
# with the corpus. A few are enough: another model moves all of them.
CANARIES = [
    "The quick brown fox jumps over the lazy dog.",
    "Error 0x80070005 in module sample_name",
    "How do I change my delivery address?",
    "42",
    "Ein kurzer Satz auf Deutsch.",
]
MIN_COSINE = 0.999


class IndexMismatch(RuntimeError):
    pass


class Index:
    def __init__(self, texts: list[str], embedder):
        self.settings: Settings = embedder.settings
        self.vectors = embedder.docs(texts)
        self.made_by = np.array([self.settings.fingerprint] * len(texts))  # one stamp per row
        self.canaries = (embedder.docs(CANARIES), embedder.queries(CANARIES))

    def backfill(self, rows: slice, texts: list[str], embedder) -> None:
        """Replace some rows with vectors from another embedder, as a migration job would."""
        self.vectors[rows] = embedder.docs(texts[rows])
        self.made_by[rows] = embedder.settings.fingerprint

    def search(self, query_vector: np.ndarray, k: int) -> list[int]:
        return top(self.vectors @ query_vector, k)

    def check(self, embedder) -> list[str]:
        """Reasons not to use this embedder with this index. An empty list means go."""
        problems = []
        old, new = asdict(self.settings), asdict(embedder.settings)
        for name in old:
            if old[name] != new[name]:
                problems.append(f"setting {name}: index {old[name]!r}, client {new[name]!r}")

        strangers = int((self.made_by != self.settings.fingerprint).sum())
        if strangers:
            problems.append(f"{strangers} of {len(self.made_by)} rows come from another embedder")

        for side, stored, fresh in zip(
            ("document", "query"),
            self.canaries,
            (embedder.docs(CANARIES), embedder.queries(CANARIES)),
            strict=True,
        ):
            if stored.shape != fresh.shape:
                problems.append(f"{side} canaries: {stored.shape[1]} numbers, got {fresh.shape[1]}")
                continue
            cosine = float((stored * fresh).sum(1).min())
            if cosine < MIN_COSINE:
                problems.append(f"{side} canaries moved: lowest cosine {cosine:.3f}")
        return problems

    def open(self, embedder) -> Index:
        problems = self.check(embedder)
        if problems:
            raise IndexMismatch("; ".join(problems))
        return self


def switch(alias: Path, name: str) -> None:
    """Point the alias at another index in one step. Readers see the old name or the new one."""
    temp = alias.with_suffix(".tmp")
    temp.write_text(json.dumps({"current": name}), "utf-8")
    os.replace(temp, alias)


def current(alias: Path) -> str:
    return json.loads(alias.read_text("utf-8"))["current"]
