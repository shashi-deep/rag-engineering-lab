# Before a new service goes live

## Must have
An owner team, a runbook, two alerts that follow the paging rules, a dashboard, a restore test if it stores data, and a limit on memory. It must start in under a minute or say in its runbook why it cannot. It must stop cleanly within 30 seconds when asked, because the cluster kills it after that.

## Review
Two engineers from other teams spend one hour with the design. They are asked to find the way in which it will fail, not to approve it. Their notes are kept with the code.

## First month
A new service is on call from the first day, but for the first month its pages go to the people who built it and not to the normal rotation. At the end of the month the rotation may refuse to take it over. This has happened twice, and both times the service got better.

## Turning something off
Announce it, then block the traffic for a day and see who complains. Wait two weeks. Delete the code, the alerts, the dashboards, the secrets and the topic. A service that is half switched off is worse than one that is running, since nobody feels responsible for it.
