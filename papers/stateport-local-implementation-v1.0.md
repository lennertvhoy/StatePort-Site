---
title: "From Stateware Design to Local Execution"
subtitle: "Did your work survive a restart? Save a record, restart the app and compare the values. This historical guide covers unsigned Alpha.40 and standalone templates."
kicker: "STATEPORT IMPLEMENTATION NOTE"
version: "1.0"
date: "2026-12-20"
updated: "2026-12-21"
author: "Lennert Van Hoyweghen"
status: "Companion practical paper (Version 1.0), published 20 December 2026; updated 21 December 2026 to reflect unified StatePort 0.1.0-alpha.40"
lang: en
---

**Reading guide.** To check what survived a restart, compare the saved values before and after. Section 7 describes tests in a virtual machine. Those results cannot establish automatic recovery on a physical laptop.

**Historical Alpha.40 guide.** This guide includes earlier observations from Alpha.26 and Layer 9 Preview 1/1.1. For installation, use the [current platform guide](https://lennertvhoy.github.io/StatePort-Site/docs/getting-started.html).

Read or download this paper as [HTML](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-local-implementation-v1.0.html), [Markdown](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-local-implementation-v1.0.md), or [PDF](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-local-implementation-v1.0.pdf). For the 90-day scope cuts, Windows/WASI/MCP evaluation, and signing plan, see [StatePort Architecture Direction and 90-Day Roadmap (v1.0)](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-direction-and-roadmap-v1.0.html).

# 1. Purpose and scope

Stateware is an architectural design described in [Version 2.0 of the Stateware paper](https://lennertvhoy.github.io/StatePort-Site/papers/stateware-whitepaper-public-v2.0.html). That paper explains why durable files, explicit checks, and clear authority belong at the boundary of AI-assisted work. A design paper leaves a practical question open for readers who want to try software today. Which parts are available right now, on which operating system, and under what limits?

This short companion paper answers that question plainly. **StatePort is one product** on a single unified prerelease line, **[`v0.1.0-alpha.40`](https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.40)** (unsigned, verify published `SHA256SUMS`; source `eb574ab2a590215d35173f658b681e1789c0ce76`, audited public snapshot `9e475b688ae02c6427d9a82a3193f7510b12871d`), with the cockpit interface (historically tested under the name *Layer 9*) built in as its main interface and **10 offline stdlib-only starters** bundled. Standalone plain-file templates (`ProjectState_Template` and `StudyState_Template`) remain available separately for anyone who wants readable files without installing a StatePort runtime or WSL (Windows Subsystem for Linux).

On Windows 11 (x86-64), WSL2 (Windows Subsystem for Linux 2) with Ubuntu 24.04 and systemd (the Linux service manager) was the Windows setup described for Alpha.40. Native Linux x86-64 is also targeted. A remote Linux host client for Windows is an unbuilt future option.

This paper distinguishes the unified published prerelease, its immutable historical test snapshots (`Alpha.26`, `Layer 9 Preview 1`, and `Layer 9 Preview 1.1`), and the broader design goals. The measurements in Section 7 are **historical observations** from December 2026 virtual-machine and Linux tests of those earlier snapshots.

# 2. One product line and historical snapshots

When Version 1.0 of this paper was first published on 20 December 2026, StatePort briefly shipped three separate paths: standalone plain-file templates, signed Windows `Alpha.26`, and unsigned `Layer 9 Preview 1.1`. That split is now **historical**. StatePort unified onto one product (`v0.1.0-alpha.40` unsigned prerelease) with the cockpit interface built in.

> **Historical diagram note.** Figure 1 below (`assets/stateport-local-impl-01.svg`) preserves the 20 December 2026 snapshot showing the earlier three-track split before unification onto `0.1.0-alpha.40`.

```mermaid
flowchart LR
    accTitle: Historical December 2026 StatePort tracks (prior to unification)
    accDescr: Historical diagram showing plain-file templates without StatePort, immutable signed Alpha.26, and the earlier Layer 9 Preview 1.1 build whose cockpit interface is now built into StatePort 0.1.0-alpha.40.
    subgraph T3["Historical · Layer 9 Preview 1.1"]
        direction LR
        layer9["Layer 9 Preview 1.1"] -->|"Linux zip"| l9Linux["Linux x86-64 native"]
        layer9 -->|"Windows zip"| l9Win["Win 11 WSL2 Ubuntu 24.04 + systemd"]
    end
    subgraph T2["Historical · Alpha.26"]
        direction LR
        alpha26["Alpha.26 (immutable)"] -->|"published installer"| a26Target["Windows 11 WSL2 Ubuntu 24.04"]
    end
    subgraph T1["Plain files (active, no host)"]
        direction LR
        templates["Standalone templates"] -->|"clone directly"| noHost["No host required"]
    end
```

| Line | Platforms | Status and signing | What it provides |
| --- | --- | --- | --- |
| StatePort (`v0.1.0-alpha.40`) | Native Linux x86-64, or Windows 11 x64 via WSL2 with Ubuntu 24.04 and systemd | Unsigned prerelease (verify published `SHA256SUMS`; not signed) | Prebuilt zero-Node browser UI embedded in `stateport-linux.pyz` on loopback ports, **10 bundled offline stdlib-only starters**, always-visible Composer model/reasoning/Auto pill (`ModelSwitcherPopover.tsx`) synced with `OrchestrationBar` and Coding provider settings, cached (300 s) grouped model discovery (`GET /v1/provider/models?providerId=<id>[&refresh=1]`: `opencode` 10 curated `free`/`subscription`, `agy` 23, `pi` 2 local, `claude` 4 aliases, `codex` 1, `gemini` 3), reasoning effort chips (`Auto`, `Low`, `Med`, `High`, `XHigh`, `Max`) wired to CLI flags where supported, quota-safe `Auto` router (`opencode/deepseek-v4.1-flash-free` -> `agy/gemini-helium-low` -> `pi/default`), `agy` read-only chat fix (`_AGY_READ_SETTINGS` plus `provider_permission_denied`, `provider_timed_out`, `provider_upstream_unavailable` classifications), workspace mounting (`none` / `read` default / staged `edit` producing `stateport.file-change-proposal/v1` with `risk_tiers` badges), all 6 coding CLIs under `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus `127.0.0.1:8414` for `pi`), `ll_exec.py` Landlock + seccomp `io_uring` `EPERM` block, `kernel_probe.py` `KERNEL`/`PARITY` Proof Card header, `/dev/null` secret masking, hardlink rejection (`st_nlink > 1`), `lstat` diff checks, orphan staging sweep, `backup_crypt` + `keyring_store` status wiring, `cli-paths.json` permission checks, `mcp_server.py` `stateport_host_capabilities` + `layer85.*` `_meta` validation, `#/updater` HTTP `200 OK` (`no_state`), backed-up app removal, versioned goals, receipt search, review and recheck, recovery, state-only transfer, and the Layer 8.5 `check-diff` toolkit: pure-stdlib `check_diff.py` (`GET /v1/layer85/restore-demo`, `POST /v1/layer85/check-diff`, `stateport check-diff {restore-demo,compare,select}`), `fixtures/layer85-restore/restore_replay.py`, runtime `claim_verify.py` wiring (`outside_observed_channel` when uninstrumented), complete base/candidate manifests independent of the 256 KiB diff-preview cap, `StaleBaseError` + optional `--journal` + read-only `file_change_writer.py reconcile`, `enforcementLayers` host-probe separation + optional `ll_exec.py` status receipt mount, and `ProposalReview.tsx` review cards (explicit calls only; no automatic execution, recovery, or production safety claimed) |
| Standalone templates | Any system with Git and a text editor (no WSL needed) | Active independent Git repositories, no host installer | Plain-file workflows (`ProjectState_Template` and `StudyState_Template`) with no StatePort runtime required |
| Historical snapshots (`Alpha.26`, `Layer 9 Preview 1/1.1`) | Windows 11 WSL2 (and Linux x86-64 for Preview 1/1.1) | Immutable historical releases (October–December 2026) | Reference baselines for the recorded VM observations preserved in Section 7; do not mix folders across installers |

The earlier `Alpha.26`, `Layer 9 Preview 1`, and `Layer 9 Preview 1.1` snapshots remain immutable history rather than competing active editions.

# 3. How the cockpit runtime runs on your machine

StatePort's built-in cockpit runtime (historically tested in `Layer 9 Preview 1.1`) is designed for local browser use on a single machine. Loopback means the local network address `127.0.0.1`, which only your own computer can reach by default. No cloud account is required to explore the built-in starters.

```mermaid
flowchart TB
    accTitle: Loopback runtime layout for StatePort 0.1.0-alpha.40
    accDescr: Your browser opens the prebuilt interface at 127.0.0.1 on port 21780 with an always-visible Composer model, reasoning effort, and quota-safe Auto pill synced with the orchestration bar. Two additional loopback service ports 21790 and 21791 support local operation. Work uses ten bundled offline stdlib-only starters plus a study sample, mounted workspace tool modes (none, read-only default, or staged edit with complete file manifests, file-change proposals, and risk-tier badges), cached model discovery across six coding CLIs running inside unshare-net or network-none sandboxes with allowlisted multi-relay egress, masked secrets, Landlock plus seccomp io_uring blocking, explicit enforcement-layer status, and Layer 8.5 check-diff API and CLI review cards.
    browser["Prebuilt UI on 127.0.0.1:21780<br/>(model / effort / Auto pill)"]
    browser -->|"loopback"| svc["Loopback service ports<br/>21790 and 21791"]
    svc --> workspaces["10 offline starters<br/>+ study sample"]
    svc --> jobs["Model picker + Auto + 6 CLIs<br/>+ check-diff API/CLI"]
    jobs -->|"unshare-net + relay +<br/>Landlock/seccomp"| results["Check-diff cards,<br/>full manifests, journal,<br/>and receipts"]
    workspaces --> results
```

- **Interface address.** Open `http://127.0.0.1:21780` in your browser.
- **Supporting loopback ports.** Two additional loopback service ports (`21790` and `21791`) support local operation behind the interface.
- **Linux target.** Native Linux x86-64.
- **Windows target.** Windows 11 x64 running WSL2 with Ubuntu 24.04 and systemd enabled.
- **Optional job execution.** Jobs can run either on the host or inside rootless Podman (a container tool that runs without administrator privileges). Worker jobs request only the resources configured for them, and worker containers exit when the job ends instead of remaining idle in the background.
- **Hardware expectations.** No minimum CPU, memory, or disk floor has been formally measured. Test on a laptop or virtual machine using non-critical data and your own backups. On Windows WSL2, keep folders inside the Linux filesystem (not `/mnt/c/` DrvFs) and cap WSL memory in `%UserProfile%\.wslconfig` if needed on a 16 GB PC.

# 4. The local workflow

In the Stateware model, durable state lives in files you can inspect, while checks and approvals guard every change. StatePort's built-in cockpit interface turns that pattern into a concrete local workflow built around **10 bundled offline stdlib-only starters** (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) plus a study sample.

```mermaid
flowchart TB
    accTitle: Local work cycle inside Layer 9 Preview 1.1
    accDescr: A starter workspace supports read checks and reviewed writes. Changes pass through exact work review and recheck, leaving searchable receipts. Recovery and state-only transfer move saved state to an independently approved fresh matching starter.
    starter["Local starter workspace"]
    starter --> check["Read check"]
    starter --> write["Reviewed write"]
    write --> review["Exact work review and recheck"]
    review --> receipt[("Searchable receipt record")]
    check --> receipt
    receipt --> recover["Recovery path"]
    recover --> transfer["State-only transfer to approved fresh matching starter"]
```

Each part of the loop serves a specific job.

- **10 bundled offline stdlib-only starters.** Start working immediately without creating an external account or adding API keys (`StatePort-Catalog` `main` @ `4bd149e`).
- **Workspace mounting and tool modes.** Choose `none`, `read` (the default, using kernel `--ro-bind` or `:ro`), or `edit` (an isolated staging copy producing `workspaceDiff` converted to `stateport.file-change-proposal/v1` with `risk_tiers` badges, guarded by hardlink rejection `st_nlink > 1`, `lstat` diff checks, and startup orphan staging sweeps). In `v0.1.0-alpha.40`, `_build_file_manifest()` and `_manifest_digest()` compute complete `baseManifest` and `candidateManifest` entries and digests across all added, modified, and deleted paths independently of the 256 KiB diff-preview cap (`previewTruncated` vs `manifestComplete`). `file_change_writer.py` rejects stale pre-images with `StaleBaseError` (`STALE_BASE:`), accepts an optional `--journal PATH` (`stateport.file-change-recovery-journal/v1`) before Pass 2 writes, and provides read-only `reconcile --root PATH --journal PATH` (`completed`, `unchanged`, `partial`, or `unresolved`) that inspects destination files without modifying them or overwriting unrelated edits (no automatic rollback or conflict resolution).
- **Layer 8.5 `check-diff` engine and clean-room restore replay (`v0.1.0-alpha.40`).** Pure Python stdlib module `check_diff.py` compares old and new checker outcomes case by case (`retained`, `losses`, `gains`, `blind`, `invalid`, `missing`, `retired`, `inapplicable`, `timedOut`, `requirementChanged`, `environmentMismatch`) without shrinking the denominator when cases disappear. Whenever `newScore.caught >= oldScore.caught` yet `losses` is non-empty, it flags `hiddenRegression = true` so an equal summary score cannot hide lost checks. `canonical_tree_mapping_equal()` ignores dict/JSON key ordering while catching swapped `project_id -> tree_digest` assignments; `select_examples()` preserves protected checks, broadens on `observation_gap=True`, ranks optional examples by distinct newly covered requirements per second, rotates unrelated cases, and records skip reasons; `evaluate_benchmark_arms()` keeps wrong acceptances, wrong refusals, escalations, unresolved cases, and timeouts separate; and `format_check_diff_card()` renders compact review cards without truncating warnings or lost checks. Access it via explicit HTTP API calls (`GET /v1/layer85/restore-demo`, `POST /v1/layer85/check-diff`), CLI (`stateport check-diff {restore-demo,compare,select}`), or `ProposalReview.tsx` cards. Standalone script `fixtures/layer85-restore/restore_replay.py` (Python 3.9+ stdlib only, no network, account, private data, or StatePort install needed; supports `--json` and `--materialize`) reproduces the synthetic two-generation restore matrix (18 rows, 54 outcomes; `installation=6`, `audit=8`, `reference=2` out of 12 fault rows) and the `4/6 -> 4/6` equal-score trap (`install+tree` vs `audit_only`: retained `choice`, `role`; lost `archive`, `trees`; gained `notes`, `shown`). It is a synthetic teaching/regression fixture, not a live certification, and these tools do not run automatically over arbitrary external test suites.
- **Composer model/reasoning/Auto pill and live discovery.** Added in `v0.1.0-alpha.36` and retained in `v0.1.0-alpha.40`: an always-visible Composer pill (`ModelSwitcherPopover.tsx`) synced live with `OrchestrationBar` and Coding provider settings, backed by cached (300 s) `GET /v1/provider/models?providerId=<id>[&refresh=1]` (`opencode`: 10 curated `free`/`subscription`, `agy`: 23, `pi`: 2 local, `claude`: 4 aliases, `codex`: 1, `gemini`: 3), Refresh and Custom ID toggle, reasoning effort chips (`Auto`, `Low`, `Med`, `High`, `XHigh`, `Max`) wired to CLI flags where supported (`agy --effort`, `claude --effort`, `pi --thinking`), and a quota-safe `Auto` router (`opencode/deepseek-v4.1-flash-free` -> `agy/gemini-helium-low` -> `pi/default`; never silently selects paid Codex or Claude accounts).
- **Network-isolated 6-CLI sandboxing.** Switch between `opencode`, `codex`, `claude`, `agy`, `pi`, and `gemini`, along with isolation (`auto`, `bwrap`, `container`, or `host`), tool mode, and turn budgets. All 6 coding CLIs run inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus an explicit `127.0.0.1:8414` loopback relay for `pi`), `ll_exec.py` (Python `ctypes` Landlock clamped to the probed ABI plus seccomp `io_uring` `EPERM` block), and `/dev/null` secret masking (`--dev-bind /dev/null` in bwrap / `:ro` `/dev/null` in Podman). `agy` read-only chat uses `_AGY_READ_SETTINGS` allow-rules for `read(*)` and read-only commands, plus `provider_permission_denied`, `provider_timed_out`, and `provider_upstream_unavailable` classifications. In `v0.1.0-alpha.40`, `cli_harness_sandbox.wrap_cli_command()` accepts optional `ll_status_file`, keeping `egress_dir` read-only while binding only the status file's parent directory writable at `/run/stateport-ll-status`.
- **Live kernel proof checks and claim evidence.** `kernel_probe.py` emits a live 2-line `KERNEL`/`PARITY` Proof Card header in `OrchestrationBar` and `/v1/sandbox/selftest` (checking `bwrap >= 0.12.0` for `CVE-2026-87766`/`CVE-2026-41163`, `CVE-2026-145930` "Dirty Wrap" kernel floors `7.3.9`/`6.18.68` plus `tls` module load state, WSL2 kernel `6.18.64.2` tracked in `microsoft/WSL#42554`, and WSL interop). In `v0.1.0-alpha.40`, `probe_host()` also emits `enforcementLayers`, separating `supported` host capabilities from `requested` (`unknown`), `installed` (`unknown`), and `tested` (`not_verified`) so kernel version alone never implies runtime enforcement. `claim_verify.py` (`extract_tool_claim_spans()`, `assess_run_claims()`) is wired into `assistant_runtime._invoke()`, attaching bounded `claimSummary` and compact `proofCard` under `durable_result["runtime"]`. It reads `normalized_events` (fallback `events`), never fabricates `OPEN_READ` spans from prose or silence, and marks uninstrumented CLI runs `channel="cli_uninstrumented"` with `observationGaps=["outside_observed_channel"]` (shown in `ProposalReview.tsx`). Byte-range `OPEN_READ` spans still require instrumented tool/MCP wrappers because Landlock logs denials rather than full-file reads. `cli-paths.json` checks owner and permissions, `backup_crypt` and `keyring_store` status are wired, `mcp_server.py` validates `stateport_host_capabilities` and `layer85.*` `_meta`, and `#/updater` returns HTTP `200 OK` (`no_state`).
- **Backed-up app removal.** Removing or archiving an instance (`DELETE /v1/instances/<id>?mode=archive|remove`) writes `metadata.json` and `snapshot.tar.gz` first.
- **Study sample.** Explore a concrete learning example before building or importing your own workspace.
- **Read checks.** Inspect workspace state without modifying files.
- **Reviewed writes.** Inspect proposed edits before they change the workspace.
- **Versioned goals.** Track what the work is aimed at across revisions instead of overwriting earlier intent silently.
- **Exact work review and recheck.** Review a concrete piece of work and run a fresh check against it.
- **Receipt search.** Search the loaded records to see what ran and what changed. Load older receipts in groups of up to 50. The same search applies to each new group.
- **Recovery.** Restore usable workspace state after an interruption or mistake.
- **State-only transfer.** Move saved state from one instance into an independently approved fresh matching starter without silently copying unapproved definitions or host permissions.

# 5. Mapping Stateware v2.0 design to historical and unified StatePort

The table below separates long-term design concepts from what runs in `v0.1.0-alpha.40` and what was historically exercised in `Alpha.26` and `Layer 9 Preview 1.1`. Keep in mind that design claims in [Stateware Version 2.0](https://lennertvhoy.github.io/StatePort-Site/papers/stateware-whitepaper-public-v2.0.html) describe target architecture rather than current guarantees.

**Trace one claim.** Find “Recovery and portability” in the table. Which cell describes a feature and which records a test? In Section 7, Preview 1 reopened saved work after someone ran Start-StatePort.cmd in a virtual machine. What would you have to observe on a physical laptop to claim it reopens automatically?

| Stateware v2.0 concept | Unified prerelease (`0.1.0-alpha.40`) | Historical Alpha.26 snapshot (immutable) | Beyond Alpha.40 or unmeasured |
| --- | --- | --- | --- |
| Durable instance state | 10 bundled offline stdlib-only starters, study sample, backed-up removal (`metadata.json` + `snapshot.tar.gz`), `backup_crypt` + `keyring_store` status wiring, and versioned goals | Bundled study sample and imported Git template copies | Cross-machine automatic sync, multi-writer conflict merging, and per-conversation turn snapshots |
| Deterministic checks and reviewed writes | Read checks, reviewed writes, workspace mounting (`none` / `read` default / staged `edit` producing `stateport.file-change-proposal/v1` with `risk_tiers` badges, complete manifests independent of the 256 KiB preview cap), `StaleBaseError` + optional `--journal` + read-only `file_change_writer.py reconcile`, Layer 8.5 `check-diff` API/CLI and `ProposalReview.tsx` cards, hardlink rejection (`st_nlink > 1`), `lstat` diff checks, orphan staging sweep, and exact work review and recheck | Template check actions and diff-based approvals | Automatic gating over external test suites, automatic conflict resolution, and byte-range `OPEN_READ` span verification via instrumented tool/MCP wrappers (Landlock logs denials only) |
| Receipts and inspection | Searchable receipt records, `claim_verify.py` runtime wiring (`outside_observed_channel` when uninstrumented), synthetic `restore_replay.py` example, and `kernel_probe.py` 2-line `KERNEL`/`PARITY` Proof Card header + `enforcementLayers` + `/v1/sandbox/selftest` | Operation receipts inside the early-alpha interface | Independent third-party audit of recorder guarantees and held-out multi-repository benchmark (arms A to E) |
| Recovery and portability | Recovery path, read-only `reconcile` inspection for apply recovery journals, and state-only transfer to an independently approved fresh matching starter; `#/updater` HTTP `200 OK` (`no_state`) | Backup and restore as a new application in the virtual machine test | Universal execution portability across arbitrary hosts and automatic crash recovery |
| Optional execution boundary | All 6 coding CLIs inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus `127.0.0.1:8414` for `pi`), `ll_exec.py` (Landlock clamped to probed ABI + seccomp `io_uring` `EPERM` + optional `/run/stateport-ll-status` status receipt mount), `/dev/null` secret masking, `cli-paths.json` owner/permission checks, and `mcp_server.py` `stateport_host_capabilities` + `layer85.*` `_meta` validation | Containerized early-alpha runtime on WSL2 Ubuntu 24.04 | Repo-local CLI config isolation and tool/MCP wrappers for byte-range `OPEN_READ` spans |
| Long-running agent work and resource leases | Outside the account-free core loop | Not measured on Alpha.26 | Unattended switching across models under enforced leases |
| Hardware and qualification | Unsigned prerelease (not signed; no measured hardware minimum or production safety claim); `kernel_probe.py` checks `bwrap >= 0.12.0` (`CVE-2026-87766`/`CVE-2026-41163`), `CVE-2026-145930` ("Dirty Wrap") floors `7.3.9`/`6.18.68` + `tls` (WSL2 `6.18.64.2`, `microsoft/WSL#42554`), and WSL interop; `0.1.0-alpha.40` verified with 140 pytest passes, catalog 10/10 (`audience-lab` 16/16), frontend 147/147 Vitest files / 2,017 tests (`npm run check:frontend` exit 0, bundle `2,797,301` bytes, 0 violations), and live multi-turn `Audience lab` check | Virtual machine test recorded, physical Windows and cold reboot not yet measured | physical 16 GB Windows 11 test, cold reboot survival on `0.1.0-alpha.40`, blind 5-user usability test / Day 14 pilot, independent security review, and signing/attestation |

# 6. Artifacts, catalog, source history, and reporting

On 21 December 2026, `0.1.0-alpha.40` completed `assistant.edit` approval and apply with typed `stateport.assistant-edit-closure-receipt/v1` closure receipts and clean restart survival (preserving older pre-fix runs intact), made the Repair agent drawer safe read-only on open while auto-executing the chosen safe fix (including `clear_stale_leases`) on click, added compact fallback provider pills (`Fallback: <provider> · <model>` plus `{N} starts`), finished the remaining UI audit fixes, and upgraded the bundled `audience-lab` starter to commit `5c1e038473febdb1e274625b8e12f7adcb693f5a` (18 actions, pure Python stdlib + SQLite, synthetic Belgian SME B2B data). Verification: backend `ruff check` clean, pytest **140 passed** (`test_assistant_edit_apply.py` + 4 regression suites), `verify_starter_catalog.py` **10/10 verified** (`test_verify_starter_catalog` 11/11, `test_catalog_seed` 14/14, `test_web_control` 23/23, seeded `audience-lab` 16/16), frontend `npm run check:frontend` exit 0 (**147/147 Vitest files / 2,017/2,017 tests**, `tsc -b --noEmit`, `eslint .`, `vite build`, bundle `2,797,301` bytes, 0 violations), and live multi-turn test on a fresh `Audience lab` install.

Open **Work review** and choose **Compare checks**. Use **Run comparison** to compare pasted JSON outcomes. The example uses invented records. The tool does not run external tests.

- `StatePort-0.1.0-alpha.40-Linux.zip` (9,943,812 bytes)
  SHA-256 `284d3d6ede491c8792d26bca0c03a165dd1e97e6d0c76628c8b4af5d4ba0ea8b`
- `StatePort-0.1.0-alpha.40-Windows.zip` (9,975,612 bytes)
  SHA-256 `3957f892343b1fb7a3818b3f130375942f3996c960e8de2e43ddf9fdd31899af`
- `StatePort-0.1.0-alpha.40-Source.bundle` (8,877,115 bytes)
  SHA-256 `261125418d24d93772813a0cb8ce1ed12811f8bd24e24e37521547e2f89115f6`

Published release files and source snapshots follow clear repository boundaries.

- **Historical unsigned prerelease (`v0.1.0-alpha.40`).** Source `eb574ab2a590215d35173f658b681e1789c0ce76`, audited public snapshot `9e475b688ae02c6427d9a82a3193f7510b12871d`. Release tag: [GitHub Releases](https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.40) (unsigned; verify published `SHA256SUMS` for file integrity). Archive filenames follow the release layout (`StatePort-0.1.0-alpha.40-Linux.zip`, `StatePort-0.1.0-alpha.40-Windows.zip`, `StatePort-0.1.0-alpha.40-Source.bundle`, `SHA256SUMS`); exact byte sizes and SHA-256 digests are listed on GitHub Releases, the [StatePort download page](https://lennertvhoy.github.io/StatePort-Site/download/), and the [release status page](https://lennertvhoy.github.io/StatePort-Site/releases/).
- **Historical Alpha.26 snapshot.** Preserved immutably; the [StatePort-Source](https://github.com/lennertvhoy/StatePort-Source) repository was archived read-only at Alpha.26 on 13 December 2026.
- **Historical Layer 9 Preview 1.1 release bundle.** Preserved release assets under tag `layer9-preview-1.1` on `StatePort-Site` are [StatePort-Layer9-Linux.zip](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Linux.zip), [StatePort-Layer9-Windows.zip](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Windows.zip), [SHA256SUMS](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/SHA256SUMS), and [StatePort-Layer9-Source.bundle](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Source.bundle). Because that historical snapshot is unsigned, verify `SHA256SUMS` before unpacking either zip archive.
- **Open starter catalog (`StatePort-Catalog` `main` @ `4bd149e`).** All **10 offline, stdlib-only starters** (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) are bundled inside `0.1.0-alpha.40` and maintained in the public [StatePort-Catalog](https://github.com/lennertvhoy/StatePort-Catalog) repository (historical release [v1.0.0](https://github.com/lennertvhoy/StatePort-Catalog/releases/tag/v1.0.0) stays available for the original four starters).
- **Standalone templates.** Clone [ProjectState_Template](https://github.com/lennertvhoy/ProjectState_Template) or [StudyState_Template](https://github.com/lennertvhoy/StudyState_Template) directly from GitHub when you want plain files without installing any host runtime.
- **Issues and security reports.** File bug reports on [StatePort-Site Issues](https://github.com/lennertvhoy/StatePort-Site/issues) and private vulnerability reports on [GitHub Security Advisories](https://github.com/lennertvhoy/StatePort-Site/security/advisories/new) rather than on the archived `StatePort-Source` repository.

# 7. Historical observations from December 2026 tests

The observations below record **historical tests** run against the earlier `Layer 9 Preview 1` and `Preview 1.1` snapshots (when four starters were bundled) before unification into `0.1.0-alpha.40`. They do not substitute for verifying `v0.1.0-alpha.40` on physical hardware.

A Windows 11 Pro 25H2 virtual machine ran the four starters in Microsoft Edge. It had four virtual processors and 6 GiB of memory. Ubuntu 24.04 under WSL2 reported 2.8 GiB. During the original Preview 1 test, all four saved changes survived a WSL shutdown. After a Windows restart, launching Start-StatePort.cmd reopened the saved work.

A separate clean installation of Preview 1 created a second copy of each starter without changing the original files. All four saved records moved from Windows to Linux and matched after restarting both applications. The checks compared the data values, allowing for differences in JSON formatting.

Preview 1.1 adds access to older receipts. In a separate Linux test, an application accumulated 106 receipts. A search for the first installation record found it after two requests for older records. The test passed in a desktop browser and at widths of 320 and 390 pixels.

Preview 1.1 also read a saved custom port during an upgrade in Windows. Both the installed service and the Windows health check used port 22660.

In 75 samples taken while installing and using starters in Preview 1, median memory use for the whole Windows virtual machine was 4.86 GiB. The highest sample was 5.68 GiB. With eight applications listed, the browser made three background requests in 49 seconds. The memory figures include Windows, Edge, Ubuntu and other processes. They cannot establish a minimum for StatePort.

With eight apps listed in Edge, the four Preview 1.1 service processes in Ubuntu used 0.44 seconds of processor time over 45 seconds, about 1% of one core. At the end of that sample they used 148 MiB of proportional memory, which counts shared memory in proportion to each process’s share. This excludes the browser, the operating systems and optional jobs. Two browser observations recorded three requests in 52 seconds and 14 in 48 seconds. Windows and Ubuntu updates were running during testing.

- Both historical snapshots were previews. Keep a backup and test recovery before relying on any alpha release.
- No hardware minimum has been measured.
- Open checks include physical 16 GB Windows 11 PC testing, cold reboot survival on `0.1.0-alpha.40`, held-out multi-repository benchmark (arms A to E), blind 5-user usability testing / 5-maintainer Day 14 pilot, independent security review, signing/attestation, `agy` `/dev/ptmx` `EACCES` fallback to read-only file lookup, brief ~1 s Composer pill lag on `Auto` toggle, transcript ordering quirk for historical cancelled/error replies, `opencode` 10 curated models, repo-local CLI config isolation, per-conversation turn snapshots, and instrumented tool/MCP wrappers for byte-range `OPEN_READ` spans in `claim_verify.py` (Landlock logs denials rather than full-file reads) remain open for `v0.1.0-alpha.40`.
- A receipt records what the host saw. It does not prove an answer is factually right or that a person approved the outcome.
- For the four bundled starters, a transfer moves up to 1 MiB (1,048,576 bytes) of saved data to a fresh copy at the same revision. The receiving installation keeps its own permissions. The transfer excludes credentials and code.
- Local loopback storage does not stop an external AI provider from receiving data if you deliberately connect one and send context to it.

# 8. Sources and limits

The release status page records the tested setup. The source bundle and pinned catalog let readers inspect the implementation and reproduce a starter workflow.

| Claim type | Examples in this paper | Basis and status |
| --- | --- | --- |
| Conceptual architecture | Durable state as the application boundary, evaluators, leases, and improvement loops | Design arguments in the preserved [Stateware Version 2.0](https://lennertvhoy.github.io/StatePort-Site/papers/stateware-whitepaper-public-v2.0.html) paper (22 October 2026). Conceptual only |
| Release and repository specification | Unified `0.1.0-alpha.40` prerelease (source `eb574ab2a590215d35173f658b681e1789c0ce76`, audited public snapshot `9e475b688ae02c6427d9a82a3193f7510b12871d`), loopback ports `21780`, `21790`, and `21791`, **10 offline stdlib-only starters** (`StatePort-Catalog` `main` @ `4bd149e`), Composer model/reasoning/Auto pill (`ModelSwitcherPopover.tsx`), cached `GET /v1/provider/models` across 6 CLIs, quota-safe `Auto` router, `agy` read-only chat fix, network-isolated 6-CLI sandboxing (`--unshare-net` / `--network none` + `sandbox_forwarder.py` + `ll_exec.py` + optional status receipt mount), `kernel_probe.py` proof checks and `enforcementLayers`, `/dev/null` secret masking, staged `stateport.file-change-proposal/v1` + `risk_tiers` badges, complete manifests independent of the 256 KiB preview cap, `StaleBaseError` + optional `--journal` + read-only `file_change_writer.py reconcile`, Layer 8.5 `check-diff` engine/API/CLI/`ProposalReview.tsx` cards, `fixtures/layer85-restore/restore_replay.py`, runtime `claim_verify.py` wiring (`outside_observed_channel` when uninstrumented), `#/updater` HTTP `200 OK` (`no_state`), and backed-up removal | Documented product scope in `StatePort-Site`, the historical `layer9-preview-1.1` release bundle, and `StatePort-Catalog` `main` @ `4bd149e` |
| Observed `0.1.0-alpha.40`, prior `alpha.36`, and historical VM evidence | `0.1.0-alpha.40` backend `ruff check` clean, pytest **140 passed** (`test_assistant_edit_apply.py` + 4 regression suites), `verify_starter_catalog.py` **10/10 verified** (`test_verify_starter_catalog` 11/11, `test_catalog_seed` 14/14, `test_web_control` 23/23, seeded `audience-lab` 16/16); frontend `npm run check:frontend` exit 0 (**147/147 Vitest files / 2,017/2,017 tests**, `tsc -b --noEmit`, `eslint .`, `vite build`, bundle `2,797,301` bytes, 0 violations); live multi-turn test on a fresh `Audience lab` install (read, auto fallback, staged edit approved and applied to disk, live Repair agent fixed budget and issued receipt). Prior `alpha.36`–`alpha.39` baselines verified `check-diff`, `restore_replay.py --materialize`, `ll_exec.py --status-file`, `reconcile`, Focus Mode, GitHub sync, and live execution trace strip. Plus historical Preview 1 starter persistence, Preview 1.1 custom port check, and Alpha.26 backup and restore rehearsal | Recorded on the [release status page](https://lennertvhoy.github.io/StatePort-Site/releases/) for each tested snapshot. These Linux and virtual machine results do not establish physical Windows hardware compatibility |
| Unmeasured or not claimed | Signed builds, automatic execution over arbitrary external test suites, automatic crash recovery/conflict resolution, hardware minimums, physical 16 GB Windows 11 PC tests, unattended cold reboot recovery, held-out multi-repo benchmark (arms A to E), hands-on user review, independent security audits, and production safety/readiness | Not measured and not claimed |

# 9. Provenance and citation

This practical paper was written on 20 December 2026 as Version 1.0 and updated on 21 December 2026 to bridge the historical architectural edition of [Stateware Version 2.0](https://lennertvhoy.github.io/StatePort-Site/papers/stateware-whitepaper-public-v2.0.html) (22 October 2026) and unified StatePort (`0.1.0-alpha.40` unsigned prerelease with 10 bundled offline starters, live Composer model/reasoning/Auto switching, network-isolated 6-CLI sandboxing, explicit Layer 8.5 `check-diff` API/CLI and review cards, complete file manifests independent of preview truncation, claim-evidence reporting, read-only recovery-journal reconciliation, and explicit `enforcementLayers` host-probe status), while preserving historical observations from `Alpha.26` and `Layer 9 Preview 1/1.1`. Lennert Van Hoyweghen owns the product direction, scope, and acceptance boundaries.

Suggested plain-text citation.

> Van Hoyweghen, Lennert (2026). *From Stateware Design to Local Execution* (Version 1.0, 20 December 2026). StatePort Papers. https://lennertvhoy.github.io/StatePort-Site/papers/stateport-local-implementation-v1.0.html
