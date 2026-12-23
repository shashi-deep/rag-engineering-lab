# PM-053: Customs forms cut off after nine goods lines

## Summary
Parcels with more than nine different goods left with a form that listed only the first nine. 230 parcels were stopped at the border. The authority fined us 4,600 euros.

## Cause
A new template had room for nine lines and no second page. The template tool shows a preview with three lines, so the author never saw a long form. The renderer drops what does not fit and writes a line to its log. Nobody reads that log.

## Correction
The renderer now fails when any text does not fit. This is louder and it is what we want. The preview shows a form with 40 lines, a very long name and an address in Greek. Border staff have a phone number that reaches the Cross Border team directly, since the first call about this went to general support and waited for a day.

## Open question
We still do not check the printed form against the data that was filed. A sample of ten forms a day is compared by hand until there is something better.
