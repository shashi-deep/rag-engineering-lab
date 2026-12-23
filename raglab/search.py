"""BM25, exact vector search and reciprocal rank fusion."""

from __future__ import annotations

import math
import re
from collections import Counter

import numpy as np

# An identifier such as LDG-4102 or replay.max_inflight stays one token, and its parts are added,
# so that a search for "ledger" still finds ledger.park_limit.
TOKEN = re.compile(r"[a-z0-9]+(?:[-._][a-z0-9]+)*")
PART = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    tokens = []
    for word in TOKEN.findall(text.lower()):
        tokens.append(word)
        parts = PART.findall(word)
        if len(parts) > 1:
            tokens += parts
    return tokens


class BM25:
    """Okapi BM25 with the usual defaults. Nothing here was tuned on the questions."""

    def __init__(self, texts: list[str], k1: float = 1.2, b: float = 0.75):
        counts = [Counter(tokenize(t)) for t in texts]
        lengths = np.array([sum(c.values()) for c in counts], "float32")
        norm = k1 * (1 - b + b * lengths / lengths.mean())
        self.size = len(texts)
        self.postings: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        where: dict[str, list[tuple[int, int]]] = {}
        for i, count in enumerate(counts):
            for token, n in count.items():
                where.setdefault(token, []).append((i, n))
        for token, hits in where.items():
            ids = np.array([i for i, _ in hits])
            tf = np.array([n for _, n in hits], "float32")
            idf = math.log(1 + (self.size - len(hits) + 0.5) / (len(hits) + 0.5))
            self.postings[token] = (ids, idf * tf * (k1 + 1) / (tf + norm[ids]))

    def scores(self, query: str) -> np.ndarray:
        total = np.zeros(self.size, "float32")
        for token in tokenize(query):
            if token in self.postings:
                ids, weights = self.postings[token]
                total[ids] += weights
        return total

    def search(self, query: str, k: int) -> list[int]:
        return top(self.scores(query), k, floor=0.0)


def top(scores: np.ndarray, k: int, floor: float = -np.inf) -> list[int]:
    """Best k positions, ties broken by position so that results are the same everywhere."""
    order = np.argsort(-scores, kind="stable")[:k]
    return [int(i) for i in order if scores[i] > floor]


def fuse(rankings: list[list[int]], k: int, constant: int = 60) -> list[int]:
    """Reciprocal rank fusion: Cormack, Clarke and Buettcher, SIGIR 2009, with their constant."""
    score: dict[int, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, 1):
            score[item] = score.get(item, 0.0) + 1 / (constant + rank)
    return sorted(score, key=lambda item: (-score[item], item))[:k]
