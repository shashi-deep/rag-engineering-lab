# payout: service reference

The payout service pays carriers what they are owed, in weekly runs. It is owned by the Money Movement team.

## Error codes

### PYO-5101 second approval missing

The run total is above the approval limit and only one person has approved. Ask a second approver from Finance.

### PYO-5104 approval lapsed

More than 4 hours passed between the second approval and the send. Both approvers must approve again.

### PYO-5110 bank file rejected

The bank refused the file as a whole. The reason is in the bank reply. Fix it and send a new file with a new sequence number.

### PYO-5118 carrier on hold

The carrier was held by Finance. Leave it out. It joins the next run once the hold is lifted.

### PYO-4102 statement mismatch

The carrier invoice and our own total differ by more than 0.5 percent. Open a dispute with the carrier. Do not pay.

### PYO-4120 negative balance

Refunds were larger than charges, so the carrier owes us money. The amount is carried into next week.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `payout.approval_limit_eur` | 250000 | Run total above which a second approver is needed |
| `payout.approval_hours` | 4 | How long an approval stays valid |
| `payout.tolerance_pct` | 0.5 | Largest accepted gap between carrier invoice and our total |
| `payout.run_day` | tuesday | Day of the weekly run |
| `payout.min_amount_eur` | 20 | Amounts below this wait for the next run |
