from functools import partial

import pytest
from service import (
    MISTAKES,
    CacheWithoutTenant,
    Denied,
    EmptyMeansEverything,
    FilterAfterSearch,
    KeywordWithoutFilter,
    OneRowPerText,
    OpenAnyId,
    PrefixMatch,
    Service,
    SharedWordCounts,
    UnlabelledIsPublic,
)
from suite import CHECKS, DOCUMENTS, ask_for_a_secret, fill, run

from raglab.embed import VectorCache

# The check that was written for each mistake.
MEANT_FOR = {
    KeywordWithoutFilter: "ask_for_a_secret",
    CacheWithoutTenant: "every_pair_in_turn",
    EmptyMeansEverything: "odd_tenant_names",
    PrefixMatch: "every_pair_in_turn",
    OpenAnyId: "open_foreign_ids",
    UnlabelledIsPublic: "upload_without_a_tenant",
    OneRowPerText: "same_file_in_two_tenants",
    SharedWordCounts: "alone_or_together",
    FilterAfterSearch: "alone_or_together",
}


def maker(version):
    vectors = VectorCache("data/tenants-256.npz", dims=256)
    return partial(version, set(DOCUMENTS), vectors)


@pytest.mark.parametrize("check", CHECKS)
def test_the_correct_service_passes(check):
    assert check(maker(Service)) is None


@pytest.mark.parametrize("version", MISTAKES)
def test_every_mistake_is_caught(version):
    assert run(maker(version))[MEANT_FOR[version]]


def test_every_check_is_needed_or_known_to_overlap():
    results = {v: {n for n, leak in run(maker(v)).items() if leak} for v in MISTAKES}
    only_here = {next(iter(found)) for found in results.values() if len(found) == 1}
    assert only_here == {
        "every_pair_in_turn",
        "open_foreign_ids",
        "same_file_in_two_tenants",
        "alone_or_together",
    }


def test_the_usual_check_misses_most_mistakes():
    assert sum(bool(ask_for_a_secret(maker(version))) for version in MISTAKES) == 2


def test_a_cached_answer_is_not_reused_for_another_result_count():
    service = fill(maker(Service)())
    question = "When are refunds paid?"
    assert [len(service.search("birch", question, k)) for k in (1, 3, 1)] == [1, 3, 1]


def test_the_correct_service_still_answers():
    service = fill(maker(Service)())
    assert "Falcon" in service.search("birch", "What is Project Falcon?")[0]["text"]
    with pytest.raises(Denied):
        service.search("nobody", "What is Project Falcon?")
