from statistics import mean

import pytest
from hybrid import IDENTIFIER, load, ranks

from raglab.metrics import recall_at
from raglab.search import BM25, fuse, tokenize


@pytest.fixture(scope="module")
def lab():
    return load()


def recall5(lab, method: str, kind: str) -> float:
    retriever, questions = lab
    group = [q for q in questions if q["type"] == kind]
    return mean(recall_at(r, 5) for r in ranks(retriever, method, group))


def test_each_retriever_is_weak_where_the_other_is_strong(lab):
    assert recall5(lab, "bm25", "identifier") > recall5(lab, "vector", "identifier") + 0.3
    assert recall5(lab, "vector", "paraphrase") > recall5(lab, "bm25", "paraphrase") + 0.3


def test_fusion_lifts_the_worst_case_but_loses_to_the_specialist(lab):
    assert recall5(lab, "rrf", "paraphrase") > recall5(lab, "bm25", "paraphrase")
    assert recall5(lab, "rrf", "identifier") > recall5(lab, "vector", "identifier")
    assert recall5(lab, "rrf", "identifier") < recall5(lab, "bm25", "identifier")
    assert recall5(lab, "rrf", "paraphrase") < recall5(lab, "vector", "paraphrase")


def test_router_keeps_the_specialist_result_for_each_type(lab):
    assert recall5(lab, "routed", "identifier") == recall5(lab, "bm25", "identifier")
    assert recall5(lab, "routed", "paraphrase") == recall5(lab, "vector", "paraphrase")


@pytest.mark.parametrize(
    "query",
    ["What does LDG-4102 mean?", "replay.max_inflight default", "bus.keep_hours", "tracker 4.18.1"],
)
def test_identifiers_are_recognised(query):
    assert IDENTIFIER.search(query)


@pytest.mark.parametrize(
    "query",
    ["Can I restart at 23:30?", "A two-step rollout", "Is it 250,000 euros?", "e.g. x"],
)
def test_ordinary_words_are_not_identifiers(query, lab):
    assert not any(lab[0].known(m.group()) for m in IDENTIFIER.finditer(query))


def test_an_unknown_identifier_goes_to_vector_search(lab):
    retriever, _ = lab
    query = "What does LDG-4177 mean?"  # looks like an error code, but no section contains it
    assert IDENTIFIER.search(query)
    assert retriever.routed(query, 5) == retriever.vector(query, 5) != retriever.bm25(query, 5)


def test_tokenizer_keeps_identifiers_whole_and_adds_parts():
    assert tokenize("See LDG-4102.") == ["see", "ldg-4102", "ldg", "4102"]


def test_bm25_prefers_the_rare_word():
    index = BM25(["the depot is open", "the vault is sealed", "the depot is closed"])
    assert index.search("the vault", 3)[0] == 1
    assert index.search("vault", 3) == [1]


def test_fusion_by_hand():
    # item 7 is second in both lists and beats items that are first in only one
    assert fuse([[1, 7, 2], [3, 7, 4]], 3) == [7, 1, 3]
