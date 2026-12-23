# ledger: service reference

The ledger service records every charge, refund and adjustment as double-entry journals. It is owned by the Money Movement team.

## Error codes

### LDG-4100 period closed

The journal is dated in a month that Finance has closed. Post it with today's date and quote the original month in the note.

### LDG-4102 journal not balanced

Debits and credits in the journal differ. Nothing was written. Fix the producer and send it again.

### LDG-4105 duplicate journal

A journal with the same idempotency key exists already. Treat it as success.

### LDG-4120 unknown account

The journal names an account that is not in the chart of accounts. Finance must open the account first.

### LDG-4133 currency mismatch

The two sides of the journal are in different currencies. Post through the exchange account.

### LDG-4190 close already running

A second closing run was started for the same day. Wait for the first one. Do not kill it.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `ledger.close_start_utc` | 23:30 | When the daily close begins |
| `ledger.max_lines` | 400 | Most lines allowed in one journal |
| `ledger.idempotency_days` | 35 | How long idempotency keys are remembered |
| `ledger.fx_account` | 7990 | Account used for exchange differences |
| `ledger.park_limit` | 25 | Parked journals allowed before posting stops for everyone |
