# gateway: service reference

The gateway service terminates public API traffic, checks API keys and applies rate limits. It is owned by the Edge team.

## Error codes

### GTW-1003 missing api key

The request had no Authorization header or the header was empty. Ask the caller to send the key as a bearer token.

### GTW-1007 key not active yet

The key was created less than 60 seconds ago and has not reached every zone. Retry after one minute.

### GTW-1021 body too large

The request body is over 6 MB. Split the request or use the bulk upload endpoint.

### GTW-4102 upstream refused

The service behind the route closed the connection before sending a header. Check the target service, not the gateway.

### GTW-4120 upstream slow

The service behind the route did not send a first byte within 25 seconds. Look at the target service latency panel.

### GTW-5009 route table stale

The pod has not loaded a new route table for 10 minutes. Restart the pod and check the config watcher.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `edge.max_body_mb` | 6 | Largest request body accepted on ordinary routes |
| `edge.first_byte_timeout_s` | 25 | Time allowed for the target service to start answering |
| `edge.key_cache_s` | 60 | How long a verified API key is trusted without asking identity |
| `edge.burst_factor` | 3 | Multiple of the steady rate allowed for up to 10 seconds |
| `edge.log_sample_rate` | 0.05 | Share of successful requests written to the access log |
