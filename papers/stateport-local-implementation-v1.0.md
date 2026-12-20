---
title: "From Stateware Design to Local Execution"
subtitle: "How StatePort splits standalone templates, signed Alpha.26, and the separate unsigned Layer 9 Preview 1.1 on Linux and Windows."
kicker: "STATEPORT IMPLEMENTATION NOTE"
version: "1.0"
date: "2026-12-20"
author: "Lennert Van Hoyweghen"
status: "Companion practical paper (Version 1.0), published 20 December 2026"
lang: en
---

Read or download this paper as [HTML](stateport-local-implementation-v1.0.html), [Markdown](stateport-local-implementation-v1.0.md), or [PDF](stateport-local-implementation-v1.0.pdf).

# 1. Purpose and scope

Stateware is an architectural design described in [Version 2.0 of the Stateware paper](stateware-whitepaper-public-v2.0.html). That paper explains why durable files, explicit checks, and clear authority belong at the boundary of AI-assisted work. A design paper leaves a practical question open for readers who want to try software today. Which parts are available right now, on which operating system, and under what limits?

This short companion paper answers that question plainly. It compares three separate public tracks. The first track consists of standalone plain-file templates that require no StatePort host. The second track is the existing signed Windows Alpha.26 release with its published installer. The third track is StatePort Layer 9 Preview 1.1, a separate unsigned preview for Linux x86-64 native and Windows 11 x64 through Windows Subsystem for Linux 2 (WSL2) with Ubuntu 24.04 and systemd (the Linux service manager).

This paper distinguishes the released software from its design goals. The tests below cover a Linux installation and a Windows virtual machine.

# 2. Three separate public tracks

Readers frequently ask whether one installer gives them everything described in the Stateware paper. It does not. Each public track carries its own target platform, signing state, and feature boundary.

```mermaid
flowchart LR
    accTitle: Three separate public StatePort tracks
    accDescr: Plain-file templates work without StatePort. Signed Alpha.26 is the immutable Windows 11 WSL2 release. Unsigned Layer 9 Preview 1.1 is a separate release for native Linux x86-64 and Windows 11 x64 via WSL2 with Ubuntu 24.04 and systemd.
    subgraph T3["Track 3 · Unsigned preview"]
        direction LR
        layer9["Layer 9 Preview 1.1"] -->|"Linux zip"| l9Linux["Linux x86-64 native"]
        layer9 -->|"Windows zip"| l9Win["Win 11 WSL2 Ubuntu 24.04 + systemd"]
    end
    subgraph T2["Track 2 · Signed release"]
        direction LR
        alpha26["Alpha.26 (immutable)"] -->|"published installer"| a26Target["Windows 11 WSL2 Ubuntu 24.04"]
    end
    subgraph T1["Track 1 · Plain files"]
        direction LR
        templates["Standalone templates"] -->|"clone directly"| noHost["No host required"]
    end
```

| Track | Platforms | Release identity and signing | What it provides |
| --- | --- | --- | --- |
| Standalone templates | Any system with Git and a text editor | Independent Git repositories, no host installer | Plain-file workflows (`ProjectState_Template` and `StudyState_Template`) with no StatePort runtime required |
| StatePort Alpha.26 | Windows 11 x64 via WSL2 with stock Ubuntu 24.04 | Immutable signed release with published installer | Early-alpha web UI, study sample, and Git template import. Does not include all features of Layer 9 Preview 1.1 |
| StatePort Layer 9 Preview 1.1 | Linux x86-64 native, or Windows 11 x64 via WSL2 with Ubuntu 24.04 and systemd | Additional unsigned release shipped as separate zip bundles | Browser UI on loopback ports, four local account-free starters, versioned goals, receipt search, review and recheck, recovery, state-only transfer, and optional host or rootless Podman jobs |

The published Alpha.26 installer and versioned release tree remain immutable. Layer 9 Preview 1.1 sits beside Alpha.26 as an additional unsigned preview rather than replacing signed Alpha.26 in place.

# 3. How Layer 9 Preview 1.1 runs on your machine

Layer 9 Preview 1.1 is built for local browser use on a single machine. Loopback means the local network address `127.0.0.1`, which only your own computer can reach by default. No cloud account is required to explore the built-in starters.

```mermaid
flowchart TB
    accTitle: Loopback runtime layout for Layer 9 Preview 1.1
    accDescr: Your browser opens the interface at 127.0.0.1 on port 21780. Two additional loopback service ports 21790 and 21791 support local operation. Work uses four local account-free starters plus a study sample, and optional host or rootless Podman worker containers exit when done.
    browser["Browser UI on 127.0.0.1:21780"]
    browser -->|"loopback"| svc["Additional loopback service ports 21790 and 21791"]
    svc --> workspaces["Four local account-free starters + study sample"]
    svc --> jobs["Optional host or rootless Podman job"]
    jobs -->|"exit when done"| results["Recorded output and receipts"]
    workspaces --> results
```

