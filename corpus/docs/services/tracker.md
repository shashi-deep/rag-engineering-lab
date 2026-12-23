# tracker: service reference

The tracker service takes in scan events from carriers and depots and builds the parcel timeline. It is owned by the Visibility team.

## Error codes

### TRK-1101 unknown parcel

A scan arrived for a number that was never issued. Held for 48 hours in case the parcel record arrives late, then dropped.

### TRK-1108 scan out of order

A scan is older than one already shown. It is stored and the timeline is sorted again. No action needed.

### TRK-1115 duplicate scan

The same scan was received twice. Dropped. Alert only if the share is above 20 percent.

### TRK-1130 carrier file unreadable

The nightly file from a carrier failed to parse. Ask the carrier to send it again and attach the first bad line.

### TRK-4102 consumer evicted

The consumer took too long and the bus gave its partition away. Lower tracker.batch_size.

### TRK-4120 timeline write slow

Writing the timeline took more than 3 seconds. Check for a hot parcel with thousands of scans.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `tracker.batch_size` | 500 | Scans handled in one go by a consumer |
| `tracker.orphan_hold_h` | 48 | How long a scan for an unknown parcel is held |
| `tracker.reread_minutes` | 5 | Overlap read again after a restart |
| `tracker.max_clock_skew_min` | 10 | Largest accepted gap between scanner time and server time |
| `tracker.slow_lane_share` | 0.1 | Part of capacity kept for the slow lane |
