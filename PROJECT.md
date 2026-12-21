# StatePort Site

## User

Visitors evaluating StatePort on native Linux x86-64 or Windows 11 x64 with WSL2 Ubuntu
24.04 (systemd enabled), or deciding whether to use the standalone
`ProjectState_Template` and `StudyState_Template` repositories directly without WSL.
They should not need to understand internal repository splits, signing pipelines, or
historical preview labels.

## Outcome

A visitor lands on the public StatePort site, immediately understands that StatePort is
one open-source product (published prerelease `0.1.0-alpha.40`, early alpha) with one cockpit
browser interface, finds clear prerequisites, platform install steps, checksum
verification, `check-diff` restore-replay instructions, and plain-file alternatives, and
sees an honest release-status record separating current preparation from immutable
historical archives.

## Scope

- One unified StatePort identity and version (`v0.1.0-alpha.40`, unsigned prerelease on
  GitHub Releases) across homepage, downloads, release status, docs, catalog, README,
  PROJECT, and STATE (launch drafts and papers managed in their own scope).
- Honest status for `v0.1.0-alpha.40`: unsigned prerelease (artifact
  hashes/sizes: `284d3d6ede491c8792d26bca0c03a165dd1e97e6d0c76628c8b4af5d4ba0ea8b`, `3957f892343b1fb7a3818b3f130375942f3996c960e8de2e43ddf9fdd31899af`, `261125418d24d93772813a0cb8ce1ed12811f8bd24e24e37521547e2f89115f6`, `9,943,812`,
  `9,975,612`, `8,877,115`; source commit `eb574ab2a590215d35173f658b681e1789c0ce76`; public snapshot
  `9e475b688ae02c6427d9a82a3193f7510b12871d`); SHA-256 verifies integrity only, not publisher signature.
  `0.1.0-alpha.40` completes `assistant.edit` approval/apply with typed
  `stateport.assistant-edit-closure-receipt/v1` closure receipts and clean restart survival,
  switches the Repair agent drawer to safe read-only diagnosis on open while auto-executing
  the chosen safe fix (including `clear_stale_leases`) on button click, adds honest fallback
  provider pills (`Fallback: <provider> · <model>` plus `{N} starts`), finishes the remaining
  UI audit fixes (`Ctrl+Shift+Enter` focus composer, rebindable `conversation.*` shortcuts,
  busy guards, honest `Decided (not projected)` HTTP toggle, model-fetch Retry, budget Reset,
  bounded `[Attached context]` chip prefix), and upgrades `audience-lab` to commit
  `5c1e038473febdb1e274625b8e12f7adcb693f5a` (18 actions, pure Python stdlib + SQLite;
  catalog bundle digest `abde77ffc4cb2d8b40a868ed91c6f6bdaad96aefa00a997b0618f4db7dd24687`).
  Builds on Layer 8.5 `check-diff` regression comparison (`packages/persistent-app/.../check_diff.py`,
  `stateport check-diff {restore-demo,compare,select}`, `GET /v1/layer85/restore-demo`,
  `POST /v1/layer85/check-diff`, `ProposalReview.tsx` hidden-regression warnings), the
  standalone Python 3.9+ stdlib `fixtures/layer85-restore/restore_replay.py` 4/6
  equal-score regression demo (18 rows, 54 outcomes), runtime `claim_verify.py` wiring
  recording `cli_uninstrumented` / `outside_observed_channel` when tools lack structured
  read spans, complete candidate manifests (`manifestComplete`, `baseManifestDigest`,
  `candidateManifestDigest`) independent of 256 KiB diff preview truncation,
  `file_change_writer.py` `StaleBaseError` (`STALE_BASE:`) and `--journal` / `reconcile`
  recovery states (`completed`, `unchanged`, `partial`, `unresolved`), `kernel_probe.py`
  `enforcementLayers` separating `supported` from `requested`/`installed`/`tested`, and
  `cli_harness_sandbox.py` `ll_status_file` mounting only the status parent writable.
  Retains the 10 offline starters from `StatePort-Catalog` (`4bd149e`, with `audience-lab`
  upgraded to `5c1e038473febdb1e274625b8e12f7adcb693f5a`, 18 actions),
  always-visible Composer model/reasoning/Auto pill (`ModelSwitcherPopover.tsx`), cached
  (300 s) `GET /v1/provider/models` dropdowns across all 6 coding CLIs, quota-safe `Auto`
  routing, `agy` read-only chat fix, allowlisted egress, Landlock and seccomp `io_uring`
  controls, secret masking in mounted `/work`, `edit`-mode `workspaceDiff` proposals with
  `risk_tiers` badges, `#/updater` HTTP `200 OK` (`no_state`), and backed-up app removal.
  Open limits: `compare --fail-on-regression` exits `0` on `UNKNOWN` verdicts (missing,
  invalid, timed-out, environment-mismatched, or requirement-changed cases), uninstrumented
  CLIs emit no structured byte-range read spans, HTTP `/v1/approvals` returns pending rows
  only (no decided-history endpoint yet), structured `contextChips` are forwarded as bounded
  text references rather than stored separately, a pre-fix `assistant.edit` run from before
  the closure-receipt fix remains `INTERRUPTED` in historical logs (its applied file stayed
  intact), `agy` bash hits `EACCES` on `/dev/ptmx`
  inside `bwrap` and falls back to read-only file lookup, brief (~1s) prior harness name
  when toggling `Auto`, historical cancelled/error replies appearing out of order below
  newer replies, `opencode` dropdown showing 10 curated `free`/`subscription` models
  (Custom ID for others), same-UID compromise, kernel patch lag (`CVE-2026-145930` fixed in
  `7.3.9`/`6.18.68`), per-conversation turn snapshots, held-out A-E multi-repository
  benchmark, 5-maintainer Day 14 pilot, physical 16 GB Windows 11 PC untested, cold reboot
  survival unverified on `0.1.0-alpha.40`, hardware minimums unmeasured, blind 5-user
  test, and independent security review.
- Clear explanation that Windows 11 uses WSL2 Ubuntu 24.04 because of Linux namespaces
  and POSIX permissions, while plain-file templates work without WSL and a remote Linux
  host browser client is an unbuilt future option.
- Preservation of every immutable historical release tree (`download/0.1.0-alpha.*`,
  including `Alpha.16` and `Alpha.26`, `download/*-manifests/`, `layer9-preview-1`,
  `layer9-preview-1.1`) and archived `StatePort-Source` disclosure (2026-12-13).
- Issue and private security reporting routed to `StatePort-Site`.
- Static, privacy-preserving, JavaScript-optional site delivery.

## Non-goals

- Inventing checksums, archive sizes, signatures, or published tags before release
  artifacts are built and published.
- Framing the cockpit interface (historically prototyped as "Layer 9") as a separate
  product, edition, or parallel release channel.
- Rewriting or deleting immutable historical alpha archives or manifests.
- Claiming physical Windows hardware verification, cold reboot survival, hardware
  minimums, human acceptance, or production readiness without matching evidence.

## Durable constraints

- Published versioned and signed archive bytes are immutable.
- Every public surface must agree on product identity, version, URLs, verification
  status, and open limits.
- The site remains static, accessible without JavaScript, privacy-preserving, locally
  referenced, and free of third-party runtime code.
- Virtual-machine measurements remain clearly distinguished from physical hardware
  verification.
- The maintainer owns acceptance boundaries.
