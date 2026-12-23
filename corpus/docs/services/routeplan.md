# routeplan: service reference

The routeplan service builds the driving order for each delivery van every morning. It is owned by the Last Mile team.

## Error codes

### RTP-2202 no feasible route

The fixed time windows cannot all be met. Release soft windows or add a van.

### RTP-2205 van over capacity

The parcels do not fit by volume. The smallest parcels are moved to the next van.

### RTP-2210 depot too large

More than 220 vans in one plan. Split the depot.

### RTP-2218 road closed

A road on the route is reported closed. The route is rebuilt for that van only.

### RTP-4102 plan refused

The depot manager rejected the plan. Yesterday's order is used with today's stops.

### RTP-4120 solver out of time

The search hit its 40 minute limit. The best plan so far is used. Quality is usually within 3 percent.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `route.solver_minutes` | 40 | Time limit for one depot |
| `route.max_vans` | 220 | Most vans in one plan |
| `route.learn_after_days` | 3 | Identical driver changes needed before the plan adopts them |
| `route.break_minutes` | 45 | Driver break placed after 4.5 hours of driving |
| `route.window_slack_min` | 10 | Lateness accepted on soft time windows |
