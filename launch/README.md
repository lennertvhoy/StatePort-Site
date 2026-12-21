# StatePort launch kit (draft for v0.1.0-alpha.35)

Draft announcement notes and verification checks for **StatePort `v0.1.0-alpha.35`** (unsigned prerelease on GitHub Releases, updated 2026-12-21). These files remain drafts; do not post automatically.

## Current status (updated 2026-12-21)

- Live site: <https://lennertvhoy.github.io/StatePort-Site/>
- GitHub Release (`v0.1.0-alpha.35`, unsigned prerelease): <https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.35>
- Source commit: `e53f778045d9a9bc084c09a7fa4e05a7484ea306` · Audited public snapshot: `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6` · Tree: `b2a0944be4c6e41533efe5691e844482bd4e369e`
- Download guide: <https://lennertvhoy.github.io/StatePort-Site/download/>
- Release status and historical archives: <https://lennertvhoy.github.io/StatePort-Site/releases/>
- Starter catalog (`main` @ `4bd149e`, 10 offline stdlib-only starters): <https://github.com/lennertvhoy/StatePort-Catalog>
- Archived Alpha.26 source snapshot (read-only since 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>
- Standalone templates (no WSL or installer required): <https://github.com/lennertvhoy/ProjectState_Template> and <https://github.com/lennertvhoy/StudyState_Template>
- Historical Alpha.26 one-line installer only (`download/install.sh`, not for `v0.1.0-alpha.35`): SHA-256 `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`

## Release facts to keep consistent before posting

- StatePort is one open-source local browser app (`0.1.0-alpha.35`, unsigned prerelease, SHA-256 verified). The cockpit interface (prototyped earlier as "Layer 9") is StatePort's main interface, not a separate edition.
- Zero-Node prebuilt web UI embedded inside `stateport-linux.pyz`.
- Targets: Linux x86-64 (native), Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled), Git source bundle, and optional container/Quadlet route.
- Windows uses WSL2 today because StatePort's sandbox and file checks rely on Linux namespaces and POSIX file permissions. A remote Linux host browser client is an unbuilt future option.
- **10 bundled offline, stdlib-only starters** (`StatePort-Catalog` `main` @ `4bd149e`): `audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`. All 10 work offline without an AI account.
- **Key live capabilities in `0.1.0-alpha.35`:**
  - All 6 coding CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) run inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus explicit `127.0.0.1:8414` loopback relay for `pi`) and `ll_exec.py` (Python `ctypes` Landlock clamped to probed ABI + seccomp `io_uring` `EPERM` block).
  - `kernel_probe.py` emits a live 2-line `KERNEL`/`PARITY` Proof Card header in `OrchestrationBar` and `/v1/sandbox/selftest` (checks `bwrap >= 0.12.0` for `CVE-2026-87766`/`CVE-2026-41163`, `CVE-2026-145930` "Dirty Wrap" kernel floors `7.3.9`/`6.18.68` + `tls` module load state, and WSL interop).
  - Secret masking (`--dev-bind /dev/null` in bubblewrap / `:ro` `/dev/null` in Podman), hardlink rejection (`st_nlink > 1`), `lstat` diff checks, startup orphan staging sweep, `edit`-mode `workspaceDiff` -> `stateport.file-change-proposal/v1` + `risk_tiers` badges, `backup_crypt` + `keyring_store` status wiring, `cli-paths.json` owner/permission checks, `mcp_server.py` `stateport_host_capabilities` + `layer85.*` `_meta` validation, `#/updater` HTTP `200 OK` (`no_state`), and `claim_verify.py` (byte-range `OPEN_READ` spans require tool/MCP wrappers because Landlock logs denials rather than full-file reads).
  - Backed-up app removal (`DELETE /v1/instances/<id>?mode=archive|remove` writing `metadata.json` + `snapshot.tar.gz`) and OpenCode v2 model discovery (`--standalone --log-level error`, 14 models).
- **Open honest-alpha gaps:** unsigned prerelease (SHA-256 verified); repo-local CLI config isolation and per-conversation turn snapshots remain open; byte-range `OPEN_READ` span tracking requires tool/MCP wrappers; physical 16 GB Windows 11 PC untested, cold reboot survival unverified on `0.1.0-alpha.35`, hardware minimum unmeasured, blind 5-user usability test and independent security review open.

## Verification commands (published v0.1.0-alpha.35)

```sh
# Linux / WSL2 Ubuntu (folder containing downloaded archive and SHA256SUMS)
sha256sum --check SHA256SUMS --ignore-missing

curl -fsSI https://lennertvhoy.github.io/StatePort-Site/ | head -1          # 200
curl -fsSI https://lennertvhoy.github.io/StatePort-Site/download/ | head -1 # 200
curl -fsSI https://lennertvhoy.github.io/StatePort-Site/releases/ | head -1 # 200
```

```powershell
# Windows PowerShell
Get-FileHash -Algorithm SHA256 .\StatePort-Windows.zip
```

## Included draft files

- `post-en.md` and `post-nl.md`: English and Dutch LinkedIn drafts for `0.1.0-alpha.35`.
- `first-comment.md`: English and Dutch follow-up comments with links and verification commands.
- `demo/stateport-demo-19s.mp4`: 19-second product UI clip (recorded on an earlier build; shows the study sample and receipt, no install).
- `screenshots/`: Product UI screenshots used on the site.
