# Alerts worth waking up for

## What may page
An alert may page a person only if a customer is affected or soon will be, and if there is something the person can do at once. Everything else is a ticket. High CPU is not a page. A full disk in four hours is a page. A full disk in four days is a ticket.

## How we measure
We page on how fast the error budget is being used. If a service would use up a month of budget in two days, that is a page. If it would do so in ten days, that is a ticket. A short window and a long window must both agree, so that a problem that is already over does not wake anybody.

## Every alert needs
A link to a runbook, an owner and a sentence about what the customer sees. An alert without a runbook is removed at the monthly review. An alert that fired more than five times without any action is removed as well. The team can bring it back with a better rule.

## Dashboards
Each service has one main dashboard with at most eight panels. The top row answers one question: are customers all right? Details belong on other pages. We had 640 dashboards and 70 percent had not been opened for a quarter, so those were deleted. Two people complained.
