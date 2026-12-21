# StatePort Site

## User

Visitors evaluating StatePort on native Linux x86-64 or Windows 11 x64 with WSL2 Ubuntu
24.04 (systemd enabled), or deciding whether to use the standalone
`ProjectState_Template` and `StudyState_Template` repositories directly without WSL.
They should not need to understand internal repository splits, signing pipelines, or
historical preview labels.

## Outcome

A visitor lands on the public StatePort site, immediately understands that StatePort is
one open-source product (published prerelease `0.1.0-alpha.35`, early alpha) with one cockpit
browser interface, finds clear prerequisites, platform install steps, checksum
verification, and plain-file alternatives, and sees an honest release-status record
separating current preparation from immutable historical archives.

## Scope

- One unified StatePort identity and version (`v0.1.0-alpha.35`, published unsigned
  prerelease on GitHub Releases) across homepage, downloads, release status, metadata,
  sitemap, and launch drafts.
- Honest status for `v0.1.0-alpha.35`: unsigned prerelease with verified SHA-256
  checksums (integrity only, not publisher signature); bundles 10 offline, stdlib-only
  starters from `StatePort-Catalog` (`4bd149e`), allowlisted egress across all 6 coding
  CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`), `ll_exec.py` Landlock
  (clamped to probed ABI; ABI 11 adds `LANDLOCK_RESTRICT_SELF_NO_NEW_PRIVS`) and seccomp
  `io_uring` `EPERM` block, `kernel_probe.py` `KERNEL`/`PARITY` Proof Card header,
  secret masking inside mounted `/work` (hardlink rejection, `lstat` diff safety,
  orphan staging sweep), `edit`-mode `workspaceDiff` bridged to
  `stateport.file-change-proposal/v1` with `risk_tiers` badges, `backup_crypt` and
  `keyring_store` surfaced in status, hardened `cli-paths.json` permissions,
  `mcp_server.py` `stateport_host_capabilities` and `layer85.*` `_meta` validation,
  `#/updater` HTTP `200 OK` (`no_state`), and backed-up app removal. Open limits:
  same-UID compromise, kernel patch lag (`CVE-2026-145930` fixed in `7.3.9`/`6.18.68`),
  `claim_verify.py` byte-range spans requiring tool/MCP wrappers (not Landlock alone),
  per-conversation turn snapshots, physical 16 GB Windows 11 PC untested, cold reboot
  survival unverified on `0.1.0-alpha.35`, hardware minimums unmeasured, blind 5-user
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
