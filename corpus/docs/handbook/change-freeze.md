# Change freeze

## When
There are two freezes a year. The long one runs from the second Monday of November to the tenth of January. The short one covers the ten days before Easter. During a freeze, nothing goes to production except fixes for problems that customers can feel, and changes that lower risk.

## Exceptions
The release captain decides about exceptions. Write down what happens if we wait. "It is ready" is not a reason. An exception goes out between 09:00 and 15:00, from Monday to Thursday, with the author present until two hours after the change.

Last season there were 23 requests and 9 were approved. Two of the nine caused an incident.

## What still works
Merging is allowed. Test environments are open. Changing the amount of machines is not seen as a change. Turning a flag off is always allowed. Turning one on is not.

## After the freeze
Do not release two months of work on the first day. The first week after a freeze is limited to five releases per team per day, oldest first. In the year before this rule, the three worst days for incidents were the three days after the freeze.
