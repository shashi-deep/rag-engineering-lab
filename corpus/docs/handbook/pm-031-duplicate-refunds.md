# PM-031: Customers refunded twice after a replay

## Summary
On a Thursday afternoon 412 shoppers received the same refund two times. The total was 9,870 euros. Nobody lost data, and the ledger stayed balanced, because both refunds were valid journals with different keys. We noticed only when the bank balance of the refunds account fell below its usual line the next morning.

## What happened
An engineer replayed one day of events to repair a gap in the warehouse. The replay tool sends events to every reader of a topic unless one reader is named. The refund worker was one of those readers. It built its idempotency key from the event id, and the replay tool gives every event a new id. To the ledger, each replayed refund looked like a new one.

The replay ran for 38 minutes before it was stopped. It was stopped for a different reason: the engineer saw that the warehouse was already complete and cancelled the rest. If the full day had been sent, about 2,900 people would have been paid again.

## Why we did not see it sooner
The ledger alert looks for journals that do not balance. These did balance. The refund worker has a daily limit per customer but not a limit for the whole service. Finance compares totals once a week, on Monday, so the check that would have caught this was four days away.

## What we changed
The idempotency key for a refund is now made from the parcel number and the reason, never from the event id. The replay tool refuses to start unless one reader is named. The refund worker stops itself and pages Money Movement when it has paid out more than three times the amount of the same hour last week.

We did not ask shoppers to send the money back. Customer Care wrote to all 412 and said the second payment was our mistake and that they could keep it.
