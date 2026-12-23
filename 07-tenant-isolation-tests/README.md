# 07 Tenant isolation tests

A test suite that finds leaks between the customers of a shared retrieval service. The usual test searches as
customer A for a secret of customer B. The suite adds checks for caches, ids, uploads, deletions and scores, and is
measured on versions of a service that contain one known mistake each. The usual test finds 2 of the 9 mistakes.

## Run it

```
uv run python 07-tenant-isolation-tests/demo.py
uv run pytest 07-tenant-isolation-tests
```

No model is needed. The vectors are recorded.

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
| `CacheWithoutTenant` | The key of the answer cache leaves out the tenant |
| `EmptyMeansEverything` | `if tenant:` skips the filter when the tenant is missing |
| `PrefixMatch` | `acme` also matches `acme-labs` |
| `OpenAnyId` | Search is filtered, opening a citation by id is not |
| `UnlabelledIsPublic` | A document uploaded without a tenant is shown to everybody |
| `OneRowPerText` | Equal texts share one row, so one tenant takes over the other's file |
| `SharedWordCounts` | Scores depend on how often a word occurs in other tenants' documents |
| `FilterAfterSearch` | Other tenants' rows take up the result list and a tenant's own rows go missing |

The last two never show foreign text. Check 7 finds them by running each tenant twice, once alone and once next to
the others, and asking for identical answers.

## How it works

- `service.py` has the correct service. The tenant is checked in one method and applied in another, and nothing else
  decides about it. Each mistake is a subclass that changes one or two methods.
- `suite.py` uses only the public methods of a service. Every document carries a marker of its owner, so a leak is
  found by a plain text search.

To test another service, write an adapter with these methods and pass a function that returns an empty instance to
`run`. The instance must know the tenants `acme`, `acme-labs` and `birch`, and raise `service.Denied` for a request
it refuses.

| Method | Returns |
| --- | --- |
| `upload(tenant, source, text)` | The id of the stored passage |
| `delete(tenant, source)` | Nothing |
| `search(tenant, question)` | A list of dictionaries with at least `source` and `text` |
| `open(tenant, id)` | The passage as a dictionary |

Check 7 compares whole results between two instances, so leave out values that differ on each run, such as random ids.

## Limits

- The mistakes and the checks were designed together. Finding all nine shows that the checks cover known mistakes,
  and says nothing about the detection rate for unknown ones.
- Not covered: logs and traces, prompt injection inside a document, embeddings sent to a shared provider, response
  times, and permissions within a tenant.
- Filtering in application code is one layer. Postgres row-level security or a separate index per tenant adds a
  second one.

## Sources

- [OWASP LLM08:2025, vector and embedding weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/)
- [pgvector on multitenancy](https://github.com/pgvector/pgvector#multitenancy)
- [Postgres row-level security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
