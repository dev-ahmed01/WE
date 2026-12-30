#!/usr/bin/env bash
set -Eeuo pipefail
base=/opt/apps/WE
source "$base/.env"
tag="${1:-daily-$(date -u +%Y%m%dT%H%M%SZ)}"
[[ "$tag" =~ ^[a-zA-Z0-9_-]+$ ]] || exit 2
mkdir -p "$base/backups"
chmod 0700 "$base/backups"
target="$base/backups/$tag.dump"
tmp="$target.tmp"
# pg_dump custom archive: restorable, checksummed, consistent with concurrent writes.
docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" we-hostinger-db-1 \
  pg_dump -U workspace -d workspace -Fc >"$tmp"
test -s "$tmp"
mv "$tmp" "$target"
chmod 0600 "$target"
sha256sum "$target" >"$target.sha256"
# Keep uploaded media/object metadata alongside the consistent PostgreSQL dump.
# Docker volumes are not public. Archive from the private named volume and
# include both artifacts in the same encrypted remote restic snapshot.
object_mount="$(docker volume inspect -f '{{.Mountpoint}}' we-hostinger_we-objects)"
[[ -d "$object_mount" ]] || { echo "Object store volume unavailable" >&2; exit 1; }
object_archive="$base/backups/$tag-objects.tar.gz"
object_tmp="$object_archive.tmp"
tar -C "$object_mount" -czf "$object_tmp" .
test -s "$object_tmp"
mv "$object_tmp" "$object_archive"
chmod 0600 "$object_archive"
sha256sum "$object_archive" >"$object_archive.sha256"
# Optional S3/B2/remote restic repository. On configured hosts, failure is fatal.
if [[ -n "${RESTIC_REPOSITORY:-}" ]]; then
  [[ -n "${RESTIC_PASSWORD:-}" ]] || { echo "RESTIC_PASSWORD required" >&2; exit 1; }
  restic -r "$RESTIC_REPOSITORY" snapshots >/dev/null 2>&1 || restic -r "$RESTIC_REPOSITORY" init
  restic -r "$RESTIC_REPOSITORY" backup "$target" "$target.sha256" "$object_archive" "$object_archive.sha256"
  restic -r "$RESTIC_REPOSITORY" forget --keep-daily 14 --keep-weekly 8 --prune
fi
# Retain short-term local recovery archives without unbounded disk growth.
find "$base/backups" -maxdepth 1 -type f -name '*.dump' -mtime +7 -delete
find "$base/backups" -maxdepth 1 -type f -name '*.sha256' -mtime +7 -delete
find "$base/backups" -maxdepth 1 -type f -name '*-objects.tar.gz' -mtime +7 -delete
echo "Verified database dump: $tag"
