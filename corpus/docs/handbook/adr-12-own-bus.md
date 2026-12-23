# ADR-12: One shared event bus, run by one team

## Status
Accepted, reviewed once and kept.

## Context
Three teams ran their own message systems. Each was slightly different, and each had one person who understood it. Two of these people left in the same year.

## Decision
There is one bus and Developer Platform runs it. Teams own their topics and the schema of each topic. They do not own brokers. Topics are created through a reviewed list, never by sending to a name that does not exist.

## Consequences
A problem on the bus affects everybody, so it is treated as the highest severity from the first minute. Teams cannot tune brokers for one use. The two teams with special needs were given their own topics with other settings, which has been enough so far.

## Rejected
A managed service was cheaper on paper. It could not keep data in the country, which four customers have in their contracts.
