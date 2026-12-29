#!/usr/bin/env bash
set -Eeuo pipefail
# One-time provisioning. Run through a trusted SSH session as root.
[[ "$(id -u)" == "0" ]] || { echo "Run as root on the new Hostinger VPS" >&2; exit 1; }
. /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == "24.04" ]] || {
  echo "Requires a fresh Ubuntu 24.04 server; detected $PRETTY_NAME" >&2; exit 1;
}
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq ca-certificates curl gnupg openssl jq restic >/dev/null
if ! docker compose version >/dev/null 2>&1; then
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor --yes -o /etc/apt/keyrings/docker.gpg
  chmod 0644 /etc/apt/keyrings/docker.gpg
  arch="$(dpkg --print-architecture)"
  codename="$(. /etc/os-release; echo "$VERSION_CODENAME")"
  printf 'deb [arch=%s signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu %s stable\n' "$arch" "$codename" >/etc/apt/sources.list.d/docker.list
  apt-get update -qq
  apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin >/dev/null
fi
systemctl enable --now docker
mkdir -p /opt/apps/WE/{incoming,releases,backups}
chmod 0700 /opt/apps/WE /opt/apps/WE/backups /opt/apps/WE/incoming
# 1Panel itself is compatible. Do not install a competing host-level web server
# on ports 80/443; our Caddy container will own automatic HTTPS.
echo "WE KVM prerequisites installed. No DNS, database or application data changed."
