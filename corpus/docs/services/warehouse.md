# warehouse: service reference

The warehouse service loads platform data into the analytics warehouse every hour. It is owned by the Insights team.

## Error codes

### WHL-9901 schema changed

A column was renamed or changed type. Add the mapping, then load the missed hours.

### WHL-9904 partition late

An hourly partition did not arrive within 90 minutes. Look at the bus lag first.

### WHL-9909 cost guard

The query would read more than 2 TB. Filter on the partition column.

### WHL-9915 row count off

The load has 2 percent fewer rows than the source. The old partition stays in place until it is resolved.

### WHL-4102 load refused

The service account lost its role. Access reviews remove unused roles each quarter. Ask for it again.

### WHL-4120 load slow

An hourly load took more than 45 minutes. Check for a full reload that somebody started by hand.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `warehouse.max_scan_tb` | 2 | Data one query may read |
| `warehouse.load_every_min` | 60 | Time between loads |
| `warehouse.row_gap_pct` | 2 | Missing rows tolerated before a load is rejected |
| `warehouse.keep_raw_days` | 400 | How long raw events are kept |
| `warehouse.office_hours` | 07:00-19:00 | When the freshness target applies |
