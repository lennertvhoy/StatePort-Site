# StatePort Site

The public website, documentation, architecture papers, and release-status record for StatePort.

Live site: <https://lennertvhoy.github.io/StatePort-Site/>  
Archived Alpha.26 source snapshot (read-only since 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>

StatePort is one open-source local browser app that keeps AI-assisted work, study plans, and project handoffs in plain files on your own computer. It checks proposed changes, waits for your explicit approval before writing, and records a receipt on disk.

- **Current published prerelease ([`v0.1.0-alpha.34`](https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.34), unsigned, SHA-256 verified):** One unified StatePort product across Linux x86-64 (native), Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled), a Git source bundle, and an optional container/Quadlet (systemd integration for rootless Podman containers) route. The browser interface listens on `http://127.0.0.1:21780` with loopback-only service ports `21790` and `21791`. Published SHA-256 digests and direct archive links are listed on `download/index.html` and `download/technical-release-files.html`. `0.1.0-alpha.34` adds real workspace mounting in chat (`none`/`read`/`edit`), inline harness/model/isolation/tool-mode/budget switching across 6 coding CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) in bubblewrap and rootless Podman, backed-up app removal, OpenCode v2 model discovery (`14` models), **Coding provider** in Settings, plain-language `workspace_authority_missing` copy, and a mobile layout fix. Network and secret hardening in `read`/`edit`, per-conversation turn snapshots, wiring `workspaceDiff` into the reviewed apply flow, `#/updater` 409 when no updater state file exists, physical 16 GB Windows 11 PC testing, cold reboot survival on `0.1.0-alpha.34`, hardware minimums, independent security review, and hands-on user, screen-reader, and touch testing remain open.
- **10 included offline starters:** All 10 offline, stdlib-only starters from [StatePort-Catalog (`main` @ `4bd149e`)](https://github.com/lennertvhoy/StatePort-Catalog/tree/main) ship bundled in `0.1.0-alpha.34`: Audience lab (24 invented people), Decision log, Expense ledger, Project handoff, Incident postmortem, Lesson prep, Meeting notes, Reading queue, Recall practice, and Renewal calendar. They need no AI account and work offline after setup. (The earlier [`v1.0.0`](https://github.com/lennertvhoy/StatePort-Catalog/releases/tag/v1.0.0) tag contains only the original 4 standalone ZIP archives.)
- **Why WSL2 on Windows today:** StatePort's sandbox and file checks rely on Linux namespaces and POSIX file permissions. A remote Linux host browser client is an unbuilt future option.
- **Plain-file templates (no WSL required):** Clone [ProjectState_Template](https://github.com/lennertvhoy/ProjectState_Template) or [StudyState_Template](https://github.com/lennertvhoy/StudyState_Template) directly on Windows, macOS, or Linux in any editor or AI tool.
- **Historical archives (immutable):** Earlier releases (`Layer 9 Preview 1.1`, `Layer 9 Preview 1`, signed `0.1.0-alpha.26`, and older alphas) remain preserved under `releases/` and `download/` for history only. Do not mix files across versions.

Report bugs in [GitHub issues](https://github.com/lennertvhoy/StatePort-Site/issues) and suspected security vulnerabilities privately via [GitHub private vulnerability reporting](https://github.com/lennertvhoy/StatePort-Site/security/advisories/new).

## Architecture

The site uses static HTML, CSS, and small progressive-enhancement JavaScript. There is no framework runtime, tracking script, remote font, or client-side data dependency. Core content remains readable without JavaScript.

- `assets/site.css` contains the visual system.
- `assets/site-enhancements.css` contains additive product, documentation, audio-player, responsive, print, and accessibility refinements.
- `assets/site.js` adds navigation, breadcrumbs, documentation grouping, page tables of contents, previous/next links, code copy, and the documentation filter.
- `assets/audio-player.js` powers the chaptered audio companions on the homepage and papers without inline scripts or event handlers.
- `papers/` holds the architecture and implementation papers.
- `docs/` holds setup, privacy, templates, backup, troubleshooting, and walkthrough guides.
- `releases/` is the public release-status record and chronological history.

## Run locally

```bash
git clone https://github.com/lennertvhoy/StatePort-Site.git
cd StatePort-Site
python3 -m http.server 4173
```

Then visit <http://127.0.0.1:4173>.

## Validate

```bash
python3 scripts/validate_repo.py
python3 scripts/check_site_quality.py
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

## Publishing

GitHub Pages serves the site from the `main` branch through GitHub's managed legacy Pages build. `.github/workflows/deploy-pages.yml` is manual-only. Pull requests run the non-deploying validation workflow.

## License

This repository has its own licensing boundary, independent of the StatePort application repository: site source code under MIT, written content and media under CC BY 4.0, and brand assets (name, shell mascot, and derivatives) all rights reserved. See `LICENSE`, `NOTICE`, and `LICENSES/`.
