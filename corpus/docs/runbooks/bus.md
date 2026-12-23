# bus: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

99.9 percent of events delivered within 2 seconds. Owner: Developer Platform.

## Depends on

The bus service calls: none. Check these before you dig in.

## Restarting

One broker at a time. Wait until no partition is short of copies.

## Scaling

Partitions can be added but never removed, and adding them breaks the order of events for a key.

## Common failure

A disk fills up because one topic keeps data for too long.

First action: Shorten that topic with bus trim TOPIC HOURS. Do not delete files by hand.

## Good to know

Events above 900 KB are refused. Store the body elsewhere and send a pointer.
