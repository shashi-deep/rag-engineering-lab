"""Embedders that can stand in for each other without an error, because all return 768 numbers."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass

import numpy as np

from raglab.embed import DOC_PREFIX, MODEL, QUERY_PREFIX, VectorCache, normalise, shorten
from raglab.search import tokenize


@dataclass(frozen=True)
class Settings:
    """Everything the client chooses that changes the vectors."""

    model: str
    dims: int
    doc_prefix: str
    query_prefix: str

    @property
    def fingerprint(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self)).encode()).hexdigest()[:12]


class Nomic:
    """nomic-embed-text-v1.5, replayed from recorded vectors."""

    def __init__(self, dims: int = 768, query_prefix: str = QUERY_PREFIX):
        self.settings = Settings(MODEL, dims, DOC_PREFIX, query_prefix)
        self.cache = VectorCache("data/sections-768.npz")
        self.bare = VectorCache("data/queries-no-prefix-768.npz")

    def _cut(self, vectors: np.ndarray) -> np.ndarray:
        return vectors if self.settings.dims == 768 else shorten(vectors, self.settings.dims)

    def docs(self, texts: list[str]) -> np.ndarray:
        return self._cut(self.cache.docs(texts))

    def queries(self, texts: list[str]) -> np.ndarray:
        if self.settings.query_prefix:
            return self._cut(self.cache.queries(texts))
        return self._cut(self.bare.get(texts))


class WordHash:
    """A bag of words hashed into a vector. It captures shared words and nothing about meaning.

    `claims` makes it report the settings of another model, which simulates a swapped server.
    """

    def __init__(self, dims: int = 768, claims: Settings | None = None):
        self.dims = dims
        self.settings = claims or Settings("word-hash", dims, "", "")

    def docs(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dims), "float32")
        for row, text in zip(out, texts, strict=True):
            for token in tokenize(text):
                digest = hashlib.sha256(token.encode()).digest()
                row[int.from_bytes(digest[:4], "big") % self.dims] += 1 if digest[4] % 2 else -1
        return normalise(np.sign(out) * np.sqrt(np.abs(out)) + 1e-9)

    queries = docs
