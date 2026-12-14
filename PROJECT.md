# StatePort Site

## User

The primary user is a student or project owner on a Windows 11 64-bit Intel or AMD (AMD64)
machine using stock Ubuntu 24.04 under WSL2, or a visitor deciding whether to use the
standalone `ProjectState_Template` and `StudyState_Template` repositories directly. They
should not need to understand StatePort's repositories, signing pipeline, container
internals, or historical alpha releases.

## Outcome

The visitor lands on the public StatePort site, immediately understands the difference
between the Stateware pattern, the standalone templates, and the StatePort early-alpha UI,
and if they choose to test StatePort Alpha.26 on Windows 11 with WSL2, finds one accurate
getting-started path, one integrity-checked install command, and honest release status,
troubleshooting, update, backup, and removal guidance.

## Scope

- Clear product identity, getting-started, template, troubleshooting, update, uninstall,
  and release-status documentation for the current Alpha.26 release.
- One anonymous integrity-checked Alpha.26 installer command (`download/install.sh`)
  matching `download/0.1.0-alpha.26/bootstrap.sh` and its signed release index.
- Honest disclosure that `StatePort-Source` was archived read-only at Alpha.26 on
  2026-12-13, with private vulnerability reporting hosted on `StatePort-Site`.
- Preservation of every immutable historical release tree (including Alpha.15, Alpha.16,
  and Alpha.20 through Alpha.26) and its anchored provenance.
- Static, privacy-preserving, JavaScript-optional site delivery with automated validation.

## Non-goals

- Replacing the one-line path with a checkout, Docker Compose, manual package repair, or
  a developer launcher.
- Presenting a frontend build, local file server, or passing site validator as proof that
  bare-metal Windows 11 installation or reboot survival has been verified.
- Rewriting an earlier alpha or hiding its historical status.
- Supporting WSL1, native Linux, macOS, ARM64, Docker Desktop, or other distributions in
  Alpha.26.
- Claiming human acceptance, independent security review, stability, or production
  qualification without the corresponding evidence.

## Durable constraints

- Published versioned and signed bytes are immutable and exact provenance is preserved
  from the signed index to the downloaded artifact.
- The public command, version, URL, source identity, images, target, and support
  statement must tell one consistent truth.
- The product must install and run without reading this repository's coordination files.
- The site remains static, accessible without JavaScript, privacy-preserving, locally
  referenced, and free of third-party runtime code.
- Destructive, privileged, external, and non-idempotent effects fail closed and remain
  attributable.
- Virtual-machine measurements are kept distinct from physical Windows 11 hardware
  verification.
- The maintainer owns this outcome and acceptance boundaries.
