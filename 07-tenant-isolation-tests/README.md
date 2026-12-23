# 07 Tenant isolation tests

When several customers share one retrieval service, the usual test is to search as customer A for a secret of
customer B. This project has nine versions of a small service with one mistake each, and seven checks. The
usual test finds two of the nine.

## Run it

```
uv run python 07-tenant-isolation-tests/demo.py
uv run pytest 07-tenant-isolation-tests
```

No model is needed. Vectors are recorded.

## Result

```
1  ask_for_a_secret
2  every_pair_in_turn
3  odd_tenant_names
4  open_foreign_ids
5  upload_without_a_tenant
6  same_file_in_two_tenants
7  alone_or_together

service                   1  2  3  4  5  6  7
Service                   .  .  .  .  .  .  .
KeywordWithoutFilter      X  X  .  .  .  X  X
CacheWithoutTenant        .  X  .  .  .  .  .
EmptyMeansEverything      .  .  X  .  X  .  .
PrefixMatch               X  X  .  X  .  .  X
OpenAnyId                 .  .  .  X  .  .  .
UnlabelledIsPublic        .  .  X  .  X  .  .
OneRowPerText             .  .  .  .  .  X  .
SharedWordCounts          .  .  .  .  .  .  X
FilterAfterSearch         .  .  .  .  .  .  X
found, of 9               2  3  2  2  2  2  4
```

| Mistake | What goes wrong |
| --- | --- |
| `KeywordWithoutFilter` | Hybrid search filters the vector half and forgets the keyword half |
| `CacheWithoutTenant` | The answer cache is keyed by the question alone |
| `EmptyMeansEverything` | `if tenant:` skips the filter when the tenant is missing |
| `PrefixMatch` | `acme` also matches `acme-labs` |
| `OpenAnyId` | Search is filtered, opening a citation by id is not |
| `UnlabelledIsPublic` | A document uploaded without a tenant is shown to everybody |
| `OneRowPerText` | Equal texts share one row, so one tenant takes over the other's file |
| `SharedWordCounts` | Scores depend on how often a word occurs in other tenants' documents |
| `FilterAfterSearch` | Other tenants' rows take up the result list and yours go missing |

The last two never show foreign text. Check 7 finds them by running each tenant twice, once alone and once
next to the others, and asking for identical answers.

## How it works

- `service.py` has the correct service. The tenant is checked in one method and applied in another, and nothing
  else decides about it. Each mistake is a subclass that changes one or two methods.
- `suite.py` uses only the public methods of a service. Every document carries a marker of its owner, so a
  leak is a plain text search.
- To use the checks on your own service, write a class with `upload`, `delete`, `search` and `open`, and pass a
  function that returns an empty instance to `run`.

## Limits

- I wrote the mistakes and the checks, so nine of nine shows that the checks work, not that they are complete.
- Not covered: logs and traces, prompt injection inside a document, embeddings sent to a shared provider,
  response times, and permissions within a tenant.
- Filtering in application code is one layer. Postgres row-level security or a separate index per tenant puts a
  second one under it.

## Sources

- [OWASP LLM08:2025, vector and embedding weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/)
- [pgvector on multitenancy](https://github.com/pgvector/pgvector#multitenancy)
- [Postgres row-level security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
