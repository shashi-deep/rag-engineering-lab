"""Seven ways to cut the same documents. Each returns pieces: what to index and what to send."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from raglab.corpus import Chunk, sections

Docs = dict[str, str]


@dataclass(frozen=True)
class Piece:
    """`index` is the text that is embedded. `send` is the chunk that goes to the model."""

    index: str
    send: Chunk


def words(docs: Docs, size: int, overlap: int = 0) -> list[Piece]:
    """Windows of `size` words that ignore the structure of the document."""
    out = []
    for doc, text in docs.items():
        spans = [m.span() for m in re.finditer(r"\S+", text)]
        for first in range(0, max(1, len(spans) - overlap), size - overlap):
            window = spans[first : first + size]
            start, end = window[0][0], window[-1][1]
            out.append(Piece(text[start:end], Chunk(doc, start, end, text[start:end])))
    return out


def paragraph_chunks(docs: Docs) -> list[Chunk]:
    """Blocks between blank lines. A heading stays with the block after it."""
    out = []
    for doc, text in docs.items():
        start = 0
        for block in re.finditer(r"(?:^#.*\n\n)*(?:.+\n?)+", text, re.M):
            start, end = block.start(), block.start() + len(block.group().rstrip())
            out.append(Chunk(doc, start, end, text[start:end]))
    return out


def paragraphs(docs: Docs) -> list[Piece]:
    return [Piece(c.text, c) for c in paragraph_chunks(docs)]


def section(docs: Docs) -> list[Piece]:
    return [Piece(c.text, c) for c in sections(docs, with_title=False)]


def section_title(docs: Docs) -> list[Piece]:
    """The title of the document goes in front of each section."""
    return [Piece(c.text, c) for c in sections(docs)]


def small_to_big(docs: Docs) -> list[Piece]:
    """Index single paragraphs, but send the whole section around the hit, with the title."""
    parents = sections(docs)
    out = []
    for small in paragraph_chunks(docs):
        parent = next(
            (p for p in parents if p.doc == small.doc and p.start < small.end <= p.end), None
        )
        if parent:
            out.append(Piece(small.text, parent))
    return out


STRATEGIES: dict[str, Callable[[Docs], list[Piece]]] = {
    "words-300": lambda docs: words(docs, 300),
    "words-300-overlap-60": lambda docs: words(docs, 300, 60),
    "words-80": lambda docs: words(docs, 80),
    "paragraph": paragraphs,
    "section": section,
    "section+title": section_title,
    "small-to-big": small_to_big,
}
