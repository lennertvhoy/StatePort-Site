#!/usr/bin/env bash
# StatePort 0.1.0-alpha.41 — one-line native Linux installer
# Usage: curl -fsSL https://lennertvhoy.github.io/StatePort-Site/download/install-linux.sh | bash
set -euo pipefail

VERSION="0.1.0-alpha.41"
TAG="v${VERSION}"
BASE_URL="https://github.com/lennertvhoy/StatePort-Site/releases/download/${TAG}"
ARCHIVE="StatePort-${VERSION}-Linux.zip"
DIST_DIR="${STATEPORT_DIST_DIR:-$HOME/.local/share/stateport-dist/${VERSION}}"
INSTALL_DIR="${STATEPORT_HOME:-$HOME/stateport}"
PORT="${STATEPORT_PORT:-21780}"

for cmd in curl sha256sum python3 unzip; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: '$cmd' is required. Install it and re-run." >&2
    exit 1
  fi
done

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "Downloading StatePort ${VERSION} for Linux..."
curl -fsSL "${BASE_URL}/${ARCHIVE}" -o "${TMP}/${ARCHIVE}"
curl -fsSL "${BASE_URL}/SHA256SUMS" -o "${TMP}/SHA256SUMS"

echo "Verifying SHA-256 checksum..."
(cd "$TMP" && sha256sum --check --ignore-missing SHA256SUMS)
if command -v cosign >/dev/null 2>&1; then
  echo "Verifying cosign signature (key stateport-alpha-private-2026-08, offline bundle)..."
  curl -fsSL "${BASE_URL}/stateport-alpha-2026-08-cosign.pub" -o "${TMP}/cosign.pub"
  curl -fsSL "${BASE_URL}/SHA256SUMS.sigstore.json" -o "${TMP}/SHA256SUMS.sigstore.json"
  cosign verify-blob --key "${TMP}/cosign.pub" --bundle "${TMP}/SHA256SUMS.sigstore.json" --insecure-ignore-tlog=true "${TMP}/SHA256SUMS"
fi

rm -rf "$DIST_DIR"
mkdir -p "$DIST_DIR"
unzip -q "${TMP}/${ARCHIVE}" -d "$DIST_DIR"

PYZ="${DIST_DIR}/StatePort-${VERSION}/stateport-linux.pyz"
echo "Installing StatePort into ${INSTALL_DIR} on http://127.0.0.1:${PORT} ..."
python3 -IB "$PYZ" "$INSTALL_DIR" --port "$PORT"
echo "Done. Open http://127.0.0.1:${PORT}/#/applications"
