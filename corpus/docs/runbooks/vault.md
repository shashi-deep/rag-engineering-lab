# vault: runbook

This page is for the person on call. Read the common failure first if you are in a hurry.

## Service level

99.99 percent of secret reads answered. Owner: Access.

## Depends on

The vault service calls: none. Check these before you dig in.

## Restarting

Needs three of five key holders to unseal it afterwards. Never restart it alone.

## Scaling

One active node and two standbys. Reads can go to a standby.

## Common failure

The vault seals itself after a host reboot and every service that starts afterwards fails.

First action: Page the key holders with vault summon. Three of them must each enter their part.

## Good to know

Running services keep working while the vault is sealed. Only new pods and renewals fail.
