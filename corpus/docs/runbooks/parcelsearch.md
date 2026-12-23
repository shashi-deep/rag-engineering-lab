# parcelsearch: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

99 percent of searches within 500 milliseconds. Owner: Visibility.

## Depends on

The parcelsearch service calls: tracker. Check these before you dig in.

## Restarting

One node at a time. Wait for green before the next one.

## Scaling

Add replicas for more searches and shards for more parcels. Shards cannot be changed without a rebuild.

## Common failure

New parcels cannot be found because the indexer has stopped quietly.

First action: Compare the newest parcel in the index with the newest in the tracker using parcelsearch freshness.

## Good to know

Names are matched by sound as well as spelling, so a search for Meyer also finds Maier.
