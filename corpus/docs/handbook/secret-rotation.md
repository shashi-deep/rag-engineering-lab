# Rotating secrets

## How often
Database passwords are made on demand and live for a few hours, so there is nothing to rotate. API keys of outside vendors are changed every 180 days. Signing keys for tokens are changed every 30 days without any work from us.

## Steps for a vendor key
Create the new key first and leave the old one working. Put the new key in the vault and restart the service one pod at a time. Look at the vendor's page and wait until the old key has had no use for 24 hours. Only then remove it. The most common mistake is to remove the old key straight away and to find out that a night job was still using it.

## If a secret leaks
Treat it as leaked even if you think nobody saw it. A key in a public repository is usually tried within minutes. Remove the key first and repair what breaks afterwards. This is the opposite of the normal order, and it is on purpose. Then tell the security lead, who looks for use of the key by strangers.

Removing the commit does not help. Copies exist by the time you do it.

## Things that are not secrets
Public keys, account numbers of vendors and host names are not secrets. Do not put them in the vault. It makes the real secrets harder to find.
