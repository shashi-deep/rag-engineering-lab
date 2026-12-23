# routeplan: runbook

Written for somebody who has never worked on this service.

## Service level

All routes ready by 05:30 local time at each depot. Owner: Last Mile.

## Depends on

The routeplan service calls: addressbook, depotsync. Check these before you dig in.

## Restarting

Do not restart between 03:00 and 05:30 local time. A restart throws away the search so far.

## Scaling

Each depot is solved on one machine. A depot above 220 vans must be split in two.

## Common failure

The solver does not finish because someone added too many fixed time windows.

First action: Release the soft windows with routeplan relax DEPOT. Promised one-hour slots are kept.

## Good to know

Drivers may change the order of stops. The service learns the change after three identical days.
