# StatePort Site

## User

Visitors evaluating StatePort on native Linux x86-64 or Windows 11 x64 with WSL2 Ubuntu
24.04 (systemd enabled), or deciding whether to use the standalone
`ProjectState_Template` and `StudyState_Template` repositories directly without WSL.
They should not need to understand internal repository splits, signing pipelines, or
historical preview labels.

## Outcome

A visitor lands on the public StatePort site, immediately understands that StatePort is
one open-source product (published prerelease `0.1.0-alpha.34`, early alpha) with one cockpit
browser interface, finds clear prerequisites, platform install steps, checksum
verification, and plain-file alternatives, and sees an honest release-status record
separating current preparation from immutable historical archives.

## Scope

- One unified StatePort identity and version (`v0.1.0-alpha.34`, published unsigned
  prerelease on GitHub Releases) across homepage, downloads, release status, metadata,
  sitemap, and launch drafts.
- Honest status for `v0.1.0-alpha.34`: unsigned prerelease with verified SHA-256
  checksums (integrity only, not publisher signature); bundles 10 offline, stdlib-only
  starters from `StatePort-Catalog` (`4bd149e`), real workspace mounting in chat
  (`none`/`read`/`edit`), inline harness and model switching across 6 coding CLIs, and
  backed-up app removal; physical 16 GB Windows 11 PC untested; cold reboot unverified;
  network/secret hardening for `read`/`edit`, per-conversation turn snapshots,
  `workspaceDiff` apply flow, `#/updater` 409, hands-on user, screen-reader, and touch
  testing, and independent security review remain open.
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
