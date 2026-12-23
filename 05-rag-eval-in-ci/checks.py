"""Checks on one answer. Plain string rules: they are the same on every run and cost nothing."""

from __future__ import annotations

import re

CITATION = re.compile(r"\[[\d,\s]+\]")
REFUSAL = re.compile(
    r"not in the documents|(?:do|does|did|is|are) not (?:\w+ ){0,3}"
    r"(?:contain|mention|specif|provid|includ|state|list|give|available|explicitly)"
    r"|no (?:information|mention|details)",
    re.I,
)
# Anything with a digit in it, and dotted or underscored names: 14, 0.05, 23:30, LDG-4102, a.b_c
VALUE = re.compile(r"[A-Za-z]*[\w.,:-]*\d[\w.,:-]*|\b[a-z]+(?:[._][a-z_]+)+\b", re.I)
SMALL_NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve"
WORDS = SMALL_NUMBERS.split()


def plain(text: str) -> str:
    """Lower case, without citations and markdown, and with small numbers as digits."""
    text = CITATION.sub(" ", text).replace("*", "").replace("`", "").lower()
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    return re.sub(rf"\b({'|'.join(WORDS)})\b", lambda m: str(WORDS.index(m.group())), text)


def values(text: str) -> set[str]:
    return {v.strip(".,:-") for v in VALUE.findall(plain(text))} - {""}


def unsupported(answer: str, question: str, passages: list[str]) -> set[str]:
    """Numbers and names in the answer that appear neither in the passages nor in the question."""
    return values(answer) - values(question) - values("\n".join(passages))


def refused(answer: str) -> bool:
    return bool(REFUSAL.search(answer))


def correct(answer: str, facts: list[list[str]]) -> bool:
    """Every fact must be there in one of its spellings."""
    text = plain(answer)
    return all(any(re.search(rf"(?<!\w){re.escape(plain(s))}", text) for s in f) for f in facts)
