# PM-036: Labels printed with the wrong depot code

## Summary
For six hours, 1,140 parcels in the north got labels with the code of a depot that had closed. They were sorted to a building with nobody in it. All of them were found and delivered, on average two days late.

## What happened
The depot in Aldmoor closed on a Friday and its area moved to Brackley Cross. The depot table was updated at midnight as planned. The label service keeps a copy of that table in memory and reads it again only when it starts. Half of the pods had been restarted for another reason that night and had the new table. The other half printed the old code.

Support staff could not reproduce the problem, because each attempt had an even chance of reaching a pod with the new table. That cost us two hours.

## Fix and follow-up
Restarting the label pods ended the problem. Afterwards the table got a version number, which is printed in tiny digits in the corner of each label, so that one photo of a label tells us which table was used. Pods now read the table every five minutes.

The checklist for closing a depot has a new step: keep one person in the old building for three working days to catch parcels that still arrive there.
