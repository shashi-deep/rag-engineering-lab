# claimsdesk: service reference

The claimsdesk service handles compensation for lost and damaged parcels. It is owned by the Customer Care team.

## Error codes

### CLM-6601 claim too late

More than 60 days since the promised delivery date. Refuse it politely. Only a team lead can make an exception.

### CLM-6604 photo needed

A damage claim has no photo of the packaging. Ask for one. The claim is closed after 14 days without it.

### CLM-6610 value above cover

The claimed value is higher than the insured value. Pay up to the insured value.

### CLM-6619 parcel still moving

A scan arrived after the claim was opened. Pause the claim for 5 days.

### CLM-4102 payment refused

The ledger did not accept the compensation. Look at the ledger code in the details.

### CLM-4120 review overdue

Nobody has looked at the claim for 5 working days. It moves to the team lead's list.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `claims.window_days` | 60 | Days after the promised date in which a claim can be opened |
| `claims.lost_after_days` | 10 | Days without a scan before a domestic parcel counts as lost |
| `claims.lost_after_days_abroad` | 25 | Days without a scan before a parcel abroad counts as lost |
| `claims.auto_pay_eur` | 40 | Claims up to this amount are paid without review |
| `claims.photo_wait_days` | 14 | Days to wait for a photo before closing a damage claim |
