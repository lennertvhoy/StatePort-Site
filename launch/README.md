# StatePort launch kit (Alpha.26)

Public announcement notes and verification commands for **StatePort Alpha.26** (`0.1.0-alpha.26`).

## Current status (updated 2026-12-14)

- Live site: <https://lennertvhoy.github.io/StatePort-Site/>
- Download guide: <https://lennertvhoy.github.io/StatePort-Site/download/>
- Release status and known limits: <https://lennertvhoy.github.io/StatePort-Site/releases/>
- Public source snapshot (archived read-only 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>
- Standalone templates (no installer needed): <https://github.com/lennertvhoy/ProjectState_Template> and <https://github.com/lennertvhoy/StudyState_Template>
- Alpha.26 installer SHA-256 (`download/install.sh`): `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`

## What was measured on Alpha.26

Measured on 22 October 2026 in a clean Windows 11 25H2 test virtual machine (KVM, 6 GiB RAM, 4 cores) with WSL2 and stock Ubuntu 24.04 (not yet verified on a physical Windows PC):

- One-line installer exited 0 in 466 seconds (about 8 minutes); a second run changed nothing.
- Bundled study sample ran end to end; `ProjectState_Template`, `StudyState_Template`, and `Decision Log` imported from public HTTPS URLs and ran their check actions.
- Browser interface worked in Microsoft Edge (applications, catalog, approvals, runs, receipts, backup, restore as a new application, rename, settings).
- Saved state survived a service restart and a full WSL shutdown (with `StatePortKeepAlive` restarting Ubuntu automatically in 68 seconds).
- `stateport uninstall` kept data, identical reinstall restored it, and `stateport purge` removed data and records (leaving any copied OpenCode sign-in; see `docs/security-and-privacy.html`).
- Idle WSL memory was about 1.2 GB (peaking around 1.6 GB), active 1.1 to 1.8 GB, zero swap; WSL disk grew by about 3.8 GB.

Not measured on Alpha.26: cold Windows reboot survival (test VM SSH dropped before observation), in-place upgrade from Alpha.24, template agent actions and chat (OpenCode's anonymous free route hit its usage limit during testing), and physical Windows PC hardware.

## Verification commands

```sh
curl -fsSL https://lennertvhoy.github.io/StatePort-Site/download/install.sh | sha256sum
# Expected: a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a  -

curl -fsSI https://lennertvhoy.github.io/StatePort-Site/ | head -1          # 200
curl -fsSI https://lennertvhoy.github.io/StatePort-Site/releases/ | head -1 # 200
```

Dry run in Ubuntu 24.04 on WSL2 (changes nothing, no `sudo`):

```sh
bash <(curl -fsSL https://lennertvhoy.github.io/StatePort-Site/download/install.sh) --transport-probe
```

## Included files

- `post-en.md` and `post-nl.md`: English and Dutch post copy for Alpha.26.
- `first-comment.md`: English and Dutch follow-up comment with links and the Alpha.26 installer SHA-256.
- `demo/stateport-demo-19s.mp4`: 19-second product UI clip (recorded on an earlier build; shows the study sample and receipt, no install).
- `screenshots/`: Product UI screenshots used on the site.
