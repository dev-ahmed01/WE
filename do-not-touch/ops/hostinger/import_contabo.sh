#!/usr/bin/env bash
# Restore a verified age-encrypted Contabo backup pair into a NEW, empty KVM.
# Existing target content is never overwritten and no source data is deleted.
set -Eeuo pipefail
umask 077
[[ "$(id -u)" == 0 ]] || { echo "Requires root" >&2; exit 1; }
base=/opt/apps/WE
release="$1"
archive="$base/incoming/contabo"
marker="$base/contabo-data-imported"
[[ -d "$release" && -s "$release/compose.hostinger.yaml" ]] ||
  { echo "Approved release directory is missing" >&2; exit 2; }
if [[ -s "$marker" ]]; then
  echo "Contabo data was imported previously; preserving existing database and media."
  exit 0
fi
for file in database.dump.age database.dump.age.sha256 objects.tar.age objects.tar.age.sha256 age.key; do
  [[ -s "$archive/$file" ]] || { echo "Required encrypted import input missing: $file" >&2; exit 2; }
done
chmod 0600 "$archive/age.key"
cd "$archive"
sha256sum -c --status database.dump.age.sha256
sha256sum -c --status objects.tar.age.sha256
grep -q '^AGE-SECRET-KEY-' age.key || { echo "Invalid age identity" >&2; exit 2; }
[[ -s "$base/.env" ]] || { echo "Target configuration missing" >&2; exit 2; }
set -a
source "$base/.env"
set +a
cd "$release"
compose=(docker compose -f compose.hostinger.yaml)
# Initial import is permitted ONLY before Alembic has created any tables.
tables="$(docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 psql -U workspace -d workspace -AtX -c "SELECT count(*) FROM pg_catalog.pg_tables WHERE schemaname = 'public'")"
[[ "$tables" == "0" ]] || {
  echo "STOP: target PostgreSQL is not empty. Never overwrite existing data." >&2; exit 2;
}
# Wait for the S3-compatible service to listen, without creating any objects.
ready=0
for attempt in $(seq 1 25); do
  if "${compose[@]}" run --rm --no-deps -T api python -c 'import socket; socket.create_connection(("objects",9000),timeout=3).close()' >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 2
done
[[ "$ready" == 1 ]] || { echo "Object storage did not become reachable" >&2; exit 2; }

echo "Restoring validated Contabo PostgreSQL archive into empty target..."
age -d -i "$archive/age.key" "$archive/database.dump.age" |
  docker exec -i -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 pg_restore \
    --no-owner --no-acl --exit-on-error --single-transaction -U workspace -d workspace
echo "Restoring validated Contabo S3 archive into empty target bucket..."
age -d -i "$archive/age.key" "$archive/objects.tar.age" |
  "${compose[@]}" run --rm --no-deps -T api python -m app.object_backup import

tmp="$(mktemp "$base/contabo-data-imported.XXXXXX")"
{
  date -u '+imported_at=%Y-%m-%dT%H:%M:%SZ'
  sha256sum "$archive/database.dump.age" "$archive/objects.tar.age"
} >"$tmp"
chmod 0600 "$tmp"
mv "$tmp" "$marker"
shred -u "$archive/age.key" 2>/dev/null || rm -f "$archive/age.key"
echo "Verified source PostgreSQL and S3 import complete. Applying WE migrations is the next step."
