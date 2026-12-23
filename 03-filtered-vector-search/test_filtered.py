from statistics import mean

import numpy as np
import pytest
from filtered import WANTED, PartialIndex, exact, filter_after, iterative, make_table, overlap
from hnsw import HNSW

ROWS = 2000


@pytest.fixture(scope="module")
def table():
    return make_table(ROWS, queries=30)


@pytest.fixture(scope="module")
def index(table):
    return HNSW(table.vectors)


def test_the_index_is_good_without_a_filter(table, index):
    everything = np.ones(ROWS, bool)
    found = [filter_after(index, everything, q) for q in table.queries]
    truth = [exact(table, everything, q) for q in table.queries]
    assert mean(map(overlap, found, truth)) > 0.97


@pytest.mark.parametrize("name", ["10.0% of rows", "1.0% of rows", "far cluster"])
def test_filtering_afterwards_loses_rows(table, index, name):
    counts = [len(filter_after(index, table.labels[name], q)) for q in table.queries]
    assert mean(counts) < WANTED / 2


@pytest.mark.parametrize("name", ["10.0% of rows", "1.0% of rows", "far cluster"])
def test_iterative_scan_and_partial_index_return_all_rows(table, index, name):
    allowed = table.labels[name]
    partial = PartialIndex(table, allowed)
    for query in table.queries:
        assert len(iterative(index, allowed, query)) == WANTED
        assert len(partial.search(query)) == WANTED


def test_iterative_scan_never_returns_a_row_twice_or_out_of_order(table, index):
    allowed = table.labels["10.0% of rows"]
    for query in table.queries:
        rows = iterative(index, allowed, query)
        gaps = ((table.vectors[rows] - query) ** 2).sum(1)
        assert len(set(rows)) == len(rows)
        assert all(allowed[rows])
        assert (np.diff(gaps) >= -1e-4).all()


def test_a_low_row_limit_brings_the_problem_back(table, index):
    allowed = table.labels["far cluster"]
    counts = [len(iterative(index, allowed, q, max_rows=200)) for q in table.queries]
    assert min(counts) < WANTED


def test_batches_reach_every_row_in_the_end(table, index):
    seen = [n for batch in index.batches(table.queries[0], 40) for _, n in batch]
    assert len(seen) == len(set(seen))
    assert len(seen) > 0.99 * ROWS
