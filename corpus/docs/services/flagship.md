# flagship: service reference

The flagship service serves feature flags to every service. It is owned by the Developer Platform team.

## Error codes

### FLG-1201 flag unknown

The code asks for a flag that does not exist. The default in the code is used. Create the flag or remove the call.

### FLG-1204 flag stale

A pod has flags older than 10 minutes. Restart that pod.

### FLG-1209 rollout too fast

The change would move more than 25 percent of tenants in one step. Split it into smaller steps or ask the release captain.

### FLG-1215 owner missing

The flag has no owner. Set one before the cleanup job deletes it.

### FLG-4102 change refused

Changes are blocked during a freeze. Ask the release captain for an exception.

### FLG-4120 stream slow

The change stream is more than 60 seconds behind. Pods still work with the old values.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `flags.max_step_pct` | 25 | Largest part of tenants moved in one step |
| `flags.stale_minutes` | 10 | Age at which a pod reports old flags |
| `flags.unowned_days` | 120 | Days before a flag without an owner is deleted |
| `flags.stream_alert_s` | 60 | Delay of the change stream that raises an alert |
| `flags.audit_days` | 730 | How long flag changes are kept in the audit log |
