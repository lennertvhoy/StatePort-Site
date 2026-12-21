#!/usr/bin/env bash
# StatePort 0.1.0-alpha.41 — one-line Podman/Docker Compose installer (pinned GHCR digests)
# Usage: curl -fsSL https://lennertvhoy.github.io/StatePort-Site/download/install-compose.sh | bash
set -euo pipefail

VERSION="0.1.0-alpha.41"
TAG="v${VERSION}"
BASE_URL="https://github.com/lennertvhoy/StatePort-Site/releases/download/${TAG}"
INSTALL_DIR="${STATEPORT_COMPOSE_DIR:-$HOME/.local/share/stateport-compose/${VERSION}}"

if command -v podman >/dev/null 2>&1 && podman compose version >/dev/null 2>&1; then
  COMPOSE=(podman compose)
elif command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  COMPOSE=(docker compose)
else
  echo "Error: 'podman compose' or 'docker compose' is required." >&2
  exit 1
fi

mkdir -p "$INSTALL_DIR"
curl -fsSL "${BASE_URL}/compose.release.yaml" -o "${INSTALL_DIR}/compose.release.yaml"
curl -fsSL "${BASE_URL}/SHA256SUMS" -o "${INSTALL_DIR}/SHA256SUMS"
(cd "$INSTALL_DIR" && sha256sum --check --ignore-missing SHA256SUMS)
if command -v cosign >/dev/null 2>&1; then
  curl -fsSL "${BASE_URL}/stateport-alpha-2026-08-cosign.pub" -o "${INSTALL_DIR}/cosign.pub"
  curl -fsSL "${BASE_URL}/SHA256SUMS.sigstore.json" -o "${INSTALL_DIR}/SHA256SUMS.sigstore.json"
  cosign verify-blob --key "${INSTALL_DIR}/cosign.pub" --bundle "${INSTALL_DIR}/SHA256SUMS.sigstore.json" --insecure-ignore-tlog=true "${INSTALL_DIR}/SHA256SUMS"
fi

echo "Starting StatePort ${VERSION} via ${COMPOSE[*]} ..."
"${COMPOSE[@]}" -f "${INSTALL_DIR}/compose.release.yaml" up -d
echo "Done. Open http://127.0.0.1:${STATEPORT_WEB_PORT:-8080}"
