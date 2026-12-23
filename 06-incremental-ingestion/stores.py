"""Two separate databases, as in most real systems: a vector store and a small manifest.

They cannot share a transaction. Every call below commits on its own, so a crash can leave one of
them ahead of the other. The sync has to cope with that.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from raglab.search import top

Step = Callable[[str], None]


@dataclass(frozen=True)
class Row:
    id: str
    doc: str
    version: str
    text: str
    vector: bytes


class VectorStore:
    """`step` is called before every write. Tests use it to stop the process there."""

    def __init__(self, path: Path, step: Step = lambda name: None):
        self.step = step
        self.writes = 0
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS chunks "
            "(id TEXT PRIMARY KEY, doc TEXT, version TEXT, text TEXT, vector BLOB)"
        )

    def upsert(self, row: Row) -> None:
        self.step("upsert chunk")
        self.writes += 1
        self.db.execute(
            "INSERT OR REPLACE INTO chunks VALUES (?, ?, ?, ?, ?)",
            (row.id, row.doc, row.version, row.text, row.vector),
        )

    def delete(self, chunk_id: str) -> None:
        self.step("delete chunk")
        self.writes += 1
        self.db.execute("DELETE FROM chunks WHERE id = ?", (chunk_id,))

    def rows(self) -> list[Row]:
        return [Row(*r) for r in self.db.execute("SELECT * FROM chunks ORDER BY id")]


class Manifest:
    """Which version of each document is live. One row per document, changed in one step."""

    def __init__(self, path: Path, step: Step = lambda name: None):
        self.step = step
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.execute("CREATE TABLE IF NOT EXISTS live (doc TEXT PRIMARY KEY, version TEXT)")

    def versions(self) -> dict[str, str]:
        return dict(self.db.execute("SELECT doc, version FROM live ORDER BY doc"))

    def publish(self, doc: str, version: str) -> None:
        self.step("publish version")
        self.db.execute("INSERT OR REPLACE INTO live VALUES (?, ?)", (doc, version))

    def retire(self, doc: str) -> None:
        self.step("retire document")
        self.db.execute("DELETE FROM live WHERE doc = ?", (doc,))


def search(rows: list[Row], query: np.ndarray, k: int) -> list[Row]:
    matrix = np.stack([np.frombuffer(r.vector, "float32") for r in rows])
    return [rows[i] for i in top(matrix @ query, k)]