- **Interface address.** Open `http://127.0.0.1:21780` in your browser.
- **Supporting loopback ports.** Two additional loopback service ports (`21790` and `21791`) support local operation behind the interface.
- **Linux target.** Native Linux x86-64.
- **Windows target.** Windows 11 x64 running WSL2 with Ubuntu 24.04 and systemd enabled.
- **Optional job execution.** Jobs can run either on the host or inside rootless Podman (a container tool that runs without administrator privileges). Worker jobs request only the resources configured for them, and worker containers exit when the job ends instead of remaining idle in the background.
- **Hardware expectations.** No minimum CPU, memory, or disk floor has been formally measured for Layer 9 Preview 1.1. Test on a laptop or virtual machine using non-critical data and your own backups.

# 4. The local workflow in Layer 9 Preview 1.1

In the Stateware model, durable state lives in files you can inspect, while checks and approvals guard every change. Layer 9 Preview 1.1 turns that pattern into a concrete local workflow built around four account-free starters plus a study sample.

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

- **Four local account-free starters.** Start working immediately without creating an external account or adding API keys.
- **Study sample.** Explore a concrete learning example before building or importing your own workspace.
- **Read checks.** Inspect workspace state without modifying files.
- **Reviewed writes.** Inspect proposed edits before they change the workspace.
- **Versioned goals.** Track what the work is aimed at across revisions instead of overwriting earlier intent silently.
- **Exact work review and recheck.** Review a concrete piece of work and run a fresh check against it.
- **Receipt search.** Search the loaded records to see what ran and what changed. Load older receipts in groups of up to 50. The same search applies to each new group.
- **Recovery.** Restore usable workspace state after an interruption or mistake.
- **State-only transfer.** Move saved state from one instance into an independently approved fresh matching starter without silently copying unapproved definitions or host permissions.

# 5. Mapping Stateware v2.0 design to what exists today

The table below separates long-term design concepts from what can be tested in Alpha.26 and Layer 9 Preview 1.1. Keep in mind that design claims in [Stateware Version 2.0](stateware-whitepaper-public-v2.0.html) describe target architecture rather than current guarantees.

| Stateware v2.0 concept | Layer 9 Preview 1.1 (unsigned preview) | Signed Alpha.26 (immutable release) | Beyond current releases or unmeasured |
| --- | --- | --- | --- |
| Durable instance state | Four local account-free starters, study sample, and versioned goals | Bundled study sample and imported Git template copies | Cross-machine automatic sync and multi-writer conflict merging |
| Deterministic checks and reviewed writes | Read checks, reviewed writes, and exact work review and recheck | Template check actions and diff-based approvals | Automated judgment for outcomes that resist mechanical checks |
| Receipts and inspection | Searchable receipt records | Operation receipts inside the early-alpha interface | Independent third-party audit of recorder guarantees |
| Recovery and portability | Recovery path and state-only transfer to an independently approved fresh matching starter | Backup and restore as a new application in the virtual machine test | Universal execution portability across arbitrary hosts |
| Optional execution boundary | Optional host or rootless Podman jobs with worker containers exiting when done | Containerized early-alpha runtime on WSL2 Ubuntu 24.04 | Full isolation proof against hostile code |
| Long-running agent work and resource leases | Outside the account-free core loop | Not measured on Alpha.26 | Unattended switching across models under enforced leases |
| Hardware and qualification | Unsigned preview with no measured hardware minimum | Virtual machine test recorded, physical Windows and cold reboot not yet measured | Physical hardware verification, human acceptance, and production readiness |

# 6. Artifacts, catalog, source history, and reporting

Published release files and source snapshots follow clear repository boundaries.

