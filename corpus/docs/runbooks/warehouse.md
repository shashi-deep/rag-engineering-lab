# warehouse: runbook

Use this page when an alert for the service fires. Keep it short and keep it correct.

## Service level

Data no more than 90 minutes old during office hours. Owner: Insights.

## Depends on

The warehouse service calls: bus, ledger. Check these before you dig in.

## Restarting

Safe. Each hourly load replaces its own partition.

## Scaling

Pay per query. The cost guard stops any query that would read more than 2 TB.

## Common failure

A producer renames a column and the load fails for every table after it.

First action: Skip the broken table with warehouse skip TABLE. The other tables load and the skipped one catches up later.

## Good to know

Money columns are stored in minor units, so 1050 means 10.50.
