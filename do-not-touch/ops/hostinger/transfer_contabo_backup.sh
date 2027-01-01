#!/usr/bin/env bash
# GitHub runner only: fetch an explicitly selected, encrypted Contabo backup
# pair and transmit it to Hostinger. No source writes, service stops or deletes.
set -Eeuo pipefail
umask 077
: "${HOST:?Target Hostinger host required}"
# Continued deployments never need old-server credentials again.
ssh_target=(ssh -i "$HOME/.ssh/hostinger" -o BatchMode=yes -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes)
if "${ssh_target[@]}" "root@$HOST" 'test -s /opt/apps/WE/active-release || test -s /opt/apps/WE/contabo-data-imported'; then
  echo "Existing Hostinger installation detected; no Contabo credentials needed."
  exit 0
fi
: "${CONTABO_HOST:?Source host required for first migration}"
: "${CONTABO_SSH_PRIVATE_KEY:?Source SSH key required for first migration}"
: "${CONTABO_SSH_KNOWN_HOSTS:?Pinned source SSH host key required}"
: "${CONTABO_BACKUP_PREFIX:?Approved source backup prefix required}"
: "${CONTABO_BACKUP_AGE_IDENTITY:?Age recovery identity required}"
source_user="${CONTABO_SSH_USER:-deploy}"
[[ "$HOST" =~ ^[A-Za-z0-9.:-]+$ && "$CONTABO_HOST" =~ ^[A-Za-z0-9.:-]+$ ]] ||
  { echo "Invalid host value" >&2; exit 2; }
[[ "$source_user" =~ ^[A-Za-z0-9_-]+$ ]] ||
  { echo "Invalid source SSH username" >&2; exit 2; }
[[ "$CONTABO_BACKUP_PREFIX" == /* && "$CONTABO_BACKUP_PREFIX" =~ ^/[A-Za-z0-9_./-]+$ &&
   "$CONTABO_BACKUP_PREFIX" != *..* ]] || {
    echo "Backup prefix must be an approved absolute path without traversal" >&2; exit 2;
  }
key="$HOME/.ssh/contabo"
printf '%s\n' "$CONTABO_SSH_PRIVATE_KEY" >"$key"
chmod 0600 "$key"
printf '%s\n' "$CONTABO_SSH_KNOWN_HOSTS" >>"$HOME/.ssh/known_hosts"
chmod 0600 "$HOME/.ssh/known_hosts"
ssh-keygen -y -f "$key" >/dev/null
scp_target=(scp -i "$HOME/.ssh/hostinger" -o BatchMode=yes -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes)
scp_source=(scp -i "$key" -o BatchMode=yes -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes)
tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"; rm -f "$key"' EXIT
stem="$(basename "$CONTABO_BACKUP_PREFIX")"
for suffix in database.dump.age database.dump.age.sha256 objects.tar.age objects.tar.age.sha256; do
  "${scp_source[@]}" "$source_user@$CONTABO_HOST:$CONTABO_BACKUP_PREFIX.$suffix" "$tmpdir/$stem.$suffix"
done
(cd "$tmpdir"; sha256sum --status -c "$stem.database.dump.age.sha256";
  sha256sum --status -c "$stem.objects.tar.age.sha256")
mv "$tmpdir/$stem.database.dump.age" "$tmpdir/database.dump.age"
mv "$tmpdir/$stem.objects.tar.age" "$tmpdir/objects.tar.age"
(cd "$tmpdir"; sha256sum database.dump.age >database.dump.age.sha256;
  sha256sum objects.tar.age >objects.tar.age.sha256)
printf '%s\n' "$CONTABO_BACKUP_AGE_IDENTITY" >"$tmpdir/age.key"
chmod 0600 "$tmpdir"/*
"${ssh_target[@]}" "root@$HOST" 'install -d -m 700 /opt/apps/WE/incoming/contabo'
for name in database.dump.age database.dump.age.sha256 objects.tar.age objects.tar.age.sha256 age.key; do
  "${scp_target[@]}" "$tmpdir/$name" "root@$HOST:/opt/apps/WE/incoming/contabo/$name"
done
"${ssh_target[@]}" "root@$HOST" 'chmod 600 /opt/apps/WE/incoming/contabo/*'
echo "Validated encrypted Contabo PostgreSQL and media backups staged on new KVM."
