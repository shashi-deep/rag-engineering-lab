# rag-engineering-lab

Benchmarks and test harnesses for the retrieval part of RAG systems. They measure how well search finds the
right passage, and what breaks when the index, the embedding model or the documents change.

| Project | Problem | Result |
| --- | --- | --- |
| [01 Hybrid search](01-hybrid-search) | Keyword and vector search fail on different questions | A router that picks one method per question reached recall@5 of 0.80, above rank fusion and either method alone |
| [02 Chunking benchmark](02-chunking-benchmark) | Comparing strategies by number of chunks favours large chunks | With the same number of tokens, sections clearly beat 300-word windows |
| [03 Filtered vector search](03-filtered-vector-search) | A filter applied after an approximate index returns too few rows | Reproduced in Python and on Postgres with pgvector 0.8.7 and 1.0.0, with the alternatives measured |
| [04 Embedding upgrade gate](04-embedding-upgrade-gate) | Another embedding model breaks search without an error | Stored test sentences detect the change, and an upgrade goes live only if no question type loses more than 0.05 in recall |
| [05 RAG evaluation in CI](05-rag-eval-in-ci) | A prompt or retrieval change lowers answer quality unnoticed | A gate with recorded model answers fails the build and names the score that dropped |
| [06 Incremental ingestion](06-incremental-ingestion) | Edited and deleted documents stay in the index | A sync that leaves no stale chunks, also after a crash at any write |
| [07 Tenant isolation tests](07-tenant-isolation-tests) | One customer can see data of another | The usual cross-tenant query finds 2 of 9 seeded mistakes, the full suite finds all of them |

## Run it

You need [uv](https://docs.astral.sh/uv/). No model, API key or database is required.

```
uv sync
uv run python 01-hybrid-search/demo.py    # every project has a demo.py
uv run pytest 01-hybrid-search            # and its own tests
```

Embeddings and model answers were recorded with a local model and are stored in the repository. A text that was
never recorded raises an error. To record new ones, run LM Studio or another server with the same API and set
`RAGLAB_LIVE=1`.

CI runs every demo and test on Linux. It also runs project 03 against Postgres with pgvector 0.8.7 and 1.0.0.

## Layout

| Path | Content |
| --- | --- |
| `01-hybrid-search/` to `07-tenant-isolation-tests/` | One project each: README, code, `demo.py` and tests |
| `raglab/` | Shared code: corpus loader, recorded embeddings, BM25, vector search, rank fusion, metrics |
| `corpus/` | The documents, the labelled questions and the script that renders them |
| `data/` | Recorded vectors |

## The corpus

Projects 01, 02, 04, 05 and 06 use a synthetic corpus: the operations handbook, error codes, runbooks, incident
logs and release notes of Tarnwick, a fictional parcel company. It has 94 documents and 216 questions, of which
201 have a labelled answer and 15 have none. Projects 03 and 07 use synthetic data of their own.

- `corpus/docs/handbook` holds 38 pages of postmortems, decisions and policies.
- `corpus/build_corpus.py` renders the service references, runbooks, incident logs and release notes from
  `corpus/source/services.toml` with a fixed seed.
- 60 questions contain an exact name, 96 use everyday words and 45 are in between. Each answerable question is
  labelled with the exact range of characters that answers it.

The corpus contains the overlaps that make internal documents hard to search. Twenty runbooks share the same
structure, `4102` exists as an error in every service, and 600 incident notes mention error codes without
explaining them.

## Scope and limits

- The documents, the questions and the labels are synthetic and were made together, not by independent
  annotators. The scores describe this corpus only.
- All embeddings come from [nomic-embed-text-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5), and
  all answers in project 05 from Ministral 3 3B. Both ran locally in LM Studio. Larger models were not tested.
- The projects cover retrieval and its operation. Answer generation appears only in project 05.

## Licence

MIT, including the corpus and the questions.
