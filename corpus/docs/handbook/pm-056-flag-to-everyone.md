# PM-056: A half-finished feature reached every tenant

## Summary
The new claims form was shown to all tenants for 50 minutes. It could not save. 178 claims had to be entered again by customers.

## How it happened
The flag was meant to go to our own test tenant. The rule said "tenant is not empty" where it should have said "tenant is tarnwick-test". Every tenant is not empty. The change was reviewed, but the review page showed the name of the rule and not the number of tenants it would match.

## Response
Support saw the first message after six minutes. The flag was turned off after 50, because the person on call for claims did not know which flag controlled the form. There are more than 300 flags, and this one was called new-form.

## Changes
The review page shows how many tenants a change will reach. A step of more than a quarter of all tenants needs the release captain. Flag names start with the name of the service. Each page of the portal lists its active flags in the footer when a staff member is signed in.
