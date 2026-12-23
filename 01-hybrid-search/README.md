# 01 Hybrid search

A comparison of keyword search, vector search, rank fusion and a router, measured per type of question. People
search internal documents by exact name (`LDG-4120`, `replay.max_inflight`) and in their own words ("can I undo
it?"). Keyword search handles the first well and vector search the second. The usual advice is to run both and
merge the results.

## Run it

```
uv run python 01-hybrid-search/demo.py
uv run pytest 01-hybrid-search
```

No model is needed. The vectors are recorded in `data/sections-768.npz`.

## Result

1,223 sections and 201 labelled questions. A question counts as answered if one of the first five sections holds
the complete answer.

| Recall@5 | Exact name (60) | Paraphrase (96) | Mixed (45) | All (201) |
| --- | --- | --- | --- | --- |
| BM25 | **1.00** | 0.20 | 0.93 | 0.60 |
| Vector | 0.58 | **0.58** | 0.98 | 0.67 |
| Rank fusion of both | 0.72 | 0.45 | 1.00 | 0.65 |
| Router | **1.00** | **0.58** | 0.98 | **0.80** |

Rank fusion avoids the worst case of each method. For exact names it is still clearly behind BM25 alone, and for
paraphrases it is behind vectors alone. When one list is right and the other is mostly noise, fusion mixes the
noise in.

The router is a single rule: if the question contains an identifier that exists in the index, use BM25, otherwise
use vectors.

```
query: LDG-4120
  bm25
    1. ledger: service reference > LDG-4120 unknown account  <- answer
    2. Incident log 2026-04 > INC-20507 ledger
    3. Incident log 2026-04 > INC-20519 ledger
  vector
    1. Release notes 2026 Q2 > ledger 3.5.1 (2026-05-26)
    2. Release notes 2026 Q3 > flagship 4.10.0 (2026-08-29)
    3. Incident log 2026-07 > INC-20980 ledger
```

## How it works

- `raglab/search.py` has BM25 with the common defaults (k1 1.2, b 0.75), exact vector search, and reciprocal rank
  fusion with the constant 60 from the original paper. No parameter was tuned on the questions.
- The tokenizer keeps `LDG-4120` as one token and also adds `ldg` and `4120`.
- `hybrid.py` has the four methods. Fusion merges the first 50 results of each list.
- The demo also prints recall@1, mean reciprocal rank and a 95 percent bootstrap interval.

## Limits

- The corpus, the questions and the labels are synthetic and were made together. The size of the gaps will differ
  on real data, and the mix of question types decides the "All" column.
- The router was designed for these three question types. A question that contains an identifier and also needs
  meaning still goes to BM25 alone.
- Only one embedding model was tested. A larger one, or a reranker after fusion, may change the order.
- With 96 paraphrases the interval for 0.58 is 0.48 to 0.68, so differences of a few points are not meaningful.

## Sources

- [Reciprocal rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf), Cormack, Clarke and Buettcher,
  SIGIR 2009
- [BM25 defaults in Lucene](https://lucene.apache.org/core/10_0_0/core/org/apache/lucene/search/similarities/BM25Similarity.html)
- [nomic-embed-text-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5), including the prefixes it expects
