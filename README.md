# StatePort Site

The public product overview, documentation, architecture papers, and release-status home for StatePort.

Live site: <https://lennertvhoy.github.io/StatePort-Site/>  
Public source repository: <https://github.com/lennertvhoy/StatePort-Source>

This repository keeps the public website separate from the private implementation repository. The release status page (`releases/`) is the authoritative public record for availability and release evidence. The current public alpha is **Alpha.26** (`0.1.0-alpha.26`), with signed release artifacts published under `download/0.1.0-alpha.26/` and the public source snapshot in [StatePort-Source](https://github.com/lennertvhoy/StatePort-Source), while canonical development Git and its history remain private.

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
