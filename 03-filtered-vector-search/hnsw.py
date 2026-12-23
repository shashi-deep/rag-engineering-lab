"""An HNSW index with an iterative scan, to measure what a filter does to its results.

The index follows Malkov and Yashunin, https://arxiv.org/abs/1603.09320. The iterative scan follows
the idea in pgvector: keep the candidates that the first search threw away and go on from them.
"""

from __future__ import annotations

import heapq
import math
import random
from collections.abc import Iterator

import numpy as np


class HNSW:
    def __init__(self, vectors: np.ndarray, m: int = 16, ef_construction: int = 64, seed: int = 0):
        self.vectors = vectors
        self.m = m
        self.ef_construction = ef_construction
        self.links: list[list[list[int]]] = []  # links[node][layer] -> neighbours
        self.entry = 0
        self.distances = 0  # how many distances were computed, as a cost that ignores hardware
        rng = random.Random(seed)
        for node in range(len(vectors)):
            self._insert(node, int(-math.log(1 - rng.random()) / math.log(m)))
        self.distances = 0

    def _measure(self, query: np.ndarray, nodes: list[int]) -> list[float]:
        self.distances += len(nodes)
        gap = self.vectors[nodes] - query
        return np.einsum("ij,ij->i", gap, gap).tolist()

    def _insert(self, node: int, level: int) -> None:
        self.links.append([[] for _ in range(level + 1)])
        if node == 0:
            return
        query = self.vectors[node]
        highest = len(self.links[self.entry]) - 1
        near = [(self._measure(query, [self.entry])[0], self.entry)]
        for layer in range(highest, level, -1):
            near = self._layer(query, near, 1, layer, {near[0][1]})
        for layer in range(min(level, highest), -1, -1):
            near = self._layer(query, near, self.ef_construction, layer, {n for _, n in near})
            for other in self._select(near, self.m):
                self.links[node][layer].append(other)
                self._link(other, node, layer)
        if level > highest:
            self.entry = node

    def _link(self, node: int, new: int, layer: int) -> None:
        links = self.links[node][layer]
        links.append(new)
        limit = self.m * 2 if layer == 0 else self.m
        if len(links) > limit:
            ranked = sorted(zip(self._measure(self.vectors[node], links), links, strict=True))
            self.links[node][layer] = self._select(ranked, limit)

    def _select(self, ranked: list[tuple[float, int]], limit: int) -> list[int]:
        """Keep a neighbour only if it is closer to the node than to a neighbour already kept."""
        kept: list[int] = []
        for distance, node in ranked:
            if len(kept) == limit:
                break
            if not kept or min(self._measure(self.vectors[node], kept)) > distance:
                kept.append(node)
        return kept

    def _layer(self, query, entries, ef, layer, visited, discarded=None) -> list[tuple[float, int]]:
        """Best-first search. Returns the `ef` nearest found, nearest first."""
        candidates = list(entries)
        heapq.heapify(candidates)
        best = [(-d, n) for d, n in entries]
        heapq.heapify(best)
        while candidates:
            distance, node = heapq.heappop(candidates)
            if len(best) >= ef and distance > -best[0][0]:
                break
            fresh = [n for n in self.links[node][layer] if n not in visited]
            if not fresh:
                continue
            visited.update(fresh)
            for distance, near in zip(self._measure(query, fresh), fresh, strict=True):
                dropped = (distance, near)
                if len(best) < ef or distance < -best[0][0]:
                    heapq.heappush(candidates, dropped)
                    heapq.heappush(best, (-distance, near))
                    if len(best) <= ef:
                        continue
                    distance, near = heapq.heappop(best)
                    dropped = (-distance, near)
                if discarded is not None:
                    heapq.heappush(discarded, dropped)
        return sorted((-d, n) for d, n in best)

    def batches(self, query: np.ndarray, ef: int) -> Iterator[list[tuple[float, int]]]:
        """The first batch is an ordinary search. Each further batch goes on where it stopped."""
        near = [(self._measure(query, [self.entry])[0], self.entry)]
        for layer in range(len(self.links[self.entry]) - 1, 0, -1):
            near = self._layer(query, near, 1, layer, {near[0][1]})
        visited, discarded, returned = {near[0][1]}, [], set()
        while near:
            batch = self._layer(query, near, ef, 0, visited, discarded)
            batch = [(d, n) for d, n in batch if n not in returned]
            returned.update(n for _, n in batch)
            yield batch
            near = []
            while discarded and len(near) < ef:
                item = heapq.heappop(discarded)
                if item[1] not in returned:
                    near.append(item)
