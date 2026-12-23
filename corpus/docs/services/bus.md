# bus: service reference

The bus service moves events between services. It is owned by the Developer Platform team.

## Error codes

### BUS-2701 event too large

The event is above 900 KB. Send a pointer to the body.

### BUS-2704 topic unknown

The topic does not exist. Topics are never created by accident. Add it to the topic list and get a review.

### BUS-2709 too few copies

Fewer than two copies of a partition are in sync. Writes stop on purpose. Bring the broker back.

### BUS-2715 schema not compatible

The new event schema breaks existing readers. Add fields, do not rename them.

### BUS-4102 write refused

The producer may not write to this topic. Ask the topic owner.

### BUS-4120 write slow

A write took more than 500 milliseconds. Look for a broker with a busy disk.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `bus.max_event_kb` | 900 | Largest event accepted |
| `bus.keep_hours` | 168 | How long events are kept by default |
| `bus.min_in_sync` | 2 | Copies that must confirm a write |
| `bus.max_partitions` | 96 | Most partitions for one topic |
| `bus.disk_alert_pct` | 75 | Disk use that raises an alert |
