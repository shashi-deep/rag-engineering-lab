# PM-047: New parcels could not be found for a whole weekend

## Summary
From Friday 18:20 to Monday 08:10, parcels created after Friday evening did not show up in search. Tracking by link worked. Support staff told several customers that their parcel did not exist.

## Cause
The indexer met a parcel with a sender name of 70,000 characters. It was test data from a partner. The indexer could not store it, tried again, and did so for the entire weekend. Every parcel behind it waited.

The process was up, its CPU was low and it reported no errors, because a retry was logged at the lowest level. All dashboards were green. We measured whether the indexer was running, not whether it made progress.

## Changes
A record that fails five times is put aside and the indexer moves on. An alert compares the newest parcel in the index with the newest in the tracker and fires at five minutes. Names are cut at 200 characters when a parcel is created.

The wording in the support tool changed from "This parcel does not exist" to "We cannot find this parcel yet".
