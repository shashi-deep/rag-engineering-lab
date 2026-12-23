# ledger: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

No unbalanced journal ever, and 99.9 percent of postings within 1 second. Owner: Money Movement.

## Depends on

The ledger service calls: bus, vault. Check these before you dig in.

## Restarting

Allowed only between closing runs. Never restart from 23:30 to 00:45 UTC while the day is being closed.

## Scaling

Single writer per currency. Do not add writers. Add a currency shard instead.

## Common failure

Posting stops for a currency because one malformed journal blocks the queue.

First action: Park the journal with ledger park JOURNAL_ID. The rest of the queue continues and Finance reviews it in the morning.

## Good to know

The ledger never updates a row. A mistake is fixed by posting a reversing journal the same day.
