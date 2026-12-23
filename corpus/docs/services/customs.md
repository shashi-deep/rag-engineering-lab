# customs: service reference

The customs service prepares customs declarations for parcels that leave the customs union. It is owned by the Cross Border team.

## Error codes

### CUS-3301 commodity code invalid

The goods code is not in this year's tariff. Codes change every January. Search the new tariff for the replacement.

### CUS-3307 value missing delivery price

The declared value equals the goods value exactly. Add the delivery price and file again.

### CUS-3312 sender not registered

The sender has no import and export number. The sender must apply for one. It takes about 3 working days.

### CUS-3320 declaration superseded

A newer version of the declaration exists. Use the newer one. Nothing to do.

### CUS-4102 declaration refused

The authority rejected the declaration. Read the reason code from the authority. Parcels wait in the bonded cage.

### CUS-4120 authority slow

No answer from the authority within 15 minutes. Do not file again. A second filing is treated as a new declaration.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `customs.gateway_connections` | 10 | Open connections allowed to the government gateway |
| `customs.answer_wait_minutes` | 15 | How long to wait for the authority before alerting |
| `customs.paper_copies` | 3 | Copies printed in paper mode |
| `customs.file_before_hours` | 2 | Target time between filing and departure |
| `customs.tariff_year` | 2026 | Tariff in use |
