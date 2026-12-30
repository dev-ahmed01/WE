#!/usr/bin/env bash
# First-install credential provisioning. Never evaluate the supplied setup text.
set -Eeuo pipefail
umask 077
[[ "$(id -u)" == 0 ]] || { echo "Requires root" >&2; exit 1; }
base=/opt/apps/WE
setup="$base/incoming/setup.env"
[[ -s "$setup" ]] || { echo "Private initial setup is missing" >&2; exit 1; }
chmod 0600 "$setup"

if [[ -s "$base/.env" ]]; then
  rm -f "$setup"
  echo "Existing private settings preserved: no password rotation."
  exit 0
fi

# Only these exact keys are accepted. Read as literal data, NOT Bash code.
# This blocks command substitution and embedded shell expressions from the
# GitHub Environment setup secret.
ADMIN_EMAIL=""
ADMIN_PASSWORD=""
ADMIN_USERNAME=""
TLS_CONTACT_EMAIL=""
PUBLIC_DOMAIN="workspacebyemlen.co.uk"
ADMIN_DOMAIN="admin.workspacebyemlen.co.uk"
RESTIC_REPOSITORY=""
RESTIC_PASSWORD=""
AWS_ACCESS_KEY_ID=""
AWS_SECRET_ACCESS_KEY=""
AWS_DEFAULT_REGION=""
WE_INITIAL_DATA_MODE="contabo"
while IFS= read -r line || [[ -n "$line" ]]; do
  [[ -z "$line" || "$line" =~ ^[[:space:]]*# ]] && continue
  [[ "$line" == *=* ]] || { echo "Invalid setup entry" >&2; exit 2; }
  key="${line%%=*}"
  value="${line#*=}"
  case "$key" in
    ADMIN_EMAIL|ADMIN_PASSWORD|ADMIN_USERNAME|TLS_CONTACT_EMAIL|PUBLIC_DOMAIN|ADMIN_DOMAIN|RESTIC_REPOSITORY|RESTIC_PASSWORD|AWS_ACCESS_KEY_ID|AWS_SECRET_ACCESS_KEY|AWS_DEFAULT_REGION|WE_INITIAL_DATA_MODE)
      # Docker Compose interpolates dollar signs: prohibit unsafe dotenv chars.
      [[ "$value" =~ ^[A-Za-z0-9._/@:+%=,-]*$ ]] ||
        { echo "Unsupported characters in $key" >&2; exit 2; }
      printf -v "$key" '%s' "$value"
      ;;
    *) echo "Unknown setup key: $key" >&2; exit 2 ;;
  esac
done <"$setup"

[[ "$ADMIN_EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$ ]] ||
  { echo "ADMIN_EMAIL must be an email address" >&2; exit 2; }
[[ "$TLS_CONTACT_EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$ ]] ||
  { echo "TLS_CONTACT_EMAIL must be an email address" >&2; exit 2; }
[[ "$ADMIN_PASSWORD" =~ ^[A-Za-z0-9_-]{12,}$ ]] ||
  { echo "ADMIN_PASSWORD must be 12+ alphanumeric/underscore/hyphen characters" >&2; exit 2; }
[[ "$PUBLIC_DOMAIN" =~ ^[a-z0-9.-]+$ && "$ADMIN_DOMAIN" =~ ^[a-z0-9.-]+$ ]] ||
  { echo "Invalid public/admin domain" >&2; exit 2; }
[[ "$WE_INITIAL_DATA_MODE" == "contabo" || "$WE_INITIAL_DATA_MODE" == "fresh" ]] ||
  { echo "Invalid WE_INITIAL_DATA_MODE" >&2; exit 2; }
[[ -z "$RESTIC_REPOSITORY" || -n "$RESTIC_PASSWORD" ]] ||
  { echo "RESTIC_PASSWORD is required for offsite backups" >&2; exit 2; }
[[ -z "$RESTIC_PASSWORD" || -n "$RESTIC_REPOSITORY" ]] ||
  { echo "RESTIC_REPOSITORY is required for offsite backups" >&2; exit 2; }

pg="$(openssl rand -hex 32)"
store="$(openssl rand -hex 32)"
jwt="$(openssl rand -hex 48)"
tmp="$(mktemp "$base/.env.XXXXXXXX")"
trap 'rm -f "$tmp"' EXIT
{
  printf 'POSTGRES_PASSWORD=%s\n' "$pg"
  printf 'DATABASE_URL=postgresql+psycopg://workspace:%s@db:5432/workspace\n' "$pg"
  printf 'MINIO_ROOT_USER=workspace\nMINIO_ROOT_PASSWORD=%s\n' "$store"
  printf 'JWT_SECRET=%s\n' "$jwt"
  printf 'ADMIN_EMAIL=%s\nADMIN_PASSWORD=%s\nADMIN_USERNAME=%s\n' "$ADMIN_EMAIL" "$ADMIN_PASSWORD" "$ADMIN_USERNAME"
  printf 'PUBLIC_DOMAIN=%s\nADMIN_DOMAIN=%s\nTLS_CONTACT_EMAIL=%s\n' "$PUBLIC_DOMAIN" "$ADMIN_DOMAIN" "$TLS_CONTACT_EMAIL"
  printf 'WE_INITIAL_DATA_MODE=%s\n' "$WE_INITIAL_DATA_MODE"
  printf 'PUBLIC_SITE_URL=https://%s\nCORS_ORIGIN=https://%s\n' "$PUBLIC_DOMAIN" "$ADMIN_DOMAIN"
  if [[ -n "$RESTIC_REPOSITORY" ]]; then
    printf 'RESTIC_REPOSITORY=%s\nRESTIC_PASSWORD=%s\n' "$RESTIC_REPOSITORY" "$RESTIC_PASSWORD"
    for key in AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_DEFAULT_REGION; do
      value="${!key}"
      [[ -z "$value" ]] || printf '%s=%s\n' "$key" "$value"
    done
  fi
} >"$tmp"
chmod 0600 "$tmp"
mv -n "$tmp" "$base/.env"
trap - EXIT
[[ -s "$base/.env" ]] || { echo "Could not initialize private settings" >&2; exit 1; }
shred -u "$setup" 2>/dev/null || rm -f "$setup"
echo "WE private settings generated; existing data and credentials never modified."
