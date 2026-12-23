# ADR-11: Split the scan table by month

## Status
Accepted.

## Context
The table with parcel scans has 9 billion rows. Deleting old rows took longer each night and in the end ran into the working day. The space was not given back to the disk either.

## Decision
The table is split by the month in which the scan was received. Old months are detached and dropped, which takes seconds. We use the month of receipt and not the month of the scan, since a scanner with a wrong date would otherwise ask for a partition that does not exist.

## Consequences
A query without a date reads every month and is slow. Code review looks for this. A job creates the partitions for the next three months, and an alert fires if fewer than two empty ones are left. The unique rule on scan ids holds only inside a month, so a repeat that arrives a month later is not caught by the database.
