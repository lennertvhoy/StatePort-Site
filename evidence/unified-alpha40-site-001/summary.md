# StatePort 0.1.0-alpha.40 • 21 December 2026

## Primary journey

- Result: passed
- Exit code: 0
- Command: python3 -IB stateport-linux.pyz public-profile --port 21780
- Environment: Linux x86-64, clean user installation on port 21780

Upgraded the running Linux installation to `0.1.0-alpha.40` after keeping the previous release directory and local backup for rollback. `GET /health` returned OK (`0.1.0-alpha.40`), all three systemd user services (`web`, `api`, `worker`) reported `active`, and the upgraded `audience-lab` starter (18 actions, pure Python stdlib + SQLite) seeded cleanly from `catalog-bundle.json`.

## Secondary checks

- Backend: `ruff check` clean; pytest (`test_assistant_edit_apply.py` + 4 regression suites) **140 passed**; `verify_starter_catalog.py` **10/10 verified** (`test_verify_starter_catalog` **11/11**, `test_catalog_seed` **14/14**, `test_web_control` **23/23**, seeded `audience-lab` **16/16**).
- Frontend `npm run check:frontend`: exit `0` (**147/147 Vitest files / 2,017/2,017 tests**, `tsc -b --noEmit`, `eslint .`, `vite build`, bundle budget `2,797,301` bytes, `0` violations).
- Live multi-turn test on a fresh `Audience lab` install: `agy / gemini-helium-low` read, automatic fallback to `opencode / deepseek-v4.1-flash-free`, staged edit `notes/cdp-gap-summary.md` approved and applied to disk, and live Repair agent fixed the budget and issued a receipt.
- Local release build and audit: `StatePort-0.1.0-alpha.40-Linux.zip`, `StatePort-0.1.0-alpha.40-Windows.zip`, `StatePort-0.1.0-alpha.40-Source.bundle`, and `stateport-linux.pyz` built from audited public snapshot `9e475b688ae02c6427d9a82a3193f7510b12871d`.

## Artifacts

[Unsigned prerelease](https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.40)

- Source commit: `eb574ab2a590215d35173f658b681e1789c0ce76` (tree `964821d07f3c9934d004f3c25afd83e86dce2b55`)
- Audited public snapshot: `9e475b688ae02c6427d9a82a3193f7510b12871d` (tree `9f85a064e960c7f49fc4791c233708d4331ee5de`)
- Snapshot gateway receipt digest: `sha256:0a658be1918c5aebae95b71bc6f97956d810409cd518ca5128c2a8284b607722`
- Web build digest: `bf70c91feac5a1909db1576c45bbcb5dc7f32dd3e1cdd848bdf8d34024248838`
- Catalog bundle (`catalog-bundle.json`): `abde77ffc4cb2d8b40a868ed91c6f6bdaad96aefa00a997b0618f4db7dd24687` (`audience-lab` commit `5c1e038473febdb1e274625b8e12f7adcb693f5a`, 18 actions)
- `StatePort-0.1.0-alpha.40-Linux.zip`: `9,943,812` bytes, SHA-256 `284d3d6ede491c8792d26bca0c03a165dd1e97e6d0c76628c8b4af5d4ba0ea8b`
- `StatePort-0.1.0-alpha.40-Windows.zip`: `9,975,612` bytes, SHA-256 `3957f892343b1fb7a3818b3f130375942f3996c960e8de2e43ddf9fdd31899af`
- `StatePort-0.1.0-alpha.40-Source.bundle`: `8,877,115` bytes, SHA-256 `261125418d24d93772813a0cb8ce1ed12811f8bd24e24e37521547e2f89115f6`
- `stateport-linux.pyz` (inside zips): `9,909,540` bytes, SHA-256 `33c9098d3080ad4db2b79008ac73d4eb264feb0089c08112a05cabcced7ab6ba`

## Limitations

Unsigned prerelease; `SHA256SUMS` verifies file integrity, not publisher identity. Physical 16 GB Windows 11 laptop testing, cold reboot survival, signed build provenance, and a 5-maintainer pilot remain open. External CLI harnesses do not yet emit structured byte-range read spans (`channel: uninstrumented CLI`). HTTP `/v1/approvals` returns pending rows only (no decided-history endpoint yet), and structured `contextChips` are forwarded as bounded `[Attached context]` text references. A pre-fix `assistant.edit` run created before the closure-receipt fix remains `INTERRUPTED` in historical logs (its applied file stayed intact).
