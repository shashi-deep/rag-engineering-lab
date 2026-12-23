# Releasing and rolling back

## The normal path
A merge to main builds an image and puts it in the test environment. If the checks pass, it goes to 5 percent of production pods for 20 minutes. The release is stopped if the error rate of the new pods is clearly worse than that of the old pods at the same time. It is compared with the old pods and not with a fixed number, because a bad hour for everybody should not block a good release.

After 20 minutes it continues to 50 percent and then to all. The whole path takes about an hour.

## Going back
Going back is one command and takes about four minutes. You do not need permission. If you wonder whether you should go back, go back. You can look for the cause afterwards, when nobody is waiting.

There is one trap. If the release changed the database, the old code must still work with the new shape. This is why such changes are split in two releases at least one day apart: first add, later remove.

## Times
Releases are open from 08:00 to 16:00 on working days. On Friday the limit is noon. A release outside these hours needs a second engineer who is awake and has agreed.

## Signing
Only images built by our own pipeline can run in production. The cluster checks the signature and refuses anything else, including an image that an engineer built on a laptop from the same code.
