"""Bring an index up to date with a folder of documents: two common scripts and a sync."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from stores import Manifest, Row, VectorStore

from raglab.corpus import sections

Embed = Callable[[list[str]], np.ndarray]
MAX_DELETE_SHARE = 0.2


class RefusedError(RuntimeError):
    pass


@dataclass
class Report:
    embedded: int = 0
    reused: int = 0
    skipped_docs: int = 0
    deleted: int = 0


def digest(*parts: str) -> str:
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:16]


def by_position(docs: dict[str, str], store: VectorStore, embed: Embed) -> None:
    """Common version 1: the id is the document name and the position of the chunk."""
    for doc, text in docs.items():
        chunks = [c.text for c in sections({doc: text})]
        for i, (chunk, vector) in enumerate(zip(chunks, embed(chunks), strict=True)):
            store.upsert(Row(f"{doc}#{i}", doc, "", chunk, vector.tobytes()))


def by_content(docs: dict[str, str], store: VectorStore, embed: Embed) -> None:
    """Common version 2: the id is a hash of the text, so running it twice adds nothing."""
    for doc, text in docs.items():
        chunks = [c.text for c in sections({doc: text})]
        for chunk, vector in zip(chunks, embed(chunks), strict=True):
            store.upsert(Row(digest(doc, chunk), doc, "", chunk, vector.tobytes()))


def sync(
    docs: dict[str, str],
    store: VectorStore,
    manifest: Manifest,
    embed: Embed,
    allow_mass_delete: bool = False,
) -> Report:
    """Write the new version next to the old one, publish it in one step, then clean up.

    Readers use `live_rows`, so they see the old version until the publish step and the new one
    after it. Every step can be repeated. A run after a crash finishes the work of the last one.
    """
    report = Report()
    live = manifest.versions()
    gone = [doc for doc in live if doc not in docs]
    if len(gone) > MAX_DELETE_SHARE * len(live) and not allow_mass_delete:
        raise RefusedError(f"the source lost {len(gone)} of {len(live)} documents")

    stored = {(r.doc, r.version, r.id): r for r in store.rows()}
    known = {digest(r.text): r.vector for r in stored.values()}

    for doc, text in docs.items():
        version = digest(text)
        if live.get(doc) == version:
            report.skipped_docs += 1
            continue
        chunks = [c.text for c in sections({doc: text})]
        fresh = [c for c in dict.fromkeys(chunks) if digest(c) not in known]
        if fresh:
            known |= {digest(c): v.tobytes() for c, v in zip(fresh, embed(fresh), strict=True)}
        report.embedded += len(fresh)
        report.reused += len(chunks) - len(fresh)
        for i, chunk in enumerate(chunks):
            row = Row(digest(doc, version, str(i)), doc, version, chunk, known[digest(chunk)])
            if (doc, version, row.id) not in stored:
                store.upsert(row)
        manifest.publish(doc, version)

    for doc in gone:
        manifest.retire(doc)

    # Anything that is not live is left over from this run or from one that died.
    live = manifest.versions()
    for row in store.rows():
        if live.get(row.doc) != row.version:
            store.delete(row.id)
            report.deleted += 1
    return report


def live_rows(store: VectorStore, manifest: Manifest) -> list[Row]:
    """What a reader may see: only chunks of the version that is published."""
    live = manifest.versions()
    return [r for r in store.rows() if live.get(r.doc) == r.version]


def stale(rows: list[Row], docs: dict[str, str]) -> list[Row]:
    """Rows whose text is not in the current documents, and second copies of rows that are."""
    wanted = {(c.doc, c.text) for c in sections(docs)}
    left = []
    for row in rows:
        if (row.doc, row.text) in wanted:
            wanted.remove((row.doc, row.text))
        else:
            left.append(row)
    return left
