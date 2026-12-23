# identity: runbook

Use this page when an alert for the service fires. Keep it short and keep it correct.

## Service level

99.99 percent of token checks answered. Owner: Access.

## Depends on

The identity service calls: vault. Check these before you dig in.

## Restarting

One pod at a time, with 60 seconds between pods. Sessions survive because they are kept in the database.

## Scaling

Token checks are cheap. Password checks are not: each one uses about 250 milliseconds of a core on purpose.

## Common failure

A burst of password logins uses all the CPU and token checks slow down with it.

First action: Shift password logins to their own pool with the flag identity-split-login.

## Good to know

Tokens last 20 minutes. Removing someone's access takes effect only when the current token runs out, unless you also revoke it.
