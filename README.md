# StatePort Site

[StatePort](https://lennertvhoy.github.io/StatePort-Site/) is a local browser app for reviewing AI-assisted changes to projects and study plans. It keeps the files and a record of what you approved on your computer. This repository contains the public website, documentation and papers.

[Download the signed Alpha.41 prerelease](https://lennertvhoy.github.io/StatePort-Site/download/) for Linux x86-64 or Windows x64. Setup needs internet access. The ten bundled starters work offline without an AI account. Use sample data and keep backups. Physical Windows testing, cold reboot checks and independent security review remain open.

- Linux needs Python 3.11+, Git, the Python package manager `uv` and a systemd user session for background services.
- Native Windows needs Python 3.11+ and Git for Windows. It lacks Linux sandboxing. For Linux isolation, use Ubuntu 24.04 with systemd in Windows Subsystem for Linux 2 (WSL2).
- The [release record](https://lennertvhoy.github.io/StatePort-Site/releases/) covers signatures, checksums and older builds. The [Alpha.26 source snapshot](https://github.com/lennertvhoy/StatePort-Source) has been read-only since 13 December 2026.

Before extracting a ZIP, [check the signed checksum list and your file](https://lennertvhoy.github.io/StatePort-Site/docs/getting-started.html#current). The native shortcuts check signatures only when Cosign is installed. The historical `download/install.sh` installs Alpha.26. Keep it separate from Alpha.41.

## Review a coding agent’s work

Ask for a spelling correction. If the proposed change also removes a paragraph, reject it and request the smaller edit. Once applied, check the receipt and reopen the file to confirm the paragraph survived. Try the [scripted study sample](https://lennertvhoy.github.io/StatePort-Site/docs/study-state.html#try-sample) without a model. Before connecting a provider or enabling private GitHub synchronization, [review which data can leave your computer](https://lennertvhoy.github.io/StatePort-Site/docs/security-and-privacy.html#what-leaves).

Two versions of a database passed 11 of 12 checks. They failed different checks. Read the [field note](https://lennertvhoy.github.io/field-notes/harness-benchmark/) or [reproduce the 316-run benchmark analysis](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-empirical-benchmark-v1.0.html#reproduce-the-analysis) from saved results.

For plain files without the app, use [ProjectState](https://github.com/lennertvhoy/ProjectState_Template) to track a project or [StudyState](https://github.com/lennertvhoy/StudyState_Template) to plan study sessions. Both work with Git and a text editor.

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

## Preview the website locally

You need Git and Python 3.

```bash
git clone https://github.com/lennertvhoy/StatePort-Site.git
cd StatePort-Site
python3 -m http.server 4173 --bind 127.0.0.1
```

Then visit <http://127.0.0.1:4173>. To test audio seeking, use a server that supports byte ranges. With Caddy installed, stop the Python server and run `caddy file-server --listen 127.0.0.1:4173` in the same folder.

## Validate

In a second terminal at the repository root, run the checks below. To refresh homepage chapter times after editing the chapter file, run `python3 scripts/sync_overview_chapters.py` first.

```bash
python3 scripts/validate_repo.py
python3 scripts/check_site_quality.py
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/projectstate_gate.py
```

The last command checks the recorded acceptance criteria. Outstanding release tests can keep that check open after the site tests pass.

## Publishing

GitHub Pages serves the site from the `main` branch through GitHub's managed legacy Pages build. `.github/workflows/deploy-pages.yml` is manual-only. Pull requests run the non-deploying validation workflow.

## License

This repository has its own licensing boundary, independent of the StatePort application repository: site source code under MIT, written content and media under CC BY 4.0, and brand assets (name, shell mascot, and derivatives) all rights reserved. See `LICENSE`, `NOTICE`, and `LICENSES/`.
