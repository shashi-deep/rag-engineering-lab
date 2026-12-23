# PM-034: Webhook storm after a customer outage

## Summary
A marketplace customer was down for five hours. When its servers came back, our retries reached it all at once and took it down again. This happened three times in one evening. Other customers got their events up to 40 minutes late.

## Timeline
At 16:10 the customer began to answer with server errors. At 21:05 it recovered. Within two minutes we sent 310,000 waiting events, and it failed again at 21:08. The same pattern repeated at 21:50 and 22:35. At 22:50 the engineer on call tripped the breaker by hand and let the backlog out slowly.

## Causes
Every retry was planned at a fixed delay after the first attempt, so all events that failed in the same minute came back in the same minute. There was no random spread. The limit per customer counted open connections and not events per second, and this customer accepted connections quickly and then answered with errors.

The delay for others came from shared workers. One customer could take all of them at that time.

## Changes
Retry times now include up to 40 percent random spread. A recovering customer gets a slow start: one event per second, doubling every minute as long as answers are good. No customer can use more than one twentieth of the workers.

We also added a page in the portal where customers can see their own backlog and choose to skip it. Two customers have asked for a way to receive only the newest event per parcel. That is on the list but has no date.
