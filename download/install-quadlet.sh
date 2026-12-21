#!/usr/bin/env bash
# StatePort 0.1.0-alpha.41 — one-line rootless Podman Quadlet (systemd --user) installer
# Usage: curl -fsSL https://lennertvhoy.github.io/StatePort-Site/download/install-quadlet.sh | bash
set -euo pipefail

VERSION="0.1.0-alpha.41"
TAG="v${VERSION}"
BASE_URL="https://github.com/lennertvhoy/StatePort-Site/releases/download/${TAG}"
UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/containers/systemd"

for cmd in curl podman systemctl tar sha256sum; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: '$cmd' is required." >&2
    exit 1
  fi
done

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

curl -fsSL "${BASE_URL}/quadlet-${VERSION}.tar.gz" -o "${TMP}/quadlet-${VERSION}.tar.gz"
curl -fsSL "${BASE_URL}/SHA256SUMS" -o "${TMP}/SHA256SUMS"
(cd "$TMP" && sha256sum --check --ignore-missing SHA256SUMS)
if command -v cosign >/dev/null 2>&1; then
  curl -fsSL "${BASE_URL}/stateport-alpha-2026-08-cosign.pub" -o "${TMP}/cosign.pub"
  curl -fsSL "${BASE_URL}/SHA256SUMS.sigstore.json" -o "${TMP}/SHA256SUMS.sigstore.json"
  cosign verify-blob --key "${TMP}/cosign.pub" --bundle "${TMP}/SHA256SUMS.sigstore.json" --insecure-ignore-tlog=true "${TMP}/SHA256SUMS"
fi

mkdir -p "$UNIT_DIR"
tar -xzf "${TMP}/quadlet-${VERSION}.tar.gz" -C "$UNIT_DIR"

systemctl --user daemon-reload
systemctl --user start stateport-network.service stateport-api.service stateport-worker.service stateport-web.service
echo "Done. Check status with: systemctl --user status stateport-web.service"
echo "Open http://127.0.0.1:8080"
