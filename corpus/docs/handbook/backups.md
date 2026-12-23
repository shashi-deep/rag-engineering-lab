# Backups and restore tests

## What is saved
Every database is copied in full each night and the changes are copied every five minutes. Copies stay in the main region for 14 days and in a second company's storage for 90 days. The second place exists for the case that our own cloud account is lost or locked.

Copies cannot be changed or deleted before their time is up, not even by an administrator. This is protection against blackmail software and against ourselves.

## What is not saved
Queues, caches and rendered labels are not copied, since they can be built again. The search index has its own nightly snapshot, only because building it from scratch takes 19 hours.

## Restore tests
A backup that has not been restored is a hope. Each week one database, picked by chance, is restored to an empty machine by a job. The job counts rows and compares ten known records. It also records how long it took. If a restore takes longer than four hours, the team that owns the data must split the database or accept the risk in writing.

Last year three tests failed. In two cases the copy was fine and the test was wrong. In the third the copy of the claims photos had been empty for five weeks.

## Restoring one record
Do not restore a whole database to bring back one row. Ask Developer Platform for a side copy. It is ready in about 40 minutes, and you can copy the row by hand under the normal rules for write access.
