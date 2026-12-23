import pytest
from bench import answered, run, tokens, within_budget
from chunkers import STRATEGIES, words

from raglab.corpus import Chunk, load_docs, load_questions
from raglab.embed import VectorCache


@pytest.fixture(scope="module")
def docs():
    return load_docs()


@pytest.fixture(scope="module")
def results(docs):
    cache = VectorCache("data/chunks-256.npz", dims=256)
    names = ("words-300", "section", "section+title")
    return {name: run(name, docs, load_questions(), cache) for name in names}


def piece(text: str, start: int, end: int, doc: str = "a.md") -> Chunk:
    return Chunk(doc, start, end, text[start:end])


TEXT = "Alpha beta gamma. Delta epsilon."
QUESTION = {"doc": "a.md", "start": 6, "end": 17, "evidence": "beta gamma."}


@pytest.mark.parametrize(
    ("spans", "expected"),
    [
        ([(0, 17)], True),  # one chunk holds everything
        ([(11, 17), (0, 10)], True),  # two chunks that meet at a space, in any order
        ([(0, 9), (11, 17)], False),  # a letter is missing in between
        ([(0, 12)], False),  # cut off at the end
        ([(18, 32)], False),  # another part of the document
        ([], False),
    ],
)
def test_answer_must_arrive_complete(spans, expected):
    assert answered(QUESTION, [piece(TEXT, *s) for s in spans]) is expected


def test_the_same_range_in_another_document_does_not_count():
    assert not answered(QUESTION, [piece(TEXT, 0, 32, doc="b.md")])


def test_budget_stops_at_the_first_chunk_that_does_not_fit():
    chunks = [Chunk("a", 0, 0, "one two"), Chunk("a", 1, 1, "a b c d"), Chunk("a", 2, 2, "x")]
    assert within_budget(chunks, 3) == chunks[:1]
    assert tokens("replay.max_inflight is 64.") == 6


@pytest.mark.parametrize("name", STRATEGIES)
def test_no_strategy_loses_text(name, docs):
    """Except headings without a body, every character must be in some chunk."""
    covered = {doc: bytearray(len(text)) for doc, text in docs.items()}
    for p in STRATEGIES[name](docs):
        covered[p.send.doc][p.send.start : p.send.end] = b"\1" * (p.send.end - p.send.start)
    for doc, text in docs.items():
        lost = "".join(c if not hit else "\n" for c, hit in zip(text, covered[doc], strict=True))
        assert all(not line.strip() or line.startswith("#") for line in lost.split("\n")), doc


def test_overlap_repeats_the_end_of_the_previous_window():
    pieces = words({"a.md": " ".join(str(n) for n in range(10))}, 6, 2)
    assert [p.index for p in pieces] == ["0 1 2 3 4 5", "4 5 6 7 8 9"]


def test_big_windows_only_look_good_when_tokens_are_ignored(results):
    big, small = results["words-300"], results["section"]
    assert abs(big.recall_k - small.recall_k) < 0.05
    assert big.tokens_k > 4 * small.tokens_k
    assert small.recall_budget[500] > big.recall_budget[500] + 0.2


def test_the_title_did_not_help_here(results):
    assert results["section+title"].recall_k < results["section"].recall_k
