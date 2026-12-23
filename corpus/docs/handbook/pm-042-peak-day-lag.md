# PM-042: Tracking hours behind on the busiest day of the year

## Summary
On the Monday after the big autumn sale, parcel timelines ran up to three hours behind. Contacts to support were four times higher than usual. Most people only wanted to know whether their parcel existed.

## Contributing causes
We had tested for 2.5 times normal traffic. The day brought 3.4 times. The test used scans spread evenly over parcels, but on the real day one depot scanned every parcel twice, because a printed notice told staff to do so. This doubled the load on a few partitions.

The team added pods until there were 80. That did nothing, because each partition is read by one consumer and there were 48 partitions. It took 50 minutes until someone said so out loud.

## What helped
Turning off the estimate of arrival time, which is worked out again after each scan, cut the work per scan by almost two thirds. That single switch cleared the backlog in 70 minutes. Nobody complained about missing estimates.

## What we decided
The arrival estimate is now switched off by itself when lag is above ten minutes. The peak rehearsal uses a recording of a real busy day at double speed, not invented traffic. The dashboard shows the number of partitions next to the number of pods.
