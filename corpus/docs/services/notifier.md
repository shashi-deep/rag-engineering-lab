# notifier: service reference

The notifier service sends email, text messages and app notifications to people waiting for a parcel. It is owned by the Messaging team.

## Error codes

### NTF-6001 address bounced

The email provider reported a permanent failure. The address is blocked after 3 bounces.

### NTF-6004 number opted out

The person replied STOP. Do not override this. It is a legal requirement.

### NTF-6012 template variable missing

The message template needs a value that the event did not carry. The message is dropped. Fix the producer.

### NTF-6020 quiet hours

The message was due between 21:00 and 08:00 in the recipient's time zone. It is sent at 08:00.

### NTF-4102 provider refused

The provider rejected our credentials or our account. Check the secret and the account balance.

### NTF-4120 provider slow

The provider took more than 8 seconds to accept a message. Watch the queue. Switch to the second provider if it lasts 15 minutes.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `notifier.max_age_minutes` | 240 | Messages older than this are thrown away |
| `notifier.bounce_limit` | 3 | Permanent failures before an email address is blocked |
| `notifier.quiet_start` | 21:00 | Start of the quiet period in the recipient's time zone |
| `notifier.sms_per_second` | 80 | Text messages sent per second |
| `notifier.second_provider_after_min` | 15 | How long the first provider may be slow before switching |
