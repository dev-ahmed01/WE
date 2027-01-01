#!/usr/bin/env bash
set -Eeuo pipefail
[[ "$(id -u)" == "0" ]] || { echo "Deployment requires root/sudo" >&2; exit 1; }
rev="${1:?Pass the 40-character approved Git commit SHA}"
[[ "$rev" =~ ^[0-9a-f]{40}$ ]] || { echo "Invalid SHA" >&2; exit 1; }
base=/opt/apps/WE
exec 9>"$base/deploy.lock"
flock -n 9 || { echo "Another release is already running" >&2; exit 1; }
incoming="$base/incoming/$rev.tar.gz"
release="$base/releases/$rev"
[[ -s "$incoming" ]] || { echo "Missing release archive" >&2; exit 1; }
mkdir -p "$release"
if [[ ! -f "$release/compose.hostinger.yaml" ]]; then
  tar -xzf "$incoming" -C "$release"
fi
[[ -s "$base/.env" ]] || { echo "Missing private $base/.env provisioning" >&2; exit 1; }
cp "$base/.env" "$release/.env"
chmod 0600 "$release/.env"
cd "$release"
set -a; source "$release/.env"; set +a
compose=(docker compose -f compose.hostinger.yaml)
# A preinstalled 1Panel/OpenResty proxy must not compete with Caddy. Do not
# stop or reconfigure an existing website server automatically.
if [[ ! -s "$base/active-release" ]]; then
  for port in 80 443; do
    if ss -H -ltn "( sport = :$port )" | grep -q .; then
      echo "STOP: Hostinger port $port is already bound (possibly 1Panel OpenResty). Disable the conflicting web server in the panel before initial deployment." >&2
      exit 2
    fi
  done
fi
# Validate every required configuration value before changing containers.
"${compose[@]}" config --quiet
previous="$(readlink -f "$base/current" || true)"
# Back up the live DB before schema evolution. Abort on any backup failure.
if docker ps --format '{{.Names}}' | grep -q '^we-hostinger-db-1$'; then
  bash "$release/do-not-touch/ops/hostinger/backup.sh" "pre-$rev"
fi
"${compose[@]}" build --pull migrate admin public
"${compose[@]}" up -d --wait db objects
# A first release MUST import the approved Contabo backup pair unless a new,
# empty production instance was deliberately selected in setup. A successful
# fresh-install CI run is not permission to discard live CMS/leads/media.
if [[ ! -s "$base/active-release" ]]; then
  case "${WE_INITIAL_DATA_MODE:-contabo}" in
    contabo)
      bash "$release/do-not-touch/ops/hostinger/import_contabo.sh" "$release"
      ;;
    fresh)
      echo "Explicit fresh data mode selected; original Contabo records are NOT migrated."
      ;;
    *)
      echo "Unknown first-install data strategy. Refusing to migrate." >&2
      exit 2
      ;;
  esac
fi
"${compose[@]}" run --rm migrate
"${compose[@]}" up -d --no-deps --force-recreate api admin public gateway
for i in $(seq 1 45); do
  if curl -fsS --max-time 3 http://127.0.0.1:8081/api/health/ready >/dev/null &&
     curl -fsS --max-time 3 http://127.0.0.1:8080/ >/dev/null; then
      ln -sfn "$release" "$base/current.next"
      mv -Tf "$base/current.next" "$base/current"
      printf '%s\n' "$rev" >"$base/active-release"
      echo "Release $rev healthy on Hostinger. HTTPS auto-configures when DNS points here."
      exit 0
  fi
  sleep 3
done
echo "WE health checks FAILED. Previous release: ${previous:-none}. Keeping backups and release artifacts for safe recovery." >&2
"${compose[@]}" ps >&2
# The database migrations are additive. Recover the previous known-good image
# automatically and leave the failed release available for forensic review.
if [[ -n "$previous" && "$previous" != "$release" && -s "$previous/compose.hostinger.yaml" ]]; then
  echo "Restoring previous verified release from $previous" >&2
  cd "$previous"
  oldcompose=(docker compose -f compose.hostinger.yaml)
  if "${oldcompose[@]}" build migrate admin public &&
     "${oldcompose[@]}" up -d --no-deps --force-recreate api admin public gateway; then
    for i in $(seq 1 30); do
      if curl -fsS --max-time 3 http://127.0.0.1:8081/api/health/ready >/dev/null &&
         curl -fsS --max-time 3 http://127.0.0.1:8080/ >/dev/null; then
        echo "Previous WE release recovered; the failed new release remains unactivated." >&2
        exit 1
      fi
      sleep 3
    done
  fi
  echo "CRITICAL: automatic previous-release recovery failed. Operator intervention required." >&2
fi
exit 1
