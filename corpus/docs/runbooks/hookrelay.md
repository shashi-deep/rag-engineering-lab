# hookrelay: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

99 percent of first delivery attempts within 10 seconds of the event. Owner: Integrations.

## Depends on

The hookrelay service calls: bus, vault. Check these before you dig in.

## Restarting

Safe. Attempts in flight are repeated, so customers can see a duplicate.

## Scaling

Scales on queue age. One slow customer can only use 5 percent of the workers.

## Common failure

A large customer returns errors and the retry queue fills up.

First action: Trip the breaker for that customer with hookrelay trip CUSTOMER. Events are kept and sent when it is closed again.

## Good to know

The signature covers the raw body. Customers who parse and re-serialise the JSON first will see it fail.
