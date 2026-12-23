# rag-engineering-lab

Seven small projects on running retrieval for language models: how good the search is, and what goes wrong
when the index, the model or the documents change.

Five of them share one synthetic corpus: the operations handbook, error codes, runbooks, incident logs and
release notes of Tarnwick, a parcel company that does not exist. It has 94 documents and 216 questions, of
which 201 have a labelled answer and 15 have none. Projects 03 and 07 use small synthetic data of their own.

| Project | Problem | Result |
| --- | --- | --- |
| [01 Hybrid search](01-hybrid-search) | Keyword and vector search fail on different questions | Rank fusion found 65 percent of answers in the top 5, a simple router 80 percent |
| [02 Chunking benchmark](02-chunking-benchmark) | Comparing by number of chunks favours big ones | With 500 tokens each, 300-word windows found 42 percent, sections 72 |
| [03 Filtered vector search](03-filtered-vector-search) | A filter after the index returns too few rows | 0.4 of 10 rows with pgvector 0.8.7, all 10 with the 1.0.0 default, but not always the right 10 |
| [04 Embedding upgrade gate](04-embedding-upgrade-gate) | Another embedder breaks search without an error | Recall fell from 0.67 to 0.02; stored test sentences notice it |
| [05 RAG evaluation in CI](05-rag-eval-in-ci) | A small change makes answers worse and nobody notices | Removing keyword search cut correct answers from 63 to 47 percent; the gate fails that build |
| [06 Incremental ingestion](06-incremental-ingestion) | Edited and deleted documents stay in the index | 9 stale chunks after one day of edits, none with the sync, also after a crash |
| [07 Tenant isolation tests](07-tenant-isolation-tests) | One customer can see data of another | The usual test finds 2 of 9 mistakes, seven checks find all |

## Run it

You need [uv](https://docs.astral.sh/uv/). No model, no API key and no database.

```
uv sync
uv run python 01-hybrid-search/demo.py    # every project has a demo.py
uv run pytest 01-hybrid-search            # and its own tests
```

Embeddings and model answers were recorded once with a local model and are stored in the repo. A text
that was never recorded raises an error. To record again, run LM Studio or another server with the same API
and set `RAGLAB_LIVE=1`.

CI runs every demo and test on Linux. It also runs project 03 against Postgres with pgvector 0.8.7 and 1.0.0.

## The corpus

- `corpus/docs/handbook` was written for this repo: 38 pages of postmortems, decisions and policies.
- `corpus/build_corpus.py` renders the service references, runbooks, incident logs and release notes from
  `corpus/source/services.toml` with a fixed seed.
- 60 questions contain an exact name, 96 use everyday words, 45 are in between. Each answerable question is
  labelled with the exact range of characters that answers it.

It was made to be difficult in ordinary ways. Twenty runbooks look almost the same, `4102` exists as an error
in every service, and 600 incident notes mention the same codes without explaining them.

The questions and the documents have the same author, and the numbers here describe this corpus only. The method
should carry over to other data. The scores will not.

## Models

- Embeddings: [nomic-embed-text-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5)
- Answers in project 05: Ministral 3 3B

Both ran in LM Studio on a laptop.

## Licence

MIT, including the corpus and the questions.
