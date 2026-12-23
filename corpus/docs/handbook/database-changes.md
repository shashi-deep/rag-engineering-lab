# Changing a database without downtime

## Rules
Add first, remove later. A new column must allow empty values or have a default that the database can add without rewriting the table. Never rename a column. Add a new one, write to both, move the readers, and drop the old one in a later release.

## Locks
Any change to a table waits for running queries, and all new queries then wait behind the change. A change that needs one millisecond can stop a service for minutes if a long report is running. Set a lock timeout of three seconds and let the change fail and try again.

## Filling in old rows
Do it in small batches of about 5,000 rows with a pause between them, and watch how far the replicas are behind. Stop when they are more than ten seconds late. A fill of the parcels table takes about two days. That is fine.

## Indexes
Build indexes in the background mode of the database. If the build fails, it leaves a broken index behind that slows down every write and helps no read. Look for these after each failed build and drop them.
