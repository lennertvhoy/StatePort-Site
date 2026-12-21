# StatePort Site

## User

Visitors evaluating StatePort on native Linux x86-64 or Windows 11 x64 with WSL2 Ubuntu
24.04 (systemd enabled), or deciding whether to use the standalone
`ProjectState_Template` and `StudyState_Template` repositories directly without WSL.
They should not need to understand internal repository splits, signing pipelines, or
historical preview labels.

## Outcome

A visitor lands on the public StatePort site, immediately understands that StatePort is
one open-source product (published prerelease `0.1.0-alpha.39`, early alpha) with one cockpit
browser interface, finds clear prerequisites, platform install steps, checksum
verification, `check-diff` restore-replay instructions, and plain-file alternatives, and
sees an honest release-status record separating current preparation from immutable
historical archives.

## Scope

- One unified StatePort identity and version (`v0.1.0-alpha.39`, unsigned prerelease on
  GitHub Releases) across homepage, downloads, release status, docs, catalog, README,
  PROJECT, and STATE (launch drafts and papers managed in their own scope).
- Honest status for `v0.1.0-alpha.39`: unsigned prerelease (artifact
  hashes/sizes: `3d4cdc329de2b6fbff9528dd710da0a663cae85b9a52c670ebd500d082cf63f2`, `56298c3f5e267dcebb56a469b4eef345d97f7008855597f0e2d576453965a6f0`, `76770c00aab031f09e8d4511eb94dbe20b71df55edc381918f6bebca3780b13a`, `9,870,493`,
  `9,902,300`, `8,810,006`; source commit `71044eed2933960b5ec9ce51a875d3de0badd3a6`; public snapshot
  `e2bcc785b298acfb6749525fd91015ceffec3258`); SHA-256 verifies integrity only, not publisher signature. Adds
  Layer 8.5 `check-diff` regression comparison (`packages/persistent-app/.../check_diff.py`,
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
  Retains `0.1.0-alpha.36`'s 10 offline starters from `StatePort-Catalog` (`4bd149e`),
  always-visible Composer model/reasoning/Auto pill (`ModelSwitcherPopover.tsx`), cached
  (300 s) `GET /v1/provider/models` dropdowns across all 6 coding CLIs, quota-safe `Auto`
  routing, `agy` read-only chat fix, allowlisted egress, Landlock and seccomp `io_uring`
  controls, secret masking in mounted `/work`, `edit`-mode `workspaceDiff` proposals with
  `risk_tiers` badges, `#/updater` HTTP `200 OK` (`no_state`), and backed-up app removal.
  Open limits: `compare --fail-on-regression` exits `0` on `UNKNOWN` verdicts (missing,
  invalid, timed-out, environment-mismatched, or requirement-changed cases), uninstrumented
  CLIs emit no structured byte-range read spans, `agy` bash hits `EACCES` on `/dev/ptmx`
  inside `bwrap` and falls back to read-only file lookup, brief (~1s) prior harness name
  when toggling `Auto`, historical cancelled/error replies appearing out of order below
  newer replies, `opencode` dropdown showing 10 curated `free`/`subscription` models
  (Custom ID for others), same-UID compromise, kernel patch lag (`CVE-2026-145930` fixed in
  `7.3.9`/`6.18.68`), per-conversation turn snapshots, held-out A-E multi-repository
  benchmark, 5-maintainer Day 14 pilot, physical 16 GB Windows 11 PC untested, cold reboot
  survival unverified on `0.1.0-alpha.39`, hardware minimums unmeasured, blind 5-user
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
