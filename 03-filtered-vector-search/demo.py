"""Show the missing rows, then the fixes:   uv run python 03-filtered-vector-search/demo.py"""

import time
from statistics import mean

import numpy as np
from filtered import EF_SEARCH, WANTED, PartialIndex, exact, filter_after, iterative, make_table
from filtered import overlap as recall
from hnsw import HNSW

ROWS = 5000


def main() -> None:
    table = make_table(ROWS)
    began = time.perf_counter()
    index = HNSW(table.vectors)
    print(
        f"{ROWS} rows, {len(table.queries)} queries, top {WANTED}, ef_search {EF_SEARCH}, "
        f"index built in {time.perf_counter() - began:.0f} s\n"
    )
    print(f"{'filter':<15}{'method':<27}{'rows back':>10}{'fewest':>8}{'recall':>8}", end="")
    print(f"{'distances':>11}")
    everything = {"no filter": np.ones(ROWS, bool)} | table.labels
    for name, allowed in everything.items():
        partial = PartialIndex(table, allowed) if name != "no filter" else None
        methods = {
            "filter after the index": (index, lambda q, a=allowed: filter_after(index, a, q)),
            "same, ef_search 400": (index, lambda q, a=allowed: filter_after(index, a, q, 400)),
            "iterative, max 1000 rows": (
                index,
                lambda q, a=allowed: iterative(index, a, q, max_rows=1000),
            ),
            "iterative, max 20000 rows": (index, lambda q, a=allowed: iterative(index, a, q)),
            "filter first, no index": (None, lambda q, a=allowed: exact(table, a, q)),
        }
        if partial:
            methods["index per filter value"] = (partial.index, partial.search)
        for method, (used, search) in methods.items():
            if used:
                used.distances = 0
            found = [search(q) for q in table.queries]
            truth = [exact(table, allowed, q) for q in table.queries]
            cost = used.distances / len(found) if used else allowed.sum()
            print(
                f"{name:<15}{method:<27}{mean(map(len, found)):>10.1f}{min(map(len, found)):>8}"
                f"{mean(map(recall, found, truth)):>8.2f}{cost:>11.0f}"
            )
        print()


if __name__ == "__main__":
    main()
