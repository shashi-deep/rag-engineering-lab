# ADR-24: Records are hidden first and erased later

## Status
Accepted.

## Context
Support deleted the wrong customer twice last year, and bringing the data back from a backup took a day each time. At the same time the law gives people the right to have their data erased, and hiding a row does not meet that right.

## Decision
A delete button hides the record. It can be brought back for 30 days. After that a nightly job erases it for good. A legal erasure request skips the waiting time: the data is erased within 72 hours, and only a number and a date stay behind to prove that it was done.

## Consequences
Each query must leave out hidden rows. This is done in a shared view, and services have no right to read the table under it. Copies in the search index and in the warehouse must be erased as well. The nightly job does not count as finished until both have confirmed.
