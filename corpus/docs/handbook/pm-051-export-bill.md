# PM-051: One export cost as much as a normal month

## Summary
A scheduled report read the full history of scans every fifteen minutes for eleven days. The warehouse bill for the month was 2.1 times the usual amount. No customer was affected.

## What happened
A customer success manager copied a report to change its colours. The copy lost its date filter, because the filter was stored on the schedule and not on the report. The new schedule was set to fifteen minutes, probably by a slip in a dropdown that lists minutes before hours.

## Detection
The cloud budget alert is monthly and fires at 80 percent. It fired on day eleven. The cost guard did not help, since each query stayed just under its limit. It was the number of queries that hurt.

## Changes
Each report has a daily budget now, and a report that reaches it waits until the next day. A report without a date filter cannot be scheduled. Spending is compared with the same weekday of the previous week, and a jump of more than 30 percent sends a message to the owner before lunch.

The manager was thanked for reporting the odd colours that led us to the copy.
