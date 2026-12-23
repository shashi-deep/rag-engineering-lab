# payout: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

Every weekly run finishes before 14:00 UTC on Tuesday. Owner: Money Movement.

## Depends on

The payout service calls: ledger, vault. Check these before you dig in.

## Restarting

Safe between runs. During a run, use payout pause first, or the bank file is written twice.

## Scaling

Not a scaling problem. A run touches about 140 carriers.

## Common failure

The bank rejects the file because a carrier changed its account details.

First action: Hold that carrier with payout hold CARRIER and send the file again without it.

## Good to know

Runs above 250,000 euros need a second approver. The approval lapses after 4 hours.
