# StatePort 0.1.0-alpha.39 • 21 December 2026

## Primary journey

- Result: passed
- Exit code: 0
- Command: python3 -IB stateport-linux.pyz public-profile --port 21780
- Environment: Linux x86-64, clean user installation on port 21780

Upgraded the running Linux installation from `0.1.0-alpha.38` to `0.1.0-alpha.39` after taking a consistent local data backup and keeping the previous release directory for instant rollback. `GET /health` returned `0.1.0-alpha.39` and all three systemd user services (`web`, `api`, `worker`) reported `active`.

## Secondary checks

- Backend pytest (5 suites including `test_conversation_orchestration.py`, `test_recovery_agent.py`, `test_github_sync.py`, `test_layer85_check_diff.py`, `test_service_process_startup.py`): **111 passed in 2.16s**; `ruff check` clean.
- Frontend `npm run check:frontend`: exit `0` (**147/147 Vitest files / 2,002 tests**, `tsc`, `eslint`, `vite build`, bundle `2,785,566` bytes, `0` violations).
- Live headless Chromium end-to-end suite: **205/205 moves passed** across four multi-step workflows (desktop, tablet, phone, Focus Mode restore pill at `1164x654`, Repair agent drawer, GitHub sync validation, check comparison, and edge cases).
- Live Repair agent check on unknown-provider-outcome interruption classified `provider_timed_out` and surfaced the matching budget-increase action.
- Disposable bare-remote persistence test: automated stateware commit and push succeeded, fresh clone matched, secret file `.env` refused (`409`), and non-fast-forward divergence refused (`409`).
- Anonymous download + `sha256sum --check SHA256SUMS`: **OK** for all three release archives.

## Artifacts

[Unsigned prerelease](https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.39)

- Source commit: `71044eed2933960b5ec9ce51a875d3de0badd3a6`
- Audited public snapshot: `e2bcc785b298acfb6749525fd91015ceffec3258` (tree `db21094d02ca8003223e0c4f86bbd28fa562288b`)
- `StatePort-0.1.0-alpha.39-Linux.zip` SHA-256 `3d4cdc329de2b6fbff9528dd710da0a663cae85b9a52c670ebd500d082cf63f2`
- `StatePort-0.1.0-alpha.39-Windows.zip` SHA-256 `56298c3f5e267dcebb56a469b4eef345d97f7008855597f0e2d576453965a6f0`
- `StatePort-0.1.0-alpha.39-Source.bundle` SHA-256 `76770c00aab031f09e8d4511eb94dbe20b71df55edc381918f6bebca3780b13a`

## Limitations

Unsigned prerelease; `SHA256SUMS` verifies file integrity, not publisher identity. Physical 16 GB Windows 11 laptop testing, cold reboot survival, signed build provenance, uninstrumented CLI byte-range read spans (`outside_observed_channel`), and a 5-maintainer pilot remain open.
