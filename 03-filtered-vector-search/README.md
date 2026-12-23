# 03 Filtered vector search

"The ten nearest documents that belong to this customer" sounds simple. An approximate index does not know the
filter. It returns its 40 best rows, the filter is applied to those, and often fewer than ten are left. There
is no error. This project reproduces that in Python and on a real Postgres, and compares the ways around it.

## Run it

```
uv run python 03-filtered-vector-search/demo.py       # Python, about 20 seconds
uv run pytest 03-filtered-vector-search

# against your own Postgres with pgvector (it creates and drops a table called items)
DATABASE_URL=postgresql://... uv run --group postgres python 03-filtered-vector-search/postgres_check.py
```

## Result on Postgres 17

50,000 synthetic rows, 50 queries, 10 rows wanted, measured in CI. "Recall" is the share of the true ten.

PGTABLE

pgvector 1.0.0 (8 December 2026) switched iterative scans on for HNSW: the index is asked for more rows until
ten pass the filter. The check confirms it: `hnsw.iterative_scan` is `off` in 0.8.7 and `strict_order` in 1.0.0
when nobody sets it.

It does not solve everything. In the last filter, all matching rows are far away from the query. There the scan
reaches its limits (`hnsw.max_scan_tuples` and memory) before it has ten rows. With higher limits it returned
ten, but mostly not the nearest ten. In strict order, a row that turns up late and is nearer than the last one is
dropped.

What worked best was the plainest option. An ordinary B-tree on the filter column let Postgres fetch the few
matching rows and sort them exactly. For the 10 percent filter the planner kept using HNSW.

## Result in Python

`demo.py` builds a small HNSW index from scratch over 5,000 rows, so you can count the work. "Distances" is
the number of vectors compared per query.

```
filter         method                      rows back  fewest  recall  distances
1.0% of rows   filter after the index            0.3       0    0.03        220
1.0% of rows   same, ef_search 400               3.4       0    0.34       1677
1.0% of rows   iterative, max 1000 rows          7.8       4    0.77       2922
1.0% of rows   iterative, max 20000 rows        10.0      10    0.94       3230
1.0% of rows   filter first, no index           10.0      10    1.00         44
1.0% of rows   index per filter value           10.0      10    1.00         45
```

A rule of thumb follows from the first line: rows back is about `ef_search` times the share of rows that match.
With 40 and 1 percent that is 0.4.

## Which one to use

- Few rows match: index the filter column and sort exactly.
- A handful of fixed values: one partial HNSW index for each.
- Many values, such as tenants: partition the table.
- Anything else: iterative scan, and measure recall, not only the number of rows.

## Limits

- The vectors are synthetic, with 32 numbers in 50 clusters. Real embeddings have more numbers and a different shape.
- HNSW uses random levels, so the Postgres figures change a little from run to run.
- The Python index is for learning. When it reaches its row limit it stops, while pgvector still returns the
  candidates it has left.
- Not covered: indexes that look at the filter while they walk the graph, as in
  [Qdrant](https://qdrant.tech/documentation/search/filtering/) or [ACORN](https://arxiv.org/abs/2403.04871).

## Sources

- [HNSW](https://arxiv.org/abs/1603.09320), Malkov and Yashunin
- [pgvector changelog](https://github.com/pgvector/pgvector/blob/master/CHANGELOG.md) and its notes on
  [filtering](https://github.com/pgvector/pgvector#filtering)
- [The default in the source of 1.0.0](https://github.com/pgvector/pgvector/blob/v1.0.0/src/hnsw.c)
