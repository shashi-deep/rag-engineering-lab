# vault: service reference

The vault service stores secrets and issues short-lived certificates. It is owned by the Access team.

## Error codes

### VLK-5501 sealed

The vault restarted and waits for its keys. Three of five key holders must unseal it.

### VLK-5504 lease expired

A short-lived credential was not renewed in time. Restart the pod so that it asks for a new one.

### VLK-5509 path not allowed

The service asked for a secret outside its own path. Request access. Do not copy the secret.

### VLK-5516 certificate about to lapse

A certificate has less than 14 days left. Renewal is automatic for services and manual for depots.

### VLK-4102 read refused

The service token is not valid any more. Restart the pod to log in again.

### VLK-4120 storage slow

A write took more than 2 seconds. Check the disk of the active node.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `vault.lease_hours` | 6 | Lifetime of a database credential |
| `vault.cert_warn_days` | 14 | Days before expiry at which a warning is sent |
| `vault.key_shares` | 5 | Number of key holders |
| `vault.key_threshold` | 3 | Key holders needed to unseal |
| `vault.audit_sink` | 2 | Audit logs that must accept a write before a read is answered |
