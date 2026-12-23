# flagship: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

99.99 percent of flag reads answered from local memory. Owner: Developer Platform.

## Depends on

The flagship service calls: none. Check these before you dig in.

## Restarting

Safe. Services keep the last flags they saw for as long as they run.

## Scaling

Reads never reach the server. Only changes do.

## Common failure

A flag change does not reach some pods because their stream has dropped.

First action: Look for pods with an old flag version using flagship versions, then restart those pods only.

## Good to know

A flag with no owner is deleted after 120 days without a change.
