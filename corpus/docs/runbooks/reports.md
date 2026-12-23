# reports: runbook

Use this page when an alert for the service fires. Keep it short and keep it correct.

## Service level

95 percent of scheduled reports delivered by 07:00 in the customer's time zone. Owner: Insights.

## Depends on

The reports service calls: warehouse, notifier. Check these before you dig in.

## Restarting

Wait for the current export to finish, or it starts again from zero.

## Scaling

Runs at most 6 exports at once. More than that slows the warehouse for everybody.

## Common failure

One customer asks for five years of data and holds a slot for hours.

First action: Move it to the night queue with reports defer EXPORT.

## Good to know

Download links stop working after 7 days, even though the file is kept for 30.
