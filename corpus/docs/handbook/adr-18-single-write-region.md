# ADR-18: Writes go to one region only

## Status
Accepted. To be reviewed when we have customers outside Europe.

## Context
We run in two regions. Writing in both would let us survive the loss of one without any pause. It would also need rules for two people changing the same parcel at the same moment in different places.

## Decision
All writes go to the main region. The second region has a copy that is usually less than two seconds behind. If the main region is lost, a person decides to switch. It is not automatic, because a short network fault between regions looks the same as the loss of a region, and switching for no reason loses the last seconds of writes.

## Consequences
We accept up to 15 minutes without writes in a disaster, and the loss of up to five seconds of data. The switch is practised twice a year on a normal working day. In the last exercise it took 11 minutes, 6 of which were spent finding the person allowed to decide. There are now four such people.
