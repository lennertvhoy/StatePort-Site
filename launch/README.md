# StatePort launch kit (draft for v0.1.0-alpha.34)

Draft announcement notes and verification checks for **StatePort `v0.1.0-alpha.34`** (unsigned prerelease on GitHub Releases, updated 2026-12-21). These files remain drafts; do not post automatically.

## Current status (updated 2026-12-21)

- Live site: <https://lennertvhoy.github.io/StatePort-Site/>
- GitHub Release (`v0.1.0-alpha.34`, unsigned prerelease): <https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.34>
- Source commit: `49911dac` · Audited public snapshot: `6126fb5d63b3b80edb7428f6452c93806cb73c7a` · Tree: `43a1ff0fb9ef665e4870b2186cd19a4ff4dda32e`
- Download guide: <https://lennertvhoy.github.io/StatePort-Site/download/>
- Release status and historical archives: <https://lennertvhoy.github.io/StatePort-Site/releases/>
- Starter catalog (`main` @ `4bd149e`, 10 offline stdlib-only starters): <https://github.com/lennertvhoy/StatePort-Catalog>
- Archived Alpha.26 source snapshot (read-only since 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>
- Standalone templates (no WSL or installer required): <https://github.com/lennertvhoy/ProjectState_Template> and <https://github.com/lennertvhoy/StudyState_Template>
- Historical Alpha.26 one-line installer only (`download/install.sh`, not for `v0.1.0-alpha.34`): SHA-256 `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`

## Release facts to keep consistent before posting

- StatePort is one open-source local browser app (`0.1.0-alpha.34`, unsigned prerelease, SHA-256 verified). The cockpit interface (prototyped earlier as "Layer 9") is StatePort's main interface, not a separate edition.
- Zero-Node prebuilt web UI embedded inside `stateport-linux.pyz`.
- Targets: Linux x86-64 (native), Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled), Git source bundle, and optional container/Quadlet route.
- Windows uses WSL2 today because StatePort's sandbox and file checks rely on Linux namespaces and POSIX file permissions. A remote Linux host browser client is an unbuilt future option.
- **10 bundled offline, stdlib-only starters** (`StatePort-Catalog` `main` @ `4bd149e`): `audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`. All 10 work offline without an AI account.
- **Key live capabilities in `0.1.0-alpha.34`:** workspace mounting and tool modes (`none` / `read` / `edit`, default `read` via kernel `--ro-bind`/`:ro`; `edit` uses an isolated staging copy with SHA-256 `workspaceDiff`, live apply not wired yet); inline conversation switcher across 6 harnesses (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`), model, isolation (`auto`/`bwrap`/`container`/`host`), tool mode, and turn budgets; backed-up app removal (`DELETE /v1/instances/<id>?mode=archive|remove` writing `metadata.json` + `snapshot.tar.gz`); OpenCode v2 model discovery (`--standalone --log-level error`, 14 models).
- **Open honest-alpha gaps:** unsigned prerelease (SHA-256 verified); BYO CLI `bwrap --share-net` / Podman `--network host` (vs OpenCode TLS egress allowlist proxy); secret masking in mounted `/work`, repo-local CLI config isolation, per-conversation turn snapshots, `workspaceDiff` -> Proposal/Approval/Apply, and `#/updater` 409 remain open; physical 16 GB Windows 11 PC untested, cold reboot survival unverified on `0.1.0-alpha.34`, hardware minimum unmeasured, blind 5-user usability test and independent security review open.

## Verification commands (published v0.1.0-alpha.34)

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

- `post-en.md` and `post-nl.md`: English and Dutch LinkedIn drafts for `0.1.0-alpha.34`.
- `first-comment.md`: English and Dutch follow-up comments with links and verification commands.
- `demo/stateport-demo-19s.mp4`: 19-second product UI clip (recorded on an earlier build; shows the study sample and receipt, no install).
- `screenshots/`: Product UI screenshots used on the site.
