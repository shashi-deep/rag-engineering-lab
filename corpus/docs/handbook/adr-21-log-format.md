# ADR-21: Logs are structured and short-lived

## Status
Accepted.

## Context
Free text logs were easy to write and hard to search. Storage for logs cost more than the databases. Some lines held names and addresses, which nobody had intended.

## Decision
A log line is a set of named fields. The field list is shared and a new field needs a review. Personal details are not allowed in any field. A filter at the collector removes things that look like an email address or a phone number, but it is a safety net and not a permission.

Ordinary logs are kept for 14 days. Audit logs are a separate stream and are kept for two years.

## Consequences
Anyone who needs to look further back than two weeks must use metrics or the warehouse. Debug lines are off in production and can be turned on for one service for at most an hour, after which they switch off by themselves.
