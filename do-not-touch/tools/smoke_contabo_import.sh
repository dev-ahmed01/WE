#!/usr/bin/env bash
# GitHub Actions ONLY. Prove encrypted import -> migration preserves old data.
set -Eeuo pipefail
[[ "$CI" == "true" ]] || { echo "This test is CI-only" >&2; exit 2; }
: "$POSTGRES_PASSWORD"
: "$DATABASE_URL"
: "$MINIO_ROOT_USER"
: "$MINIO_ROOT_PASSWORD"
base=/opt/apps/WE
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"; sudo rm -rf /opt/apps/WE' EXIT
sudo install -d -m 700 "$base/incoming/contabo"
sudo chmod 700 "$base"
# PostgreSQL can temporarily accept connections during initdb before the
# workspace database is created. Wait for an actual successful SQL query.
ready=false
for attempt in $(seq 1 60); do
  if docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 \
      psql -U workspace -d workspace -AtX -c 'SELECT 1' 2>/dev/null | grep -qx 1; then
    ready=true
    break
  fi
  sleep 1
done
[[ "$ready" == "true" ]] || { echo "CI database did not initialize" >&2; exit 1; }
# Create an actual pg_dump from the old schema fixture, then restore into a
# fresh database. The probe table must survive every new Alembic migration.
docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 \
  psql -U workspace -d workspace -v ON_ERROR_STOP=1 -c \
  "CREATE TABLE migration_probe (id integer PRIMARY KEY, value text NOT NULL); INSERT INTO migration_probe VALUES (1,'Contabo preserved');"
docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 \
  pg_dump -U workspace -d workspace -Fc --no-owner --no-acl >"$tmp/database.dump"
docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 \
  psql -U workspace -d workspace -v ON_ERROR_STOP=1 -c 'DROP TABLE migration_probe;'
# Exact S3 archive format: empty list in a TAR with manifest.json.
python3 - "$tmp/objects.tar" <<'PY'
import io
import json
import sys
import tarfile
payload = json.dumps({"format": 1, "objects": []}).encode()
with tarfile.open(sys.argv[1], "w") as archive:
    entry = tarfile.TarInfo("manifest.json")
    entry.size = len(payload)
    archive.addfile(entry, io.BytesIO(payload))
PY
age-keygen -o "$tmp/age.key" >/dev/null 2>&1
recipient="$(age-keygen -y "$tmp/age.key")"
age -r "$recipient" -o "$tmp/database.dump.age" "$tmp/database.dump"
age -r "$recipient" -o "$tmp/objects.tar.age" "$tmp/objects.tar"
(cd "$tmp"; sha256sum database.dump.age >database.dump.age.sha256;
 sha256sum objects.tar.age >objects.tar.age.sha256)
sudo cp "$tmp/database.dump.age" "$tmp/database.dump.age.sha256" \
        "$tmp/objects.tar.age" "$tmp/objects.tar.age.sha256" "$tmp/age.key" \
        "$base/incoming/contabo/"
sudo find "$base/incoming/contabo" -maxdepth 1 -type f -exec chmod 600 {} +
# Match the fake Docker Compose database credentials exactly.
sudo tee "$base/.env" >/dev/null <<ENV
POSTGRES_PASSWORD=$POSTGRES_PASSWORD
DATABASE_URL=$DATABASE_URL
MINIO_ROOT_USER=$MINIO_ROOT_USER
MINIO_ROOT_PASSWORD=$MINIO_ROOT_PASSWORD
JWT_SECRET=$JWT_SECRET
ADMIN_EMAIL=$ADMIN_EMAIL
ADMIN_PASSWORD=$ADMIN_PASSWORD
TLS_CONTACT_EMAIL=$TLS_CONTACT_EMAIL
WE_INITIAL_DATA_MODE=contabo
ENV
sudo chmod 0600 "$base/.env"
sudo bash do-not-touch/ops/hostinger/import_contabo.sh "$PWD"
sudo test -s "$base/contabo-data-imported"
actual="$(docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 \
  psql -U workspace -d workspace -AtX -c 'SELECT value FROM migration_probe WHERE id=1')"
[[ "$actual" == "Contabo preserved" ]] ||
  { echo "Imported SQL data missing or corrupted" >&2; exit 1; }
# Subsequent deployments must neither restore twice nor rotate secrets.
sudo bash do-not-touch/ops/hostinger/import_contabo.sh "$PWD"
docker compose -f compose.hostinger.yaml run --rm migrate
actual="$(docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 \
  psql -U workspace -d workspace -AtX -c 'SELECT value FROM migration_probe WHERE id=1')"
[[ "$actual" == "Contabo preserved" ]] ||
  { echo "Migrations altered imported data" >&2; exit 1; }
echo "PASS: encrypted Contabo SQL+S3 import, idempotence, migration, retained data."
