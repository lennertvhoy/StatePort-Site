# StatePort 0.1.0-alpha.38 • 21 December 2026

## Primary journey

- Result: passed
- Exit code: 0
- Command: python3 -IB stateport-linux.pyz public-profile --port 21780
- Environment: Linux x86-64, clean user installation on port 21780

Upgraded the running Linux installation from `0.1.0-alpha.37` to `0.1.0-alpha.38` after backing up local data and keeping the previous release directory for instant rollback. `GET /health` returned `0.1.0-alpha.38` and all three systemd user services (`web`, `api`, `worker`) reported `active`.

## Secondary checks

- Backend pytest (9 suites including `test_github_sync.py`, `test_recovery_agent.py`, `test_layer85_check_diff.py`): **240 passed in 12.91s**; `ruff check` clean.
- Frontend `npm run check:frontend`: exit `0` (**146/146 Vitest files / 1,999 tests**, `tsc`, `eslint`, `vite build`, bundle `2,780,812` bytes, 0 violations).
- Live API checks on `127.0.0.1:18780`: `GET /v1/github/auth` (`200`), `GET /v1/github/repos` (`200`), instance `github-sync` status (`200`), `GET /v1/layer85/restore-demo` (`200`, 18 rows / 54 outcomes), `POST /v1/recovery/diagnose` (`200`, `provider_timed_out`).
- Live headless Chromium (`1440x900` and `390x844`): Overview GitHub card rendered, Settings GitHub sync group rendered, Focus Mode hid the sidebar/header chrome and exited on `Escape`, `Fix with agent` drawer opened cleanly, all three mobile views measured `scrollWidth=390`, `0` console/page/HTTP errors.
- Anonymous download + `sha256sum --check SHA256SUMS`: **OK** for all three release archives.

## Artifacts

[Unsigned prerelease](https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.38)

- Source commit: `b734576d7d45a2abbaa6de31032ac4fa91b177ee`
- Audited public snapshot: `b89b30cabe2a30010baa5621d20b6b26ea99a98f` (tree `02fd8e6f709ceeae7551bf88858feb9ab9af0655`)
- `StatePort-0.1.0-alpha.38-Linux.zip` SHA-256 `3b257decfd293947abfa90a6df041f82f53b48dc4dc882b73037b9f96757fb46`
- `StatePort-0.1.0-alpha.38-Windows.zip` SHA-256 `5abf3626d8611f558189c9c630fcbe0f1dbd9551099afeaf9dbe847bbf98af6f`
- `StatePort-0.1.0-alpha.38-Source.bundle` SHA-256 `3c04915326abb99c8657906ec5c42fa02f6de892ea4575edfbd7057d69c9a06e`

## Limitations

Unsigned prerelease; `SHA256SUMS` verifies file integrity, not publisher identity. Physical 16 GB Windows 11 laptop testing, cold reboot survival, signed build provenance, and a 5-maintainer pilot remain open.
