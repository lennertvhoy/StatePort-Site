# Unified StatePort v0.1.0-alpha.28 — release and site record

Current-view evidence entry for `unified-alpha28-site-001` (2026-12-21). Earlier
historical evidence remains preserved under `evidence/alpha16-public-install-001/`,
`evidence/alpha17-public-install-001/`, and `evidence/alpha20-public-install-001/`.

## Primary journey

Environment: published unsigned GitHub Release prerelease `v0.1.0-alpha.28`
(https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.28),
verified anonymously via `curl` and `sha256sum --check` on 2026-12-21. Source snapshot
commit: `d4ab092371c42a52017c51969e9ce4940476df25`.

Observed facts:
- Published release assets and SHA-256 digests:
  - `StatePort-0.1.0-alpha.28-Linux.zip` (8,502,466 bytes): `2ba5f3efb2c4b84e0c87dac77c81e77085f044247685adf6405c4e9a68956faf`
  - `StatePort-0.1.0-alpha.28-Windows.zip` (8,609,138 bytes): `45c3b77640906830405938093b7097a789788eeb545666a46e1d7ba651264819`
  - `StatePort-0.1.0-alpha.28-Source.bundle` (8,308,834 bytes): `ffe1b27ac799c830e6d9561958af90f4ae1c8ee5cd45517074bacd5f1388fdb5`
  - `SHA256SUMS` (309 bytes): `e909ac56738b71de485cfc46a9387058403419a8e0ad07e384138ff02e6e380a`
- Fresh Linux install measurement: `123.0 MiB` idle `MemoryCurrent`, 6 tasks,
  `1.05` CPU seconds startup-to-idle; 4 bundled starters (`StatePort-Catalog v1.0.0`,
  `main` docs updated at `0352b8b`).
- Full cross-platform primary journey remains `not_run` pending physical 16 GB
  Windows 11 PC testing and unattended cold reboot survival verification on
  `v0.1.0-alpha.28`.

## Secondary checks

- Repository validation (`scripts/validate_repo.py`), site quality checks
  (`scripts/check_site_quality.py`), and repository unit tests
  (`python3 -B -m unittest discover -s scripts -p 'test_*.py'`) run after site
  alignment updates.
- Immutable historical release trees under `download/0.1.0-alpha.*`,
  `download/*-manifests/`, and `download/install.sh` remain untouched.

## Artifacts

- GitHub Release page: `https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.28`
- Starter catalog release: `https://github.com/lennertvhoy/StatePort-Catalog/releases/tag/v1.0.0`
- Technical release files page: `download/technical-release-files.html`
- Supporting predecessor notes: `evidence/unified-alpha28-site-001/predecessor-notes.md`

## Limitations

- `v0.1.0-alpha.28` is an early-alpha **unsigned** prerelease; SHA-256 checksums
  verify file integrity only, not publisher identity.
- Windows requires WSL2 with Ubuntu 24.04 (`systemd=true`).
- Physical 16 GB Windows 11 PC testing, unattended cold reboot survival on
  `0.1.0-alpha.28`, measured hardware minimums, independent security review, and
  hands-on user, screen-reader, and touch testing remain open.
- Separate container image digests for `0.1.0-alpha.28` are not published in this
  prerelease.
- No secrets, private paths, or personal data are recorded here.
