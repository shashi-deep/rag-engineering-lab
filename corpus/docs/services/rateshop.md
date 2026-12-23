# rateshop: service reference

The rateshop service collects delivery quotes from carriers and returns the cheapest valid one. It is owned by the Pricing team.

## Error codes

### RTS-2001 no carrier covers route

Every carrier declined the origin and destination pair. Check the postcode and the weight, then look at the carrier coverage table.

### RTS-2014 quote expired

The label was requested more than 15 minutes after the quote. Ask for a new quote.

### RTS-2033 weight above limit

The parcel is heavier than 31.5 kg. Send it through the freight product.

### RTS-2041 currency not offered

The carrier does not sell in the requested currency. Quote in the carrier's home currency and convert.

### RTS-4102 carrier declined

The carrier answered with a business refusal, such as an embargo. Read the carrier reason field. Do not retry.

### RTS-4120 carrier timed out

The carrier did not answer within its own time budget. The quote is built without that carrier.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `quote.ttl_minutes` | 15 | How long a quoted price is honoured |
| `quote.carrier_timeout_ms` | 450 | Time allowed for each carrier to answer |
| `quote.max_weight_kg` | 31.5 | Heaviest parcel that can be quoted as a parcel |
| `quote.bench_minutes` | 20 | How long a benched carrier is skipped |
| `quote.min_carriers` | 2 | Fewest carrier answers needed before returning early |
