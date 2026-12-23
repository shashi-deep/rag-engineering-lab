# ADR-27: Buy the postcode data, build the matching

## Status
Accepted.

## Context
Address checking has two parts: the data and the matching. We compared three vendors that sell both as one service.

## Decision
We buy the data and write the matching ourselves. The vendors matched about 91 percent of the addresses in our sample. Our own prototype reached 94 percent, because it knows which streets our drivers have been to. Vendors charge per lookup, and at our volume this would cost more than two engineers.

## Consequences
We have to load a new data file every quarter and test it first. One release moved 3,000 homes into the sea because two columns had changed places. A fixed list of 500 known addresses is now checked before a release goes live.
