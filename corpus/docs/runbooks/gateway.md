# gateway: runbook

Use this page when an alert for the service fires. Keep it short and keep it correct.

## Service level

99.95 percent of requests answered without a 5xx, measured over 28 days. Owner: Edge.

## Depends on

The gateway service calls: identity, flagship. Check these before you dig in.

## Restarting

Drain one zone at a time. A full restart drops about 90 seconds of long-poll connections.

## Scaling

Scales on open connections, not CPU. Each pod holds 12,000 connections before it refuses new ones.

## Common failure

Requests pile up when identity is slow, because key checks are not cached for new keys.

First action: Turn on the flag edge-key-cache-long, which stretches the key cache from 1 minute to 30.

## Good to know

The gateway answers health checks from a separate port, so a pod can look healthy while its public listener is full.
