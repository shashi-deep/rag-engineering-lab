# hookrelay: service reference

The hookrelay service delivers webhooks to customer systems and retries failed deliveries. It is owned by the Integrations team.

## Error codes

### HKR-7001 endpoint gone

The customer endpoint returned 410. The subscription is switched off. Tell the customer.

### HKR-7005 signature secret missing

No signing secret exists for the subscription. Create one in the portal. Nothing is sent without a signature.

### HKR-7011 retries exhausted

All 12 attempts failed over 24 hours. The event goes to the dead letter list, where it is kept for 14 days.

### HKR-7018 redirect not followed

The endpoint answered with a redirect. Redirects are never followed. The customer must register the final address.

### HKR-4102 endpoint refused

The customer endpoint closed the connection. Normal retry applies.

### HKR-4120 endpoint slow

The customer endpoint did not answer within 8 seconds. Counts as a failure and is retried.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `replay.max_inflight` | 64 | Replayed events allowed at the same time for one customer |
| `hook.max_attempts` | 12 | Delivery attempts before giving up |
| `hook.timeout_s` | 8 | Time allowed for the customer endpoint to answer |
| `hook.dead_letter_days` | 14 | How long failed events are kept |
| `hook.worker_share` | 0.05 | Largest part of the workers one customer can use |
