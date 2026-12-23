# labelpress: runbook

Use this page when an alert for the service fires. Keep it short and keep it correct.

## Service level

99 percent of labels rendered within 2 seconds. Owner: Fulfilment.

## Depends on

The labelpress service calls: rateshop, addressbook, depotsync. Check these before you dig in.

## Restarting

Safe. Half-rendered labels are discarded and rendered again from the parcel record.

## Scaling

CPU bound. Rendering one label takes about 70 milliseconds of a core.

## Common failure

Printers go quiet after a network change at a depot, because they keep an old address.

First action: Send the printer the command labelpress wake PRINTER, which makes it look up its address again.

## Good to know

Thermal printers silently ignore labels wider than 104 mm. No error reaches the service.
