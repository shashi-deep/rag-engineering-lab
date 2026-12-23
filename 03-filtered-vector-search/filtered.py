"""Nearest rows that also match a filter: the version that loses rows, and four ways around it."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from hnsw import HNSW

EF_SEARCH = 40  # pgvector's default for hnsw.ef_search
WANTED = 10


@dataclass
class Table:
    """Synthetic rows: vectors in clusters, plus labels to filter on."""

    vectors: np.ndarray
    labels: dict[str, np.ndarray]  # filter name -> True for the rows that match
    queries: np.ndarray


def make_table(rows: int, dims: int = 32, clusters: int = 50, queries: int = 50, seed: int = 1):
    rng = np.random.default_rng(seed)
    centres = rng.normal(size=(clusters, dims))
    member = rng.integers(0, clusters, rows)
    vectors = (centres[member] + 0.6 * rng.normal(size=(rows, dims))).astype("float32")
    # Every query comes from clusters 1 and up, so the rows of cluster 0 are far from all of them.
    around = centres[rng.integers(1, clusters, queries)]
    labels = {f"{share:.1%} of rows": rng.random(rows) < share for share in (0.5, 0.1, 0.01)}
    labels["far cluster"] = (member == 0) & (rng.random(rows) < 0.5)
    return Table(vectors, labels, (around + 0.6 * rng.normal(size=around.shape)).astype("float32"))


def exact(table: Table, allowed: np.ndarray, query: np.ndarray, k: int = WANTED) -> list[int]:
    """Filter first, then measure every row that is left. Always right."""
    rows = np.flatnonzero(allowed)
    gap = ((table.vectors[rows] - query) ** 2).sum(1)
    return rows[np.argsort(gap, kind="stable")[:k]].tolist()


def filter_after(index: HNSW, allowed, query, ef: int = EF_SEARCH, k: int = WANTED) -> list[int]:
    """The problem: the index returns `ef` rows and the filter is applied to those only."""
    found = next(index.batches(query, ef))
    return [n for _, n in found if allowed[n]][:k]


def iterative(
    index: HNSW, allowed, query, ef: int = EF_SEARCH, k: int = WANTED, max_rows: int = 20_000
) -> list[int]:
    """Ask the index for more until `k` rows pass the filter or `max_rows` have been seen.

    Rows that come back nearer than one already returned are dropped, so the order stays strict.
    """
    kept, seen, last = [], 0, -1.0
    for batch in index.batches(query, ef):
        for distance, node in batch:
            if distance < last:
                continue
            last = distance
            if allowed[node]:
                kept.append(node)
                if len(kept) == k:
                    return kept
        seen += len(batch)
        if seen >= max_rows:
            break
    return kept


class PartialIndex:
    """One index per filter value, holding only the rows that match."""

    def __init__(self, table: Table, allowed: np.ndarray):
        self.rows = np.flatnonzero(allowed)
        self.index = HNSW(table.vectors[self.rows])

    def search(self, query: np.ndarray, ef: int = EF_SEARCH, k: int = WANTED) -> list[int]:
        return [int(self.rows[n]) for _, n in next(self.index.batches(query, ef))][:k]


def overlap(found: list[int], truth: list[int]) -> float:
    return len(set(found) & set(truth)) / len(truth)
