# depotsync: service reference

The depotsync service copies parcels and scans between depot handhelds and the platform. It is owned by the Last Mile team.

## Error codes

### DPS-1401 handheld too old

The app version is more than 2 releases behind. Update the device before it can sync.

### DPS-1406 device not enrolled

The handheld is not in the device list. Enrol it with the depot code.

### DPS-1412 storage full

The handheld holds more than 24 hours of unsent work. Bring it to the depot network now or work is lost.

### DPS-1420 clock wrong

The handheld clock is more than 10 minutes off. Turn on network time.

### DPS-4102 sync refused

The depot certificate has expired or was revoked. Issue a new certificate from the vault.

### DPS-4120 sync slow

A sync took more than 60 seconds. Usually photos. Set the photo quality to low.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `depot.sync_interval_s` | 30 | How often a handheld syncs |
| `depot.offline_hours` | 24 | Work a handheld can hold without a connection |
| `depot.photo_quality` | medium | Quality of proof of delivery photos |
| `depot.min_app_age_releases` | 2 | How many releases behind a handheld may be |
| `depot.cert_days` | 90 | Lifetime of a depot certificate |
