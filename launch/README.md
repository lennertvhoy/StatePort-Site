# StatePort launch kit (draft for v0.1.0-alpha.36)

Draft announcement notes and verification checks for **StatePort `v0.1.0-alpha.36`** (unsigned prerelease on GitHub Releases, updated 2026-12-21). These files remain drafts; do not post automatically.

## Current status (updated 2026-12-21)

- Live site: <https://lennertvhoy.github.io/StatePort-Site/>
- GitHub Release (`v0.1.0-alpha.36`, unsigned prerelease): <https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.36>
- Source commit: `d51cecef598a728934c021525d8059066cfbd512` · Audited public snapshot: `a4389ad1015ed74a22d4e764e07b9985bab74085` · Tree: `179e0cede6424c9bd10446979dc44846fe093dce`
- Published artifacts (`SHA256SUMS`, `309` bytes, SHA-256 `238988ddfa9b70aa0fb13bde6c50f8eaed879ca6c0ea9217eb73170b14ed8681`):
  - `StatePort-0.1.0-alpha.36-Linux.zip`: `9748751` bytes, SHA-256 `92b724223b8e7708532c60aa37c09e78417f66dc35f656360c45950c2e0841ce`
  - `StatePort-0.1.0-alpha.36-Windows.zip`: `9781006` bytes, SHA-256 `a2ef6aa9ec5b6f003653c5ac683bd2ee9db618aab0a47e020f46e74a56991d95`
  - `StatePort-0.1.0-alpha.36-Source.bundle`: `8706900` bytes, SHA-256 `1d3f659461eb2db24b5fbe396a47593a084fae9a1e60b5e44e116be641b09f65`
- Download guide: <https://lennertvhoy.github.io/StatePort-Site/download/>
- Release status and historical archives: <https://lennertvhoy.github.io/StatePort-Site/releases/>
- Starter catalog (`main` @ `4bd149e`, 10 offline stdlib-only starters): <https://github.com/lennertvhoy/StatePort-Catalog>
- Archived Alpha.26 source snapshot (read-only since 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>
- Standalone templates (no WSL or installer required): <https://github.com/lennertvhoy/ProjectState_Template> and <https://github.com/lennertvhoy/StudyState_Template>
- Historical Alpha.26 one-line installer only (`download/install.sh`, not for `v0.1.0-alpha.36`): SHA-256 `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`

## Release facts to keep consistent before posting

- StatePort is one open-source local browser app (`0.1.0-alpha.36`, unsigned prerelease, SHA-256 verified). The cockpit interface (prototyped earlier as "Layer 9") is StatePort's main interface, not a separate edition.
- Zero-Node prebuilt web UI embedded inside `stateport-linux.pyz`.
- Targets: Linux x86-64 (native), Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled), Git source bundle, and optional container/Quadlet route.
- Windows uses WSL2 today because StatePort's sandbox and file checks rely on Linux namespaces and POSIX file permissions. A remote Linux host browser client is an unbuilt future option.
- **10 bundled offline, stdlib-only starters** (`StatePort-Catalog` `main` @ `4bd149e`): `audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`. All 10 work offline without an AI account.
- **What's new in `0.1.0-alpha.36`:**
  - Always-visible Composer model/reasoning/Auto pill (`ModelSwitcherPopover.tsx`) synced live with `OrchestrationBar` and Coding provider settings.
  - Live grouped model dropdown via cached (300 s) `GET /v1/provider/models?providerId=<id>[&refresh=1]` (`opencode`: 10 curated `free`/`subscription`, `agy`: 23, `pi`: 2 local, `claude`: 4 aliases, `codex`: 1, `gemini`: 3), plus Refresh and Custom ID toggle.
  - Reasoning effort chips (`Auto`, `Low`, `Med`, `High`, `XHigh`, `Max`) wired to CLI flags where supported (`agy --effort`, `claude --effort`, `pi --thinking`).
  - Quota-safe `Auto` router (`opencode/deepseek-v4.1-flash-free` -> `agy/gemini-helium-low` -> `pi/default`; never silently selects paid Codex or Claude accounts).
  - `agy` read-only chat fix (`_AGY_READ_SETTINGS` allow-rules for `read(*)` and read-only commands, plus `provider_permission_denied`, `provider_timed_out`, `provider_upstream_unavailable` classifications).
- **Retained sandbox baseline from `0.1.0-alpha.35`:** all 6 coding CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) run inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus explicit `127.0.0.1:8414` loopback relay for `pi`), `ll_exec.py` (Landlock clamped to probed ABI + seccomp `io_uring` `EPERM` block), `kernel_probe.py` 2-line `KERNEL`/`PARITY` Proof Card header and `/v1/sandbox/selftest`, `/dev/null` secret masking, hardlink rejection (`st_nlink > 1`), `lstat` diff checks, orphan staging sweep, staged `edit`-mode `stateport.file-change-proposal/v1` + `risk_tiers` badges, `backup_crypt` + `keyring_store` status wiring, `cli-paths.json` permission checks, `mcp_server.py` `stateport_host_capabilities` + `layer85.*` `_meta` validation, `#/updater` HTTP `200 OK` (`no_state`), `claim_verify.py`, and backed-up app removal.
- **Verified tests (`0.1.0-alpha.36`):** backend pytest (6 suites) `149 passed in 43.72s`; frontend `npm run check:frontend` exit 0 (143 Vitest files, bundle budget `2,711,613` bytes, 0 violations); live headless Chromium on `127.0.0.1:18780` with read-only 796-file / 28.6 MB workspace (`bwrap 0.13.1`, Landlock ABI 11, `io_uring` blocked): `GET /v1/provider/models` HTTP 200 across all 6 CLIs, `agy` `"hi there, lest study"` completed in `8.9s` (`30,604 in / 1,096 out`), `Auto` turn completed in `4.2s`, mobile `390x844` `scrollWidth: 390`, `0` console/HTTP/page errors.
- **Open honest-alpha gaps:** unsigned prerelease (SHA-256 verified); `agy` `/dev/ptmx` `EACCES` fallback to read-only file lookup; brief ~1s Composer pill lag on `Auto` toggle; transcript ordering quirk for historical cancelled/error replies; `opencode` shows 10 curated models; repo-local CLI config isolation and per-conversation turn snapshots remain open; byte-range `OPEN_READ` span tracking requires tool/MCP wrappers; physical 16 GB Windows 11 PC untested, cold reboot survival unverified on `0.1.0-alpha.36`, hardware minimum unmeasured, blind 5-user usability test and independent security review open.

## Verification commands (published v0.1.0-alpha.36)

```sh
# Linux / WSL2 Ubuntu (folder containing downloaded archive and SHA256SUMS)
sha256sum --check SHA256SUMS --ignore-missing

curl -fsSI https://lennertvhoy.github.io/StatePort-Site/ | head -1          # 200
curl -fsSI https://lennertvhoy.github.io/StatePort-Site/download/ | head -1 # 200
curl -fsSI https://lennertvhoy.github.io/StatePort-Site/releases/ | head -1 # 200
```

```powershell
# Windows PowerShell
Get-FileHash -Algorithm SHA256 .\StatePort-0.1.0-alpha.36-Windows.zip
```

## Included draft files

- `post-en.md` and `post-nl.md`: English and Dutch LinkedIn drafts for `0.1.0-alpha.36`.
- `first-comment.md`: English and Dutch follow-up comments with links and verification commands.
- `demo/stateport-demo-19s.mp4`: 19-second product UI clip (recorded on an earlier build; shows the study sample and receipt, no install).
- `screenshots/`: Product UI screenshots used on the site.
