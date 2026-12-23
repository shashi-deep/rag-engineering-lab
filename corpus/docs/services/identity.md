# identity: service reference

The identity service signs people in, issues tokens and checks API keys. It is owned by the Access team.

## Error codes

### IDN-8001 token expired

The token is older than 20 minutes. The client should refresh it. Not an error on our side.

### IDN-8006 token from the future

The token start time is later than the server clock. Check the clock on the machine that issued it.

### IDN-8013 account locked

Ten wrong passwords in 15 minutes. It unlocks by itself after 30 minutes.

### IDN-8022 second factor required

The role needs a hardware key and none was presented. Enrol a key. Codes by text message are not accepted for this role.

### IDN-4102 grant refused

The account exists but has no role on the tenant. Ask the tenant owner to add one.

### IDN-4120 directory slow

The company directory took more than 5 seconds. Sign-in continues with cached groups for up to 12 hours.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `identity.token_minutes` | 20 | Lifetime of an access token |
| `identity.lock_after` | 10 | Wrong passwords before an account is locked |
| `identity.lock_minutes` | 30 | How long an account stays locked |
| `identity.clock_leeway_s` | 5 | Clock difference accepted when checking a token |
| `identity.group_cache_h` | 12 | How long directory groups are trusted when the directory is down |