- **Signed Alpha.26.** Download details stay on the [StatePort download page](../download/) and status details stay on the [release status page](../releases/). The [StatePort-Source](https://github.com/lennertvhoy/StatePort-Source) repository was archived read-only at Alpha.26 on 13 December 2026.
- **Layer 9 Preview 1.1 release bundle.** Direct release assets under tag `layer9-preview-1.1` on `StatePort-Site` are [StatePort-Layer9-Linux.zip](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Linux.zip), [StatePort-Layer9-Windows.zip](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Windows.zip), [SHA256SUMS](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/SHA256SUMS), and [StatePort-Layer9-Source.bundle](https://github.com/lennertvhoy/StatePort-Site/releases/download/layer9-preview-1.1/StatePort-Layer9-Source.bundle). Because Layer 9 Preview 1.1 is unsigned, verify `SHA256SUMS` before unpacking either zip archive.
- **Open starter catalog.** Starter packages live in the public [StatePort-Catalog](https://github.com/lennertvhoy/StatePort-Catalog) repository under release [v1.0.0](https://github.com/lennertvhoy/StatePort-Catalog/releases/tag/v1.0.0), providing each starter `.zip` archive separately.
- **Standalone templates.** Clone [ProjectState_Template](https://github.com/lennertvhoy/ProjectState_Template) or [StudyState_Template](https://github.com/lennertvhoy/StudyState_Template) directly from GitHub when you want plain files without installing any host runtime.
- **Issues and security reports.** File bug reports on [StatePort-Site Issues](https://github.com/lennertvhoy/StatePort-Site/issues) and private vulnerability reports on [GitHub Security Advisories](https://github.com/lennertvhoy/StatePort-Site/security/advisories/new) rather than on the archived `StatePort-Source` repository.

# 7. What the tests showed

A Windows 11 Pro 25H2 virtual machine ran the four starters in Microsoft Edge. It had four virtual processors and 6 GiB of memory. Ubuntu 24.04 under WSL2 reported 2.8 GiB. During the original Preview 1 test, all four saved changes survived a WSL shutdown. After a Windows restart, launching Start-StatePort.cmd reopened the saved work.

A separate clean installation of Preview 1 created a second copy of each starter without changing the original files. All four saved records moved from Windows to Linux and matched after restarting both applications. The checks compared the data values, allowing for differences in JSON formatting.

Preview 1.1 adds access to older receipts. In a separate Linux test, an application accumulated 106 receipts. A search for the first installation record found it after two requests for older records. The test passed in a desktop browser and at widths of 320 and 390 pixels.

Preview 1.1 also read a saved custom port during an upgrade in Windows. Both the installed service and the Windows health check used port 22660.

In 75 samples taken while installing and using starters in Preview 1, median memory use for the whole Windows virtual machine was 4.86 GiB. The highest sample was 5.68 GiB. With eight applications listed, the browser made three background requests in 49 seconds. The memory figures include Windows, Edge, Ubuntu and other processes. They cannot establish a minimum for StatePort.

With eight apps listed in Edge, the four Preview 1.1 service processes in Ubuntu used 0.44 seconds of processor time over 45 seconds, about 1% of one core. At the end of that sample they used 148 MiB of proportional memory, which counts shared memory in proportion to each process’s share. This excludes the browser, the operating systems and optional jobs. Two browser observations recorded three requests in 52 seconds and 14 in 48 seconds. Windows and Ubuntu updates were running during testing.

- Both versions are previews. Keep a backup and test recovery before relying on them.
- No hardware minimum has been measured for Layer 9 Preview 1.1.
- Physical Windows testing, unattended recovery after a cold boot and human acceptance remain open.
- A receipt records what the host saw. It does not prove an answer is factually right or that a person approved the outcome.
- For the four bundled starters, a transfer moves up to 1 MiB (1,048,576 bytes) of saved data to a fresh copy at the same revision. The receiving installation keeps its own permissions. The transfer excludes credentials and code.
- Local loopback storage does not stop an external AI provider from receiving data if you deliberately connect one and send context to it.

# 8. Sources and limits

The release status page records the tested setup. The source bundle and pinned catalog let readers inspect the implementation and reproduce a starter workflow.

| Claim type | Examples in this paper | Basis and status |
| --- | --- | --- |
| Conceptual architecture | Durable state as the application boundary, evaluators, leases, and improvement loops | Design arguments in the preserved [Stateware Version 2.0](stateware-whitepaper-public-v2.0.html) paper (22 October 2026). Conceptual only |
| Release and repository specification | Three public tracks, loopback ports `21780`, `21790`, and `21791`, four starters, optional Podman worker exit behavior, and direct release or catalog URLs | Documented product scope in `StatePort-Site`, the `layer9-preview-1.1` release bundle definition, and `StatePort-Catalog` release `v1.0.0` |
| Observed virtual machine evidence | Preview 1 starter persistence after reopening Windows, the Preview 1.1 custom port check and the separate Alpha.26 backup and restore rehearsal | Recorded on the [release status page](../releases/) for each tested version. These virtual machine results do not establish physical hardware compatibility |
| Unmeasured or not claimed | Hardware minimums, physical Windows 11 tests, unattended cold boot recovery, human acceptance, independent security audits, and production readiness | Not measured and not claimed for either track |

# 9. Provenance and citation

This practical paper was written on 20 December 2026 as Version 1.0 to bridge the historical architectural edition of [Stateware Version 2.0](stateware-whitepaper-public-v2.0.html) (22 October 2026) and the public release structure covering signed Alpha.26 and unsigned Layer 9 Preview 1.1. Lennert Van Hoyweghen owns the product direction, scope, and acceptance boundaries.

Suggested plain-text citation.

> Van Hoyweghen, Lennert (2026). *From Stateware Design to Local Execution* (Version 1.0, 20 December 2026). StatePort Papers. https://lennertvhoy.github.io/StatePort-Site/papers/stateport-local-implementation-v1.0.html
