# parcelsearch: service reference

The parcelsearch service lets support staff and customers find a parcel by number, name or address. It is owned by the Visibility team.

## Error codes

### SRC-7701 query too broad

The search would match more than 10,000 parcels. Ask for a postcode or a date.

### SRC-7706 index behind

The index is more than 5 minutes behind the tracker. Check the indexer, then read the freshness panel.

### SRC-7712 field not searchable

The field is stored but not indexed. Phone numbers are left out on purpose.

### SRC-7720 shard missing

A shard has no live copy. Restore it from the nightly snapshot.

### SRC-4102 search refused

The user may not see parcels of this tenant. Working as intended.

### SRC-4120 search slow

The search took more than 5 seconds and was cut off. Results may be partial.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `search.max_hits` | 10000 | Largest result set before a search is refused |
| `search.freshness_alert_min` | 5 | Index delay that raises an alert |
| `search.shards` | 24 | Number of shards |
| `search.phonetic_names` | true | Match names by sound |
| `search.timeout_ms` | 5000 | Time after which a search is cut off |
