# claimsdesk: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

90 percent of claims decided within 5 working days. Owner: Customer Care.

## Depends on

The claimsdesk service calls: tracker, ledger. Check these before you dig in.

## Restarting

Safe. Work in progress is saved every 10 seconds.

## Scaling

People are the limit here, not machines.

## Common failure

Claims pile up after a depot incident because each one asks for the same evidence.

First action: Open a group claim with claimsdesk group INCIDENT. Evidence is then shared between all claims in it.

## Good to know

A parcel counts as lost after 10 days without a scan inside the country and 25 days abroad.
