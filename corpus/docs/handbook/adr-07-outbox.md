# ADR-07: Publish events through an outbox table

## Status
Accepted. Used by ledger, claimsdesk, depotsync and payout.

## Context
Services write to their database and then publish an event. When the process dies between the two steps, the database has the change and nobody hears about it. We counted 31 such cases in one quarter. Publishing first and writing second gives the opposite problem, an event about something that never happened, which is worse.

## Decision
A service writes the event to a table in the same transaction as the change. A small relay reads the table and publishes. If the relay dies after publishing and before marking the row, the event goes out a second time. Readers must therefore cope with repeats.

We looked at reading the database log directly. It would avoid the extra table, but it ties the shape of our events to the shape of our tables, and it needs rights that we do not want to hand out.

## Consequences
Events arrive about 200 milliseconds later than before. The table must be cleaned: rows older than three days are removed at night. The order is kept per record, not across records.
