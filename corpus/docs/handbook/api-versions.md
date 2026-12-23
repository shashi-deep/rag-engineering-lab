# Public API: versions and removal

## Versions
The version is a date in a header, for example 2026-03-01. A customer without the header gets the version that was current when their key was made, so old integrations do not break by surprise.

## What counts as breaking
Removing or renaming a field, making a limit stricter, or changing the meaning of a value is breaking. Adding a field is not. Customers must ignore fields that they do not know, and the test suite in the sandbox sends an extra random field to check that they do.

## Removing a version
A version lives for at least 24 months after its successor. Customers who still use it get an email at 12, 6, 3 and 1 months before the end. In the last month we switch the old version off for one hour each Tuesday, so that those who do not read email notice while there is still time.

Three customers have contracts with a longer period. Check the list before you switch off anything.

## Limits
Each key may send 50 requests per second. Short bursts are allowed. The answer header says how much is left and when it fills up again. Limits are raised for free if the customer explains the need. We say no only when polling is used in place of webhooks.
