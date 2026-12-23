# ADR-15: Callers must send an idempotency key when money moves

## Status
Accepted.

## Context
Mobile clients on poor networks send the same request again when the answer does not arrive. For a quote this is harmless. For a payment it is not.

## Decision
Any request that moves money must carry a key chosen by the caller. The first request with a key is carried out and its answer is stored. Later requests with the same key get the stored answer. If the same key comes with a different body, the request is refused, because that is a bug in the caller and hiding it helps nobody.

Keys are remembered for 35 days. This covers a monthly billing cycle plus a few days of slack.

## Consequences
The key must describe the intention, for example "refund parcel X because of damage", and not the attempt. A random value made at the time of sending defeats the purpose. We learned this the hard way in PM-031.
