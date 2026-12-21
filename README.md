# StatePort Site

The public website, documentation, architecture papers, and release-status record for StatePort.

Live site: <https://lennertvhoy.github.io/StatePort-Site/>  
Archived Alpha.26 source snapshot (read-only since 2026-12-13): <https://github.com/lennertvhoy/StatePort-Source>

StatePort is one open-source local browser app that keeps AI-assisted work, study plans, and project handoffs in plain files on your own computer. It checks proposed changes, waits for your explicit approval before writing, and records a receipt on disk.

- **Current prerelease ([`v0.1.0-alpha.39`](https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.39), unsigned):** One unified StatePort product across Linux x86-64 (native), Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled), a Git source bundle, and an optional container/Quadlet (systemd integration for rootless Podman containers) route. The browser interface listens on `http://127.0.0.1:21780` with loopback-only service ports `21790` and `21791`. Release links and SHA-256 verification instructions are listed on `download/index.html` and `download/technical-release-files.html` (source commit `71044eed2933960b5ec9ce51a875d3de0badd3a6`, public snapshot `e2bcc785b298acfb6749525fd91015ceffec3258`). `0.1.0-alpha.39` adds the integrated **Fix with agent** repair drawer (`POST /v1/recovery/diagnose`, `POST /v1/recovery/apply`) across conversation, page, and proposal errors; **private GitHub repository sync with optional automatic write-back** for every StatePort instance (`gh` CLI, SSH, or OS keyring token; never force-pushes or commits secrets); true full-screen **Focus Mode**; and fixes from a multi-agent control audit. It builds on `0.1.0-alpha.37` Layer 8.5 `check-diff` regression comparison (`stateport check-diff {restore-demo,compare,select}`, `GET /v1/layer85/restore-demo`, `POST /v1/layer85/check-diff`, `ProposalReview.tsx` hidden-regression warnings), the standalone Python 3.9+ stdlib `fixtures/layer85-restore/restore_replay.py` example showing why a `4/6 -> 4/6` score hides lost `archive` and `trees` checks (18 rows, 54 outcomes), runtime `claim_verify.py` wiring (`cli_uninstrumented` / `outside_observed_channel` when CLIs emit no structured read spans), complete candidate manifests (`manifestComplete`, `baseManifestDigest`, `candidateManifestDigest`) independent of 256 KiB diff preview truncation, `file_change_writer.py` `StaleBaseError` (`STALE_BASE:`) and `--journal` / `reconcile` recovery states (`completed`, `unchanged`, `partial`, `unresolved`), `kernel_probe.py` `enforcementLayers` (`supported` separated from `requested`/`installed`/`tested`), and `cli_harness_sandbox.py` `ll_status_file` keeping `egress_dir` read-only. See `docs/everyday-work.html#check-diff` for runnable `restore-demo` and `compare` commands and exit codes (`--fail-on-regression` exits `1` on `REGRESSION` and `0` on `CLEAN`, `GAINED`, or `UNKNOWN`). It builds on `0.1.0-alpha.36`'s always-visible Composer model/reasoning/Auto pill (`ModelSwitcherPopover.tsx`), cached (300 s) `GET /v1/provider/models` dropdowns across all 6 coding CLIs, quota-safe `Auto` routing, `agy` read-only chat fix, allowlisted outbound egress, Landlock/seccomp `io_uring` controls, secret masking inside mounted `/work`, `edit`-mode `workspaceDiff` proposals with `risk_tiers` badges, and `#/updater` HTTP `200 OK` (`no_state`). Open limits: `compare --fail-on-regression` exits `0` on `UNKNOWN`, uninstrumented CLIs emit no structured byte-range read spans, `agy` bash hits `EACCES` on `/dev/ptmx` inside `bwrap`, Composer pill briefly shows the prior harness name for ~1s when toggling `Auto`, historical cancelled/error replies can appear out of order, `opencode` dropdown lists 10 curated `free`/`subscription` models, same-UID compromise, kernel patch lag (`CVE-2026-145930` fixed in `7.3.9`/`6.18.68`), per-conversation turn snapshots, held-out A-E benchmark, 5-maintainer Day 14 pilot, physical 16 GB Windows 11 PC testing, cold reboot survival on `0.1.0-alpha.39`, hardware minimums, blind 5-user test, and independent security review.
- **10 included offline starters:** All 10 offline, stdlib-only starters from [StatePort-Catalog (`main` @ `4bd149e`)](https://github.com/lennertvhoy/StatePort-Catalog/tree/main) ship bundled in `0.1.0-alpha.39`: Audience lab (24 invented people), Decision log, Expense ledger, Project handoff, Incident postmortem, Lesson prep, Meeting notes, Reading queue, Recall practice, and Renewal calendar. They need no AI account and work offline after setup. (The earlier [`v1.0.0`](https://github.com/lennertvhoy/StatePort-Catalog/releases/tag/v1.0.0) tag contains only the original 4 standalone ZIP archives.)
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
