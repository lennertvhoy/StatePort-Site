# Unified StatePort v0.1.0-alpha.29 — release and site record

Current-view evidence entry for `unified-alpha29-site-001` (2026-12-21). Earlier
historical evidence remains preserved under `evidence/alpha16-public-install-001/`,
`evidence/alpha17-public-install-001/`, `evidence/alpha20-public-install-001/`,
and `evidence/unified-alpha28-site-001/`.

## Primary journey

Environment: published unsigned GitHub Release prerelease `v0.1.0-alpha.29`
(https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.29),
verified anonymously via `curl` and `sha256sum --check` on 2026-12-21. Clean audited
public snapshot commit: `8190c97dce9e2ef82d5c18db6a897c6f82f36753` (tree
`db1a7573774e4f05703fa0acabb16cf05dd94d05`).

Observed facts:
- Published release assets and SHA-256 digests:
  - `StatePort-0.1.0-alpha.29-Linux.zip` (9,377,115 bytes): `43b8d9c24a594e3223c86183f14aa052ed2c7461bbc33d05e4c787d0f6ea509b`
  - `StatePort-0.1.0-alpha.29-Windows.zip` (9,409,007 bytes): `fa8c5a6809420cd80c8a1b9ff9e8efb102e9be1557b621bddb4d70607aa87720`
  - `StatePort-0.1.0-alpha.29-Source.bundle` (8,350,951 bytes): `9fda86f64a78d3a415803dcc65d59e1eddbf17f0b0d8191ed66e771275fed565`
  - `SHA256SUMS` (309 bytes): `c453848583634416004da2a72df42860b11d8c3dbaf7b42494eba3f37d805822`
- Fresh disposable zero-Node Linux install (no `node` and no `npm` on `PATH`):
  finished in **2 seconds**; **`117.0 MiB`** idle `MemoryCurrent`, 6 tasks,
  `1.01` CPU seconds; unauthenticated `/v1/status` returned `401`;
  `stateport rollback --list` and `stateport mcp` verified live (`isError: false`).
- Full cross-platform primary journey remains `not_run` pending physical 16 GB
  Windows 11 PC testing and unattended cold reboot survival on `v0.1.0-alpha.29`.

## Limitations

- `v0.1.0-alpha.29` is an early-alpha **unsigned** prerelease; SHA-256 checksums
  verify file integrity only, not publisher identity.
- Windows requires WSL2 with Ubuntu 24.04 (`systemd=true`).
- Physical 16 GB Windows 11 PC testing, unattended cold reboot survival,
  blind 5-user testing (Cards A-E with 1 planted subtle error), measured hardware
  minimums, and independent security review remain open.

## Secondary checks

- Product tests on source commit `be258c18fef7baad0dadb073158b55d7528a0d46`: web `typecheck` OK, `lint` OK, 142/142 test files (1,968/1,968 tests), `vite build` OK, `check:bundle` OK (88 files, 2,651,006 B, 0 violations); new Python suites 88 passed, 1 skipped; public export allowlist & snapshot tests 37 passed, 1 skipped; `materialize_public_snapshot.py` `passed` (1,575 audited files, 0 findings).
- Repository validation (`scripts/validate_repo.py`), site quality checks (`scripts/check_site_quality.py`), and repository unit tests run after site alignment updates.
- Immutable historical release trees under `download/0.1.0-alpha.*`, `download/*-manifests/`, and `download/install.sh` remain untouched.

## Artifacts

- GitHub Release page: `https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.29`
- Starter catalog release: `https://github.com/lennertvhoy/StatePort-Catalog/releases/tag/v1.0.0`
- Direction and roadmap paper: `papers/stateport-direction-and-roadmap-v1.0.html`
- Supporting predecessor notes: `evidence/unified-alpha29-site-001/predecessor-notes.md`
