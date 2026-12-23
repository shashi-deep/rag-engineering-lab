# addressbook: service reference

The addressbook service checks and corrects postal addresses before a label is printed. It is owned by the Pricing team.

## Error codes

### ADB-9001 postcode unknown

The postcode is not in the current data release. New housing estates can take a quarter to appear. Accept it by hand.

### ADB-9004 ambiguous street

Several streets match. The caller must show the choices to the user.

### ADB-9010 point delivery only

The address is a parcel locker and the service needs a signature. Pick another service.

### ADB-9017 data release too old

The loaded postcode data is more than 100 days old. Run the data refresh job.

### ADB-4102 lookup refused

The caller has no quota left for today. Quotas reset at midnight UTC.

### ADB-4120 lookup slow

The check took more than 2 seconds. The label is printed with the address as typed.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `address.max_data_age_days` | 100 | Oldest postcode data allowed |
| `address.min_match_score` | 0.82 | Score needed to correct an address without asking |
| `address.daily_quota` | 200000 | Checks allowed per caller per day |
| `address.memory_limit_gb` | 12 | Memory limit for a pod |
| `address.fallback_ms` | 2000 | Time after which the typed address is used as it is |
