# 04 Embedding upgrade gate

A check that detects when an index and its embedding model no longer belong together, and a gate that compares an
upgraded index with the current one before it goes live. If the model or one of its settings changes and the index
is not rebuilt, search keeps running as long as the vectors have the same length, but the results are wrong.

## Run it

```
uv run python 04-embedding-upgrade-gate/demo.py
uv run pytest 04-embedding-upgrade-gate
```

No model is needed. The vectors are recorded.

## Changes that raise no error

| What changed | Recall@5 | Found by |
| --- | --- | --- |
| Nothing | 0.67 | |
| Client lost the query prefix | 0.66 | settings, canaries |
| Client uses another model, also 768 numbers | 0.02 | settings, canaries |
| Server swapped the model behind the same name | 0.02 | canaries only |
| Re-indexing job stopped half way | 0.35 | row stamps only |

The lost prefix shows why an overall score is not enough. The total barely moves, but recall for exact names falls
from 0.58 to 0.45 while paraphrases rise from 0.58 to 0.64.

Three checks run when a client opens the index:

1. Settings: the model name, the vector length and both prefixes are stored with the index and compared.
2. Canaries: five fixed sentences were embedded when the index was built. They are embedded again and compared.
   Below a cosine of 0.999 the index refuses to open.
3. Row stamps: every row carries the fingerprint of its embedder, so a mixed index is visible.

## Upgrades

A candidate index is built next to the old one. Both answer the same 201 questions. The alias moves only if no
question type loses more than 0.05.

```
word-hash, 768 numbers per vector
    identifier 0.58 -> 0.95   lost  2, gained 24   ok
    paraphrase 0.58 -> 0.17   lost 45, gained  5   WORSE
    mixed      0.98 -> 0.84   lost  7, gained  1   WORSE
    refused, searches go to nomic-768

nomic-256, 256 numbers per vector
    identifier 0.58 -> 0.52   lost  6, gained  2   WORSE
    paraphrase 0.58 -> 0.49   lost 13, gained  4   WORSE
    mixed      0.98 -> 0.98   lost  0, gained  0   ok
    refused, searches go to nomic-768

nomic-512, 512 numbers per vector
    identifier 0.58 -> 0.57   lost  3, gained  2   ok
    paraphrase 0.58 -> 0.57   lost  3, gained  2   ok
    mixed      0.98 -> 0.98   lost  0, gained  0   ok
    switched, searches go to nomic-512
```

## Limits

- The second embedder is a simple word-hash model: words hashed into a vector of the same length, with no
  knowledge of meaning. Two neural models would not match either, but the exact numbers would differ.
- The server swap is simulated by a client that reports the old name. Asking the same local server for the canaries
  twice gave a cosine of 1.000. Other hardware or batching may give slightly less, so the limit of 0.999 is a
  starting point.
- A drop of 0.05 is 3 of 60 questions. A larger question set would allow a tighter limit.
- The alias is a file here. Elasticsearch, OpenSearch and Qdrant have aliases, and in Postgres a view does the same.

## Sources

- [nomic-embed-text-v1.5 model card](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5): the prefixes, and how
  to shorten its vectors
- [Matryoshka representation learning](https://arxiv.org/abs/2205.13147), the training method that makes shortening
  possible
