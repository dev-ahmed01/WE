#!/usr/bin/env bash
set -Eeuo pipefail
[[ "$(id -u)" == 0 ]] || { echo "Requires root" >&2; exit 1; }
base=/opt/apps/WE
setup="$base/incoming/setup.env"
[[ -s "$setup" ]] || { echo "Missing confidential initial configuration" >&2; exit 1; }
chmod 0600 "$setup"
if [[ -s "$base/.env" ]]; then
  rm -f "$setup"
  echo "Existing WE deployment settings preserved; no passwords rotated."
  exit 0
fi
set -a
# The setup file must be trusted GitHub Environment secret with valid shell
# assignments; never accept it from an HTTP endpoint or public upload.
source "$setup"
set +a
: "${ADMIN_EMAIL:?Set ADMIN_EMAIL in HOSTINGER_SETUP_ENV}"
: "${ADMIN_PASSWORD:?Set ADMIN_PASSWORD in HOSTINGER_SETUP_ENV}"
: "${TLS_CONTACT_EMAIL:?Set TLS_CONTACT_EMAIL in HOSTINGER_SETUP_ENV}"
PUBLIC_DOMAIN="${PUBLIC_DOMAIN:-workspacebyemlen.co.uk}"
ADMIN_DOMAIN="${ADMIN_DOMAIN:-admin.workspacebyemlen.co.uk}"
if [[ ! "$PUBLIC_DOMAIN" =~ ^[a-z0-9.-]+$ || ! "$ADMIN_DOMAIN" =~ ^[a-z0-9.-]+$ ]]; then
  echo "Invalid domain" >&2; exit 1
fi
[[ "${#ADMIN_PASSWORD}" -ge 12 ]] || { echo "Admin password must be at least 12 characters" >&2; exit 1; }
pg="$(openssl rand -hex 32)"
store="$(openssl rand -hex 32)"
jwt="$(openssl rand -hex 48)"
umask 077
cat >"$base/.env.tmp" <<END
POSTGRES_PASSWORD=$pg
DATABASE_URL=postgresql+psycopg://workspace:$pg@db:5432/workspace
MINIO_ROOT_USER=workspace
MINIO_ROOT_PASSWORD=$store
JWT_SECRET=$jwt
PUBLIC_DOMAIN=$PUBLIC_DOMAIN
ADMIN_DOMAIN=$ADMIN_DOMAIN
TLS_CONTACT_EMAIL=$TLS_CONTACT_EMAIL
PUBLIC_SITE_URL=https://$PUBLIC_DOMAIN
CORS_ORIGIN=https://$ADMIN_DOMAIN
END
# Avoid logging/expanding secret passwords. Quote values appropriately for
# Docker Compose .env, e.g. use a long alphanumeric admin password.
if [[ ! "$ADMIN_EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$ ||
      ! "$TLS_CONTACT_EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$ ||
      ! "$ADMIN_PASSWORD" =~ ^[A-Za-z0-9_-]+$ ]]; then
  rm -f "$base/.env.tmp"
  echo "Setup values require email addresses and alphanumeric/hyphen/underscore password" >&2
  exit 1
fi
printf 'ADMIN_EMAIL=%s\nADMIN_PASSWORD=%s\n' "$ADMIN_EMAIL" "$ADMIN_PASSWORD" >>"$base/.env.tmp"
if [[ -n "${ADMIN_USERNAME:-}" ]]; then
  [[ "$ADMIN_USERNAME" =~ ^[A-Za-z0-9_-]+$ ]] || exit 1
  printf 'ADMIN_USERNAME=%s\n' "$ADMIN_USERNAME" >>"$base/.env.tmp"
fi
# Optional offsite encrypted restic backups (set in HOSTINGER_SETUP_ENV).
# Never echo these values to deployment logs.
if [[ -n "${RESTIC_REPOSITORY:-}" ]]; then
  [[ -n "${RESTIC_PASSWORD:-}" ]] || { echo "Offsite RESTIC_PASSWORD missing" >&2; exit 1; }
  [[ "$RESTIC_REPOSITORY" != *
chmod 0600 "$base/.env"
shred -u "$setup" 2>/dev/null || rm -f "$setup"
echo "Private KVM secrets generated. Database and object-storage credentials remain server-only."
\\n'* && "$RESTIC_PASSWORD" != *
chmod 0600 "$base/.env"
shred -u "$setup" 2>/dev/null || rm -f "$setup"
echo "Private KVM secrets generated. Database and object-storage credentials remain server-only."
\\n'* ]] || exit 1
  printf 'RESTIC_REPOSITORY=%s\\nRESTIC_PASSWORD=%s\\n' "$RESTIC_REPOSITORY" "$RESTIC_PASSWORD" >>"$base/.env.tmp"
  for key in AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_DEFAULT_REGION; do
    value="${!key:-}"
    if [[ -n "$value" ]]; then
      [[ "$value" != *
chmod 0600 "$base/.env"
shred -u "$setup" 2>/dev/null || rm -f "$setup"
echo "Private KVM secrets generated. Database and object-storage credentials remain server-only."
\\n'* ]] || exit 1
      printf '%s=%s\\n' "$key" "$value" >>"$base/.env.tmp"
    fi
  done
fi
mv "$base/.env.tmp" "$base/.env"
chmod 0600 "$base/.env"
shred -u "$setup" 2>/dev/null || rm -f "$setup"
echo "Private KVM secrets generated. Database and object-storage credentials remain server-only."
