import copy
from statistics import mean

import numpy as np
import pytest
from embedders import Nomic, WordHash
from gate import Row, compare, hits, migrate
from index import Index, IndexMismatch, current, switch

from raglab.corpus import load_docs, load_questions, sections


@pytest.fixture(scope="module")
def lab():
    chunks, questions = sections(load_docs()), load_questions()
    nomic = Nomic()
    index = Index([c.text for c in chunks], nomic)
    return chunks, questions, nomic, index, hits(index, nomic, chunks, questions)


def test_a_model_with_the_same_size_breaks_search_without_an_error(lab):
    chunks, questions, _, index, before = lab
    assert mean(hits(index, WordHash(), chunks, questions)) < 0.05 < mean(before)


def test_the_right_embedder_is_accepted(lab):
    _, _, nomic, index, _ = lab
    assert index.check(nomic) == []
    assert index.open(nomic) is index


@pytest.mark.parametrize(
    ("embedder", "expected"),
    [
        (Nomic(query_prefix=""), "setting query_prefix"),
        (Nomic(dims=512), "setting dims"),
        (WordHash(), "setting model"),
    ],
)
def test_changed_settings_are_named(lab, embedder, expected):
    with pytest.raises(IndexMismatch, match=expected):
        lab[3].open(embedder)


def test_only_the_canaries_see_a_swap_behind_the_same_name(lab):
    _, _, nomic, index, _ = lab
    problems = index.check(WordHash(claims=nomic.settings))
    assert len(problems) == 2
    assert all("canaries moved" in p for p in problems)


def test_only_the_row_stamps_see_a_half_finished_backfill(lab):
    chunks, _, nomic, index, _ = lab
    half = copy.deepcopy(index)
    half.backfill(slice(0, 100), [c.text for c in chunks], WordHash())
    assert half.check(nomic) == ["100 of 1223 rows come from another embedder"]


def test_canaries_tolerate_rounding(lab):
    _, _, nomic, index, _ = lab

    class Rounded(Nomic):
        def docs(self, texts):
            return super().docs(texts).astype("float16").astype("float32")

    assert index.check(Rounded()) == []


@pytest.mark.parametrize(
    ("embedder", "allowed"),
    [(Nomic(dims=512), True), (Nomic(dims=256), False), (WordHash(), False)],
)
def test_the_gate(lab, tmp_path, embedder, allowed):
    chunks, questions, _, _, before = lab
    alias = tmp_path / "alias.json"
    switch(alias, "old")
    candidate = Index([c.text for c in chunks], embedder)
    rows = compare(before, hits(candidate, embedder, chunks, questions), questions)
    assert migrate(alias, "new", rows) is allowed
    assert current(alias) == ("new" if allowed else "old")


def test_a_drop_of_exactly_the_limit_passes_and_one_question_more_does_not():
    for answered in range(4, 61):  # out of 60, so three questions are 0.05
        old = answered / 60
        assert Row("a", 60, old, (answered - 3) / 60, lost=3, gained=0).passed, answered
        assert not Row("a", 60, old, (answered - 4) / 60, lost=4, gained=0).passed, answered


def test_a_gain_in_one_type_does_not_pay_for_a_loss_in_another():
    questions = [{"type": "a"}] * 10 + [{"type": "b"}] * 10
    old = [False] * 10 + [True] * 10
    new = [True] * 10 + [False] * 5 + [True] * 5
    assert np.mean(new) > np.mean(old)
    assert [r.passed for r in compare(old, new, questions)] == [True, False]
