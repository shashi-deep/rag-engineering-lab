# rateshop: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

95 percent of quotes returned within 800 milliseconds. Owner: Pricing.

## Depends on

The rateshop service calls: addressbook, flagship. Check these before you dig in.

## Restarting

Safe at any time. Quotes are recalculated and nothing is written to disk.

## Scaling

Limited by the slowest carrier, so adding pods rarely helps. Lower the carrier timeout instead.

## Common failure

One carrier answers slowly and every quote waits for it.

First action: Put the slow carrier on the bench list with the command rateshop bench CARRIER, which skips it for 20 minutes.

## Good to know

Quotes are held for 15 minutes. After that the price can change even if nothing else did.
