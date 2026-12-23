"""Checks on one answer. Plain string rules: they are the same on every run and cost nothing."""

from __future__ import annotations

import re

CITATION = re.compile(r"\[[\d,\s]+\]|\(\d\)")
# The prompt asks for this sentence, so that an application can recognise it.
REFUSAL = "not in the documents"
# Names such as LDG-4102 and hook.timeout_s, and numbers such as 14, 0.05 and 23:30
VALUE = re.compile(
    r"\b[a-z]+-\d+\b|\b[a-z]{2,}(?:[._][a-z]{2,})+(?:_[a-z]+)*\b|(?<![\w.])\d+(?:[.,:]\d+)*"
)
SMALL_NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve"
WORDS = SMALL_NUMBERS.split()


def plain(text: str) -> str:
    """Lower case, without citations and markdown, and with small numbers as digits."""
    text = CITATION.sub(" ", re.sub(r"[*`]", "", text)).lower()
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    return re.sub(rf"\b({'|'.join(WORDS)})\b", lambda m: str(WORDS.index(m.group())), text)


def values(text: str) -> set[str]:
    return set(VALUE.findall(plain(text)))


def unsupported(answer: str, question: str, passages: list[str]) -> set[str]:
    """Numbers and names in the answer that appear neither in the passages nor in the question."""
    source = plain("\n".join([question, *passages]))
    known = values(source)
    # A name may be shortened: batch_size for tracker.batch_size. A number may not.
    return {v for v in values(answer) - known if v[0].isdigit() or v not in source}


def refused(answer: str) -> bool:
    return REFUSAL in answer.lower()


def correct(answer: str, facts: list[list[str]]) -> bool:
    """Every fact must be there in one of its spellings, and the answer must not be a refusal."""
    text = plain(answer)

    def stated(spelling: str) -> bool:
        # A plain \b would miss "25%", because % is not a word character.
        return bool(re.search(rf"(?<!\w){re.escape(plain(spelling))}(?!\w)", text))

    return all(any(map(stated, spellings)) for spellings in facts) and not refused(answer)
