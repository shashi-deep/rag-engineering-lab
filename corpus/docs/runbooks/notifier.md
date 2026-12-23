# notifier: runbook

Written for somebody who has never worked on this service.

## Service level

98 percent of messages handed to the provider within 30 seconds. Owner: Messaging.

## Depends on

The notifier service calls: bus, flagship. Check these before you dig in.

## Restarting

Safe. Unsent messages stay on the bus.

## Scaling

Limited by the text message provider at 80 messages a second for our account.

## Common failure

The text provider slows down and messages arrive hours late, when they are no longer useful.

First action: Set notifier.max_age_minutes to 30 so that stale messages are thrown away and not sent at night.

## Good to know

People who reply STOP are blocked for text messages but still get email.
