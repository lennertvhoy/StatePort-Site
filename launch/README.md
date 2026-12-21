# StatePort launch kit (draft for 0.1.0-alpha.28)

Draft announcement notes and verification checks for **StatePort `0.1.0-alpha.28`**. Do not publish until final release archives, checksums, and the GitHub Release tag are published.

## Current status (updated 2026-12-21)

- Live site: <https://lennertvhoy.github.io/StatePort-Site/>
- Download guide: <https://lennertvhoy.github.io/StatePort-Site/download/>
- Release status and historical archives: <https://lennertvhoy.github.io/StatePort-Site/releases/>
- Starter catalog: <https://github.com/lennertvhoy/StatePort-Catalog/releases/tag/v1.0.0>
- Archived Alpha.26 source snapshot (read-only since 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>
- Standalone templates (no WSL or installer required): <https://github.com/lennertvhoy/ProjectState_Template> and <https://github.com/lennertvhoy/StudyState_Template>
- `0.1.0-alpha.28` local build digests (unsigned; GitHub Release publication pending): Linux ZIP `2ba5f3efb2c4b84e0c87dac77c81e77085f044247685adf6405c4e9a68956faf` · Windows ZIP `45c3b77640906830405938093b7097a789788eeb545666a46e1d7ba651264819` · Source bundle `ffe1b27ac799c830e6d9561958af90f4ae1c8ee5cd45517074bacd5f1388fdb5`

## Release facts to keep consistent before posting

- StatePort is one open-source local browser app (`0.1.0-alpha.28`). The cockpit interface (prototyped earlier as "Layer 9") is simply StatePort's main interface, not a separate edition.
- Targets: Linux x86-64 (native), Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled), Git source bundle, and optional container/Quadlet route.
- Windows uses WSL2 today because StatePort's sandbox and file checks rely on Linux namespaces and POSIX file permissions. A remote Linux host browser client is an unbuilt future option.
- Included starters (Project handoff, Recall practice, Renewal calendar, and Audience lab using 24 invented people) work offline after setup without an AI account.
- Open gaps: physical 16 GB Windows 11 PC untested, cold reboot survival unverified on `0.1.0-alpha.28`, hardware minimum unmeasured, manual sign-off and independent security review open.

## Verification commands (run once 0.1.0-alpha.28 is published)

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

- `post-en.md` and `post-nl.md`: English and Dutch LinkedIn drafts for `0.1.0-alpha.28`.
- `first-comment.md`: English and Dutch follow-up comments with links and verification placeholders.
- `demo/stateport-demo-19s.mp4`: 19-second product UI clip (recorded on an earlier build; shows the study sample and receipt, no install).
- `screenshots/`: Product UI screenshots used on the site.
