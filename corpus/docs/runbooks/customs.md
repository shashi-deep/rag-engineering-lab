# customs: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

99 percent of declarations filed at least 2 hours before the vehicle leaves. Owner: Cross Border.

## Depends on

The customs service calls: addressbook, vault. Check these before you dig in.

## Restarting

Safe. Filing is idempotent for the same parcel and version.

## Scaling

Limited by the government gateway, which allows 10 open connections.

## Common failure

The government gateway has planned downtime that is announced only by email.

First action: Switch to paper mode with customs paper on. Depots then print three copies of the form.

## Good to know

The declared value must include the delivery price. Leaving it out is the most common reason for a fine.
