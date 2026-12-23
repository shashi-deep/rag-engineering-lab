"""Embeddings with a recorded cache, so that nothing here needs a model at run time.

Vectors are looked up by a hash of the exact text that was embedded, prefix included. A text that
was never recorded raises an error. Set RAGLAB_LIVE=1 to ask the local server and save the result.
"""

from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from pathlib import Path

import numpy as np

from raglab.corpus import ROOT

URL = os.environ.get("RAGLAB_URL", "http://localhost:1234/v1")
MODEL = "text-embedding-nomic-embed-text-v1.5"
# The model card asks for these prefixes: https://huggingface.co/nomic-ai/nomic-embed-text-v1.5
DOC_PREFIX = "search_document: "
QUERY_PREFIX = "search_query: "


def text_key(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")


def normalise(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def shorten(x: np.ndarray, dims: int) -> np.ndarray:
    """Cut Matryoshka vectors the way the model card says: layer norm, cut, normalise."""
    x = (x - x.mean(-1, keepdims=True)) / x.std(-1, keepdims=True)
    return normalise(x[..., :dims])


def request_embeddings(texts: list[str], model: str = MODEL) -> np.ndarray:
    body = json.dumps({"model": model, "input": texts}).encode()
    headers = {"content-type": "application/json"}
    with urllib.request.urlopen(
        urllib.request.Request(f"{URL}/embeddings", body, headers), timeout=300
    ) as reply:
        rows = json.load(reply)["data"]
    return np.array([r["embedding"] for r in sorted(rows, key=lambda r: r["index"])], "float32")


class VectorCache:
    """An .npz file with one float16 vector per recorded text."""

    def __init__(self, path: str | Path, dims: int = 768):
        self.path = ROOT / path
        self.dims = dims
        self.vectors: dict[int, np.ndarray] = {}
        if self.path.exists():
            with np.load(self.path) as data:
                self.vectors = dict(zip(data["keys"].tolist(), data["vectors"], strict=True))

    def get(self, texts: list[str]) -> np.ndarray:
        missing = list(dict.fromkeys(t for t in texts if text_key(t) not in self.vectors))
        if missing:
            if os.environ.get("RAGLAB_LIVE") != "1":
                raise LookupError(
                    f"{len(missing)} texts have no recorded vector in {self.path.name}, "
                    f"first: {missing[0][:60]!r}. Set RAGLAB_LIVE=1 to embed them."
                )
            self._record(missing)
        return normalise(np.stack([self.vectors[text_key(t)] for t in texts]).astype("float32"))

    def _record(self, texts: list[str]) -> None:
        for i in range(0, len(texts), 64):
            batch = texts[i : i + 64]
            vectors = request_embeddings(batch)
            if self.dims < vectors.shape[1]:
                vectors = shorten(vectors, self.dims)
            for text, vector in zip(batch, normalise(vectors), strict=True):
                self.vectors[text_key(text)] = vector.astype("float16")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(
            self.path,
            keys=np.array(list(self.vectors), "uint64"),
            vectors=np.stack(list(self.vectors.values())),
        )

    def docs(self, texts: list[str]) -> np.ndarray:
        return self.get([DOC_PREFIX + t for t in texts])

    def queries(self, texts: list[str]) -> np.ndarray:
        return self.get([QUERY_PREFIX + t for t in texts])
