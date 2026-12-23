"""The RAG pipeline under test, with recorded model answers."""

from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from raglab.corpus import Chunk, load_docs, sections
from raglab.embed import URL, VectorCache
from raglab.search import BM25, top

HERE = Path(__file__).parent
MODEL = "lab-chat"  # Ministral 3 3B in LM Studio

STRICT = (
    "Answer the question using only the numbered passages. Be brief: one or two sentences. "
    "After each sentence put the number of the passage it came from, like [2]. "
    "If the passages do not answer the question, reply only with: Not in the documents. "
    "If they do, never write that sentence."
)
FRIENDLY = "You are a helpful assistant. Answer the question in one or two sentences."


@dataclass(frozen=True)
class Config:
    """Everything a pull request might change."""

    keyword: int = 3  # sections taken from keyword search
    vector: int = 3  # sections taken from vector search
    prompt: str = STRICT


class MissingRecording(LookupError):
    pass


class Recordings:
    """Model answers stored under a hash of the exact request.

    If a change alters the prompt or the passages, the hash changes and there is no answer to
    replay. That is the point: an old answer says nothing about a new prompt.
    """

    def __init__(self, path: Path = HERE / "recordings.jsonl"):
        self.path = path
        lines = path.read_text("utf-8").splitlines() if path.exists() else []
        self.answers = {r["key"]: r["answer"] for r in map(json.loads, lines)}

    def ask(self, messages: list[dict]) -> str:
        request = {"model": MODEL, "temperature": 0, "max_tokens": 160, "messages": messages}
        key = hashlib.sha256(json.dumps(request).encode()).hexdigest()[:16]
        if key not in self.answers:
            if os.environ.get("RAGLAB_LIVE") != "1":
                raise MissingRecording(messages[-1]["content"].rsplit("Question: ")[-1])
            self.answers[key] = self._call(request)
            with self.path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"key": key, "answer": self.answers[key]}) + "\n")
        return self.answers[key]

    @staticmethod
    def _call(request: dict) -> str:
        body, headers = json.dumps(request).encode(), {"content-type": "application/json"}
        with urllib.request.urlopen(
            urllib.request.Request(f"{URL}/chat/completions", body, headers), timeout=300
        ) as reply:
            return json.load(reply)["choices"][0]["message"]["content"].strip()


class Pipeline:
    def __init__(self, recordings: Recordings | None = None):
        self.chunks = sections(load_docs())
        texts = [c.text for c in self.chunks]
        self.vectors = VectorCache("data/sections-768.npz")
        self.matrix = self.vectors.docs(texts)
        self.keywords = BM25(texts)
        self.recordings = recordings or Recordings()

    def retrieve(self, question: str, config: Config) -> list[Chunk]:
        query = self.vectors.queries([question])[0]
        found = self.keywords.search(question, config.keyword) if config.keyword else []
        found += top(self.matrix @ query, config.vector)
        return [self.chunks[i] for i in dict.fromkeys(found)]

    def answer(self, question: str, config: Config) -> tuple[list[Chunk], str]:
        passages = self.retrieve(question, config)
        numbered = "\n\n".join(f"[{i}] {c.text}" for i, c in enumerate(passages, 1))
        messages = [
            {"role": "system", "content": config.prompt},
            {"role": "user", "content": f"Passages:\n\n{numbered}\n\nQuestion: {question}"},
        ]
        return passages, self.recordings.ask(messages)
