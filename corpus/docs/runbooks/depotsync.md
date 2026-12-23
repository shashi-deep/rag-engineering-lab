# depotsync: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

Handhelds no more than 5 minutes behind while the depot is online. Owner: Last Mile.

## Depends on

The depotsync service calls: bus, identity. Check these before you dig in.

## Restarting

Safe. Handhelds keep 24 hours of work on the device.

## Scaling

Sized by depots, not parcels. One pod serves 30 depots.

## Common failure

A depot loses its line and handhelds fall behind.

First action: Ask the depot to plug in the mobile router from the red cabinet. It has enough data for two days.

## Good to know

If two handhelds edit the same parcel offline, the later scan wins, and the earlier one is kept in the audit trail.
