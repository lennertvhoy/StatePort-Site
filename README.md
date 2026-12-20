# StatePort Site

The public product overview, documentation, architecture papers, and release-status home for StatePort.

Live site: <https://lennertvhoy.github.io/StatePort-Site/>  
Public source snapshot (archived read-only on 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>

This repository hosts the public website for StatePort, a local browser UI for plain-file AI workflows. Two separate release channels exist.

- **Alpha.26 (`0.1.0-alpha.26`, signed, immutable)** is published under `download/0.1.0-alpha.26/` for Windows 11 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04. Its read-only source snapshot stays in [StatePort-Source](https://github.com/lennertvhoy/StatePort-Source) (archived 2026-12-13, still inspectable and clonable). The release status page (`releases/`) tracks Alpha.26 evidence. Alpha.26 does not include all features of Layer 9 Preview 1.1.
- **StatePort Layer 9 Preview 1.1 (unsigned separate preview)** targets native Linux x86-64 and Windows 11 x64 via WSL2 Ubuntu 24.04 with systemd. The browser interface listens on `http://127.0.0.1:21780` with two additional loopback service ports (`21790` and `21791`). Downloads are published on GitHub Releases as [StatePort-Layer9-Linux.zip](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Linux.zip), [StatePort-Layer9-Windows.zip](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Windows.zip), [SHA256SUMS](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/SHA256SUMS), and [StatePort-Layer9-Source.bundle](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Source.bundle). Four account-free local starters (Project handoff, Recall practice, Renewal calendar, and Audience lab using 24 invented people) live in [StatePort-Catalog](https://github.com/lennertvhoy/StatePort-Catalog) at release `v1.0.0`. No hardware minimum has been measured, and this preview has not been tested on physical hardware. See `docs/layer9-preview.html` and `catalog/`.

If you want active everyday plain-file AI workflows without installing either release, clone the standalone [ProjectState_Template](https://github.com/lennertvhoy/ProjectState_Template) or [StudyState_Template](https://github.com/lennertvhoy/StudyState_Template) repositories directly on GitHub.

Report bugs in [GitHub issues](https://github.com/lennertvhoy/StatePort-Site/issues) and suspected security vulnerabilities privately via [GitHub private vulnerability reporting](https://github.com/lennertvhoy/StatePort-Site/security/advisories/new) on this repository.

## Architecture

The site uses static HTML, CSS, and small progressive-enhancement JavaScript. There is no framework runtime, tracking script, remote font, or client-side data dependency. Core content remains readable without JavaScript.

- `assets/site.css` contains the visual system.
- `assets/site-enhancements.css` contains additive product, documentation, audio-player, responsive, print, and accessibility refinements.
- `assets/site.js` adds navigation, breadcrumbs, documentation grouping, page tables of contents, previous/next links, code copy, and the documentation filter.
- `assets/audio-player.js` powers the chaptered audio companions on the homepage and the Stateware v2.0 paper without inline scripts or event handlers.
- `papers/` is the public reading room for the Stateware v2.0 architecture paper.
- `docs/` holds setup, privacy, templates, backup, troubleshooting, and the StudyState walkthrough.
- `releases/` is the authoritative public release-status record.

## Run locally

```bash
python3 -m http.server 4173
```

Then visit <http://127.0.0.1:4173>.

## Validate

```bash
python3 scripts/validate_repo.py
python3 scripts/check_site_quality.py
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

The first script checks repository shape, local references, workflow integrity, contrast, and the public/private source boundary. The second checks page structure, entry-point metadata, image hints, captions, fragment links, the sitemap and manifest, tracking absence, and static asset budgets. The unit tests cover containment, contrast, support rendering, and site runtime contracts.

## Publishing

GitHub Pages serves the site from the `main` branch through GitHub's managed legacy Pages build: a push to `main` is picked up and served directly. `.github/workflows/deploy-pages.yml` is a manual-only custom workflow and is not the deployment provider. Pull requests run the non-deploying validation workflow.

## License

This repository has its own licensing boundary, independent of the StatePort implementation repository: site source code under MIT, written content and media under CC BY 4.0, and brand assets (name, shell mascot, and derivatives) all rights reserved. See `LICENSE` for the boundary, `NOTICE` for the asset inventory and attribution review, and `LICENSES/` for the full license texts.
