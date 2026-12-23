# 03 Filtered vector search

A reproduction of the missing-rows problem in filtered vector search, in Python and on Postgres, with the
alternatives compared. An approximate index does not know about a filter such as "documents of this customer". It
returns its 40 best rows, the filter is applied to those, and often fewer than the ten requested rows are left. No
error is raised.

## Run it

```
uv run python 03-filtered-vector-search/demo.py       # Python, about 15 seconds
uv run pytest 03-filtered-vector-search

# against a Postgres server with pgvector; any existing table called items is dropped first
DATABASE_URL=postgresql://... uv run --group postgres python 03-filtered-vector-search/postgres_check.py
```

## Result on Postgres 17

50,000 synthetic rows, 50 queries, 10 rows wanted. "Recall" is the share of the true ten. This is an excerpt of the
output for pgvector 1.0.0 from the CI run on 23 December 2026:

```
Postgres 17.12, pgvector 1.0.0, 50000 rows, top 10
hnsw.iterative_scan is 'strict_order' when nobody sets it

filter         setting                 plan            rows back  fewest  recall
1.0% of rows   index, default setting  hnsw                 10.0      10    0.88
1.0% of rows   index, off              hnsw                  0.4       0    0.04
1.0% of rows   index, relaxed_order    hnsw                 10.0      10    0.96
1.0% of rows   B-tree on the filter    btree, sort          10.0      10    1.00
1.0% of rows   HNSW per filter value   partial hnsw         10.0      10    1.00

far cluster    index, default setting  hnsw                  7.4       0    0.15
far cluster    index, off              hnsw                  0.0       0    0.00
far cluster    index, relaxed_order    hnsw                  7.4       0    0.53
far cluster    strict, high limits     hnsw                 10.0      10    0.19
far cluster    B-tree on the filter    btree, sort          10.0      10    1.00
far cluster    HNSW per filter value   partial hnsw         10.0      10    0.99
```

pgvector 1.0.0 (8 December 2026) switched iterative scans on for HNSW: the index is asked for more rows until ten
pass the filter. The same check on 0.8.7 shows the default `off`, and 0.4 rows for the 1 percent filter.

The new default does not cover every case. In "far cluster", all matching rows are far away from the query. The
scan reaches its limits (`hnsw.max_scan_tuples` or memory) before it has ten rows. With higher limits it returned
ten, but mostly not the nearest ten, because in strict order a row that turns up late and is nearer than the last
one is dropped.

An ordinary B-tree on the filter column was the most reliable option for selective filters. Postgres fetched the
few matching rows and sorted them exactly. For the 10 percent filter the planner kept using HNSW.

## Result in Python

`demo.py` builds an HNSW index from scratch over 5,000 rows, which makes the work countable. "Distances" is the
number of vectors compared per query.

```
filter         method                      rows back  fewest  recall  distances
1.0% of rows   filter after the index            0.3       0    0.03        220
1.0% of rows   same, ef_search 400               3.4       0    0.34       1677
1.0% of rows   iterative, max 20000 rows        10.0      10    0.94       3230
1.0% of rows   filter first, no index           10.0      10    1.00         44
1.0% of rows   index per filter value           10.0      10    1.00         45
```

As a rule of thumb, the number of rows back is `ef_search` times the share of rows that match: 40 x 1 percent = 0.4.

## Which one to use

| Situation | Option |
| --- | --- |
| Few rows match | Index the filter column and sort exactly |
| A handful of fixed values | One partial HNSW index for each |
| Many values, such as tenants | Partition the table |
| Anything else | Iterative scan. Measure recall as well as the number of rows |

Partitioning was not measured here.

## Limits

- The vectors are synthetic, with 32 numbers in 50 clusters. Real embeddings have more numbers and a different shape.
- HNSW uses random levels, so the Postgres figures change from run to run. In five CI runs with the default
  setting, recall was 0.83 to 0.90 for the 1 percent filter and 0.14 to 0.21 for the far cluster.
- The Python index is a teaching implementation. When it reaches its row limit it stops, while pgvector still
  returns the candidates it has left.
- Indexes that look at the filter while they walk the graph are not covered, as in
  [Qdrant](https://qdrant.tech/documentation/search/filtering/) or [ACORN](https://arxiv.org/abs/2403.04871).

## Sources

- [HNSW](https://arxiv.org/abs/1603.09320), Malkov and Yashunin
- [pgvector changelog](https://github.com/pgvector/pgvector/blob/master/CHANGELOG.md) and its notes on
  [filtering](https://github.com/pgvector/pgvector#filtering)
- [The default in the source of 1.0.0](https://github.com/pgvector/pgvector/blob/v1.0.0/src/hnsw.c)
