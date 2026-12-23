# The sandbox for partners

## What it is
The sandbox is a full copy of the platform with invented parcels. No carrier is contacted and no money moves. Keys start with test_ and do not work in production, and the other way round.

## Making things happen
Special postcodes trigger special results. TE5 1OK is delivered after two minutes. TE5 1NO is refused at the door. TE5 1LS is never scanned and is reported as lost after ten minutes, not ten days. This lets partners test the sad cases, which they otherwise forget.

## Limits
The sandbox is wiped on the first Sunday of each month. It has no promise about uptime and nobody is paged for it at night. It allows 5 requests per second. Do not run load tests against it. Ask for a private copy, which is free for a week.

## Going live
Before a partner gets a production key, they must show us four things in the sandbox: a label, a cancelled label, a webhook with a checked signature, and correct behaviour when we answer that they are sending too fast. The check is a call of 30 minutes.
