# tracker: runbook

Written for somebody who has never worked on this service.

## Service level

95 percent of scans visible to customers within 60 seconds. Owner: Visibility.

## Depends on

The tracker service calls: bus, depotsync. Check these before you dig in.

## Restarting

Safe, but each consumer re-reads the last 5 minutes. Expect a short burst of duplicate scans, which are dropped.

## Scaling

One consumer per bus partition. There are 48 partitions, so more than 48 pods sit idle.

## Common failure

Lag grows when one carrier sends a day of scans in one file.

First action: Move that carrier to the slow lane with tracker lane CARRIER slow, so that other carriers keep flowing.

## Good to know

Scan times are taken from the scanner clock. A scanner with a wrong clock can place a delivery before its collection.
