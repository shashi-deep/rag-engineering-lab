# 06 Incremental ingestion

A sync between a folder of documents and a vector index that leaves no old chunks behind, even if it is stopped
half way. Many ingestion scripts only add and overwrite. After documents are edited, renamed or deleted, their old
chunks stay in the index and keep turning up in answers. Two common versions of such scripts are included for
comparison.

## Run it

```
uv run python 06-incremental-ingestion/demo.py
uv run pytest 06-incremental-ingestion
```

No model is needed. The vectors are recorded.

## Result

38 documents. Between day one and day two a number changes, a section is removed, a file is renamed and a file is
deleted.

| Method | Chunks after day two | Stale |
| --- | --- | --- |
| Id is file name and position | 155 | 9 |
| Id is a hash of the text | 156 | 10 |
| Sync | 146 | 0 |

With hash ids, the old and the new rule are both found for the same question:

```
    How long do we hold on to pictures of people's doorsteps?
      ok    handbook/data-retention.md               "kept for 45 days only"
      STALE handbook/data-retention.md               "kept for 90 days only"
```

The sync is stopped twice and then runs through:

```
    day one   Report(embedded=151, reused=0, skipped_docs=0, deleted=0)
    crash before write 3: upsert chunk; 2 unpublished or old chunks, hidden from readers
    crash before write 9: upsert chunk; 9 unpublished or old chunks, hidden from readers
    day two   Report(embedded=0, reused=4, skipped_docs=36, deleted=16)
    once more Report(embedded=0, reused=0, skipped_docs=37, deleted=0)
    146 chunks, 0 stale
```

## How it works

The vector store and the manifest are two databases that cannot share a transaction, as in most setups.

1. Compare a hash of each document with the manifest. Skip the ones that have not changed.
2. Write the chunks of the new version next to the old ones. Texts that are already stored keep their vector, so
   without a crash day two needs one new embedding instead of 146.
3. Change one row in the manifest. From then on readers see the new version.
4. Delete everything the manifest does not point to. This also cleans up after an earlier crash.

If more than 20 percent of the indexed documents are missing from the source, the sync refuses to delete them. A
share that is not mounted looks the same as a folder that was emptied.

One test stops the sync before every single write in turn. After each stop, readers see each document in its old or
its new version and never a mix, and the next run ends in the right state. Another test kills the process without
any clean-up.

## Limits

- SQLite stands in for both stores. A remote vector store may show writes late, so wait until the new chunks can be
  read before step 3.
- A reader that loaded the manifest just before step 3 can miss a document if step 4 deletes its chunks at once.
  With real traffic, delay the deletion by a few minutes.
- One sync at a time. Two in parallel need a lock.
- The manifest tracks the text of the documents only. A change of the chunking or the embedding model needs a full
  re-index, see [04-embedding-upgrade-gate](../04-embedding-upgrade-gate).
- The whole source is listed on each run, which suits thousands of files and not millions.

## Sources

- The [LangChain indexing API](https://reference.langchain.com/python/langchain-core/indexing) solves the same
  problem with a record manager and clean-up modes, and is the better choice in a LangChain application.
