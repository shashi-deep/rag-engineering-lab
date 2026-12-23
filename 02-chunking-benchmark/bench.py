"""Score a chunking strategy by what reaches the model, not by how many chunks were right."""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
from chunkers import STRATEGIES, Piece

from raglab.corpus import Chunk
from raglab.embed import VectorCache
from raglab.search import top


def tokens(text: str) -> int:
    """Words and punctuation marks. A rough count that needs no model; see the README."""
    return len(re.findall(r"\w+|[^\w\s]", text))


def answered(question: dict, sent: list[Chunk]) -> bool:
    """True if the sent chunks together contain every character of the answer."""
    missing = list(question["evidence"])
    for chunk in sent:
        if chunk.doc == question["doc"]:
            for i in range(max(chunk.start, question["start"]), min(chunk.end, question["end"])):
                missing[i - question["start"]] = ""
    return not "".join(missing).strip()  # white space between two chunks does not matter


def in_order(pieces: list[Piece], order: list[int]) -> list[Chunk]:
    """The chunks to send, best first, each only once."""
    return list(dict.fromkeys(pieces[i].send for i in order))


def within_budget(chunks: list[Chunk], budget: int) -> list[Chunk]:
    """Take chunks in order and stop at the first one that does not fit."""
    kept, used = [], 0
    for chunk in chunks:
        used += tokens(chunk.text)
        if used > budget:
            break
        kept.append(chunk)
    return kept


@dataclass
class Result:
    name: str
    chunks: int
    mean_tokens: float
    recall_k: float  # answers found in the best 5 chunks
    tokens_k: float  # tokens that those 5 chunks cost
    recall_budget: dict[int, float]  # answers found within a token budget


def run(
    name: str,
    docs: dict[str, str],
    questions: list[dict],
    cache: VectorCache,
    budgets: tuple[int, ...] = (250, 500, 1000, 2000),
    k: int = 5,
) -> Result:
    pieces = STRATEGIES[name](docs)
    matrix = cache.docs([p.index for p in pieces])
    queries = cache.queries([q["question"] for q in questions])
    hits_k, cost_k = [], []
    hits_budget = {b: [] for b in budgets}
    for question, query in zip(questions, queries, strict=True):
        chunks = in_order(pieces, top(matrix @ query, 200))
        hits_k.append(answered(question, chunks[:k]))
        cost_k.append(sum(tokens(c.text) for c in chunks[:k]))
        for budget in budgets:
            hits_budget[budget].append(answered(question, within_budget(chunks, budget)))
    sent = {p.send for p in pieces}
    return Result(
        name,
        len(pieces),
        float(np.mean([tokens(c.text) for c in sent])),
        float(np.mean(hits_k)),
        float(np.mean(cost_k)),
        {b: float(np.mean(h)) for b, h in hits_budget.items()},
    )
