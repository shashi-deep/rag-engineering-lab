# addressbook: runbook

Written for somebody who has never worked on this service.

## Service level

99 percent of checks within 300 milliseconds. Owner: Pricing.

## Depends on

The addressbook service calls: none. Check these before you dig in.

## Restarting

Slow to start. Each pod loads 9 GB of postcode data and needs about 4 minutes before it is ready.

## Scaling

Memory bound. Add pods early in the morning, because they take minutes to load.

## Common failure

New pods are killed during loading because the memory limit is too low for a new data release.

First action: Raise the memory limit to 14 GB and pin the data release with addressbook pin RELEASE.

## Good to know

Flats and units are never corrected automatically. A wrong flat number is passed through as the customer typed it.
