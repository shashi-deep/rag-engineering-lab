"""Load the corpus and the labelled questions, and cut documents into sections."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"


@dataclass(frozen=True)
class Chunk:
    """A slice of one document. `text` is what gets indexed and sent, `start:end` is where it is."""

    doc: str
    start: int
    end: int
    text: str

    @property
    def id(self) -> str:
        return f"{self.doc}:{self.start}-{self.end}"

    def covers(self, question: dict) -> bool:
        return (
            self.doc == question["doc"]
            and self.start <= question["start"]
            and self.end >= question["end"]
        )


def load_docs(folder: Path = CORPUS / "docs") -> dict[str, str]:
    paths = sorted(folder.rglob("*.md"))
    return {p.relative_to(folder).as_posix(): p.read_text("utf-8") for p in paths}


def load_questions(*types: str) -> list[dict]:
    """All answerable questions, or only the given types. Use "none" for the unanswerable ones."""
    lines = (CORPUS / "questions.jsonl").read_text("utf-8").splitlines()
    wanted = types or ("identifier", "paraphrase", "mixed")
    return [q for q in map(json.loads, lines) if q["type"] in wanted]


def title_of(text: str) -> str:
    return text.split("\n", 1)[0].lstrip("# ").strip()


def sections(docs: dict[str, str], with_title: bool = True) -> list[Chunk]:
    """One chunk per heading. The document title goes in front, because many sections in
    different runbooks are almost the same without it."""
    chunks = []
    for doc, text in docs.items():
        starts = [m.start() for m in re.finditer(r"^#{1,3} ", text, re.M)] + [len(text)]
        for start, end in zip(starts, starts[1:], strict=False):
            body = text[start:end].rstrip()
            if "\n" not in body:  # a heading with nothing under it
                continue
            head = f"{title_of(text)}\n\n" if with_title and start > 0 else ""
            chunks.append(Chunk(doc, start, start + len(body), head + body))
    return chunks
