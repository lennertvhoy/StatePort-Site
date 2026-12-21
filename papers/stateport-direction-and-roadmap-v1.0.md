---
title: "StatePort Architecture Direction and 90-Day Roadmap"
subtitle: "What we are keeping, what we are cutting, and how StatePort stays light, honest, and maintainable on ordinary laptops."
kicker: "STATEPORT DIRECTION AND ROADMAP"
version: "1.0"
date: "2026-12-21"
author: "Lennert Van Hoyweghen"
status: "Published direction paper (Version 1.0), 21 December 2026; updated for unsigned prerelease v0.1.0-alpha.35"
lang: en
---

Read or download this paper as [HTML](stateport-direction-and-roadmap-v1.0.html), [Markdown](stateport-direction-and-roadmap-v1.0.md), or [PDF](stateport-direction-and-roadmap-v1.0.pdf).

# 1. Why this paper exists

StatePort is an open-source, local-first browser application (`AGPL-3.0-or-later` code, `CC BY 4.0` documentation) that runs small, file-backed starter apps on your own computer. The goal is simple: keep AI-assisted work in plain files you can inspect, diff, back up, and move instead of burying it inside chat threads.

By December 2026, the codebase and idea backlog had grown wide enough to need a clear cut. Alongside a working unified prerelease (`v0.1.0-alpha.35`, unsigned, verified by `SHA-256` checksums only; source `e53f778045d9a9bc084c09a7fa4e05a7484ea306`, audited public snapshot `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6`), the project carried dozens of internal Python packages, overlapping design ideas (starter runner, coding workbench, container host, multi-instance personal control plane), and zero completed blind user tests or physical 16 GB Windows 11 laptop runs.

This paper locks down one coherent direction for the next 90 days. It separates verified facts from proposals, names what will be cut or frozen, summarizes late-2026 platform research, and sets measurable stop conditions so the project optimizes for real daily use instead of feature count.

> **Early-alpha boundary.** This roadmap does not mark `v0.1.0-alpha.35` as finished or qualified. It is an unsigned early-alpha prerelease for testing with non-critical data. Windows 11 support currently requires WSL2 (Windows Subsystem for Linux 2) with Ubuntu 24.04 and `systemd` (the Linux service manager). Standalone plain-file templates (`ProjectState_Template` and `StudyState_Template`) run with Git and a text editor alone, without WSL or any StatePort runtime.


> **Update (21 December 2026, `v0.1.0-alpha.35`):** Current unsigned prerelease `v0.1.0-alpha.35` (source `e53f778045d9a9bc084c09a7fa4e05a7484ea306`, audited public snapshot `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6`, tree `b2a0944be4c6e41533efe5691e844482bd4e369e`) builds on `v0.1.0-alpha.29` through `v0.1.0-alpha.34` (prebuilt `apps/web/dist` embedded in `stateport-linux.pyz` at `117.0 MiB` idle, keyless GitHub Actions workflow, atomic `stateport rollback`, **10 offline stdlib-only starters** from `StatePort-Catalog` `main` @ `4bd149e`, workspace mounting, 6-harness switcher, backed-up removal, and OpenCode v2 model discovery across 14 models). In `v0.1.0-alpha.35`, all **6 coding CLIs** (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) now run inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus an explicit `127.0.0.1:8414` loopback relay for `pi`) and `ll_exec.py` (Python `ctypes` Landlock clamped to the probed ABI plus a seccomp `io_uring` `EPERM` block). `kernel_probe.py` emits a live 2-line `KERNEL`/`PARITY` Proof Card header in `OrchestrationBar` and `/v1/sandbox/selftest` (checking `bwrap >= 0.12.0` for `CVE-2026-87766`/`CVE-2026-41163`, `CVE-2026-145930` "Dirty Wrap" kernel floors `7.3.9`/`6.18.68` plus `tls` module load state, and WSL interop). It also adds `/dev/null` secret masking (`--dev-bind /dev/null` in bwrap / `:ro` `/dev/null` in Podman), hardlink rejection (`st_nlink > 1`), `lstat` diff checks, startup orphan staging sweep, `edit`-mode `workspaceDiff` to `stateport.file-change-proposal/v1` with `risk_tiers` badges, `backup_crypt` and `keyring_store` status wiring, `cli-paths.json` owner/permission checks, `mcp_server.py` `stateport_host_capabilities` and `layer85.*` `_meta` validation, `#/updater` HTTP `200 OK` (`no_state`), and `claim_verify.py` (explicitly noting that byte-range `OPEN_READ` spans require tool/MCP wrappers because Landlock logs denials rather than full-file reads). Note: `sensitive-data-gateway` was kept intact because `materialize_public_snapshot.py` uses it during release auditing.

# 2. One product wedge and what we are cutting

StatePort cannot out-build full integrated development environments, raw command-line coding agents, or cloud-hosted multi-agent platforms as a solo-maintained project. Its strongest job-to-be-done is narrower:

> **Plain-file local starter apps with deterministic checks, diff-reviewed writes, rebuildable receipts, and reliable recovery, usable offline on ordinary laptops without a cloud account.**

To protect solo-maintainer sustainability, we are explicitly freezing or retiring speculative surface area:

| Component or idea | Decision | Plain reason |
| --- | --- | --- |
| Built-in native runtime (`web`, `api`, `worker`) and cockpit interface | **Keep (sole default)** | Measured at 117.0 MiB idle memory (down from 120.8 to 123.0 MiB in `0.1.0-alpha.28`) and 6 tasks on Linux x86-64. |
| Standalone `ProjectState_Template` and `StudyState_Template` | **Keep (zero-WSL option)** | Serve readers who want plain files with Git alone on Windows, macOS, or Linux. |
| `StatePort-Catalog` (`main` @ `4bd149e`, 10 offline stdlib-only starters) | **Keep (data-only)** | All 10 starters (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) are bundled inside `0.1.0-alpha.35`; validation never executes starter code. |
| Full-stack 7-image rootless Podman/Quadlet edition | **Retire for new releases** | Uses roughly 10x more idle memory in WSL2 (`1.26` to `3.08 GiB` working set, `1.9 GB` image pull) and splits testing, docs, and signing. Rootless Podman stays strictly as an optional per-job worker backend that exits when finished. Historical `Alpha.26` stays archived. |
| Multi-instance personal control plane ("organism" proposal) | **Freeze / externalize** | External schedulers and messaging assistants already evolve outside StatePort. StatePort should be a clean local component called over a small interface, not an operating system. |
| Disabled preview gateway, unwired mock secret store, unused intermediate representation modules | **Retire or archive** | Dead or mock code increases audit surface and misleads readers. Real credential storage will use native operating system keyrings directly when built. |
| Benchmark suites and separate messaging adapter | **Decouple from core install** | Optional development or evaluation tools should not bloat end-user installs. |
| Automatic swapping across multiple provider accounts | **Reject** | Conflicts with the project's single-account policy and complicates quota honesty. |

# 3. Verification-first UX instead of extra AI advice

One of our most useful empirical findings came from internal testing on 20 December 2026:

- Across **240 scored test-design assignments** (1,440 generated files), valid test sets caught **265 of 288 faults (92.0%) without generated advice** versus **245 of 288 faults (85.1%) with generated advice** (a drop of 6.94 percentage points, two-sided Fisher's exact `p = 0.0125`).
- Across **72 scored coding assignments**, StatePort tied a plain command-line coding tool (**18/18** versus **18/18**), while an earlier frozen preview scored **15/18** and text instructions alone scored **14/18**.

External research from 2025 and 2026 points in the same direction:

- **Buçinca, Malaya, and Gajos (CSCW 2021, N=199)** showed that standard AI explanations failed to stop overreliance, while **cognitive forcing functions** reduced acceptance of wrong AI suggestions. Crucially, participants gave the *lowest* satisfaction ratings to the interfaces that made them most accurate, so usability tests must measure **planted-error catch rate**, not subjective preference alone.
- **de Jong et al. (CSCW 2025, N=264 and N=210)** found that **partial explanations** reduced overreliance on incorrect AI suggestions compared to no explanation, offering a lighter middle ground.
- **Bastani et al. (Wharton / PNAS)** showed that unrestricted generative AI boosted immediate math practice performance by roughly 48 percent, yet **reduced later unassisted exam scores by 17 percent**; structured guardrails mitigated that drop.
- **Lee et al. (Microsoft Research and Carnegie Mellon University, CHI 2025)** surveyed 319 knowledge workers across nearly 1,000 AI use cases and found that higher confidence in AI output correlated with **lower critical thinking and lower cognitive effort**.
- **METR (Model Evaluation and Threat Research)** found in a mid-2025 randomized controlled trial that experienced open-source developers working on familiar repositories were **19 percent slower** with early-2025 AI tools while believing they were roughly 20 percent faster. In a **February 2026 update**, METR cautioned that the 2025 slowdown likely no longer reflects newer tools (selection bias and concurrent multi-agent use prevented a clean quantitative estimate, and a net speedup is now likely). The durable takeaway is not that AI slows everyone down, but that **perceived speed and measured correctness diverge sharply**.

**Design decision:** StatePort will treat extra AI-generated advice prose as **off by default**. Screens will lead with concrete diffs, deterministic check results, failing assertions, receipt records, and explicit constraints. Optional narrative advice stays opt-in and visually marked as unverified text.

# 4. Windows laptops and the virtualization tax

On Linux x86-64, StatePort's native runtime uses about `121` to `123 MiB` of idle memory. Inside a Windows 11 virtual machine running WSL2 with Ubuntu 24.04, StatePort's own four service processes used `148 MiB` proportional memory, yet the WSL2 hypervisor process (`vmmemWSL`) held roughly **`2,165 MiB`** inside that 6 GiB guest VM. That is roughly a 15x virtualization overhead just to run a small local web app.

We evaluated four alternatives using late-2026 platform data:

| Option | WSL2 needed? | Late-2026 assessment | Decision |
| --- | --- | --- | --- |
| **WSL2 Ubuntu 24.04 + tuned `.wslconfig`** | Yes | Works today with double-click launchers and no Windows admin rights for the native runtime. Put `memory=2GB` to `4GB` and `swap=2GB` (never `swap=0`, which risks OOM kills) under `[wsl2]`, and put `autoMemoryReclaim=gradual` (or `dropCache` for faster idle reclaim) plus `sparseVhd=true` under `[experimental]` (placing `autoMemoryReclaim` under `[wsl2]` emits an `Unknown key` warning, per `microsoft/WSL` `#10759`/`#10487`). | **Keep now (primary Windows path)** |
| **Standalone plain-file templates** | No | Zero runtime, zero virtualization overhead. Uses Git and any editor. | **Keep now (zero-WSL path)** |
| **Microsoft Execution Containers (MXC)** | No (Windows 11 24H2/25H2 `processcontainer`) | Open-sourced (MIT) by Microsoft and made generally available on **7 October 2026** (`github.com/microsoft/mxc`). Provides AppContainer-style process isolation on Windows 11 Home and Pro without WSL2. **However**, official SDKs cover .NET, TypeScript, and Rust (no first-party Python SDK yet), and late-2026 public issue reports in OpenAI Codex (`#64276`, `#56910`, `#55046`, `#58539`, `#52908`) document early-stage problems: AppContainer ACE fallback denials, `STATUS_DLL_INIT_FAILED`, orphaned named-object leaks, `bfs.sys` paged-pool RAM leaks, and stale network-drive errors. | **Time-boxed 2-day spike in Phase 3** (using `wxc-exec.exe` for read-only starter checks once upstream bugs mature) |
| **Hand-rolled Win32 Job Objects / Restricted Tokens / NTFS ACLs** | No | High solo-maintainer complexity; even larger agent tools hit disk-storm ACL loops before moving toward MXC. | **Reject** |
| **Remote Linux host browser client** | No | Browser on Windows/macOS connects over SSH or a private network (for example Tailscale) to an existing Linux box. | **Keep as future option** |
| **Alpine Linux inside WSL2** | Yes | Smaller idle guest, but `musl` breaks some prebuilt Python and Node binary packages for modest savings once `autoMemoryReclaim` is enabled. | **Reject** |

# 5. Why WebAssembly (WASI 0.3) is not replacing Python today

WASI (WebAssembly System Interface) `0.3.0` shipped on **11 June 2026** with native asynchronous I/O (`stream<T>` and `future<T>`) and runtime support in Wasmtime `v46` and later. In theory, running starter checks inside WebAssembly gives capability-based sandboxing without Linux namespaces or WSL2.

In practice, Python components built with `componentize-py` bundle an interpreter inside each component (commonly **30 MB or more** per module), require strict build-time import resolution, need runtime memory limits raised above default pooling allocations, and demand tight version alignment between guest bindings and host runtimes.

**Decision:** Keep native Python on Linux/WSL2 today. Revisit WebAssembly only for small, pure-logic starter validators written in languages that compile to compact components, not as a wholesale replacement for Python starter scripts.

# 6. Faster installs, keyless signing, and modular code

Three straightforward engineering changes remove more friction than any new feature:

1. **Prebuilt web assets inside the release artifact (zero Node.js on install, shipped since `v0.1.0-alpha.29`).** Release archives embed the compiled static frontend (`apps/web/dist`, 88 files, about `2.65 MB` uncompressed and under `1 MB` compressed) directly inside `stateport-linux.pyz`. Fresh zero-Node Linux install verified in **2 seconds** with no `node` and no `npm` on `PATH`, removing hundreds of transitive JavaScript packages and client-side npm supply-chain exposure (highlighted by the March 2026 Axios npm compromise). Datasette, Open WebUI, and Home Assistant (`home-assistant-frontend` wheels) follow this pattern. In CI and raw source checkouts, `apps/web/.npmrc` sets `min-release-age=7` (npm `v11.10+`).
2. **Keyless public signing and provenance.** `v0.1.0-alpha.35` remains unsigned with `SHA-256` checksums only because earlier manual private-key signing did not scale reliably across releases. Sigstore **Rekor v2** (generally available October 2025, tile-backed transparency log) and **Cosign v3** unified signing into a single `.sigstore.json` bundle, and **GitHub Artifact Attestations** (`actions/attest@v4`, which supersedes `actions/attest-build-provenance`) are **free for all public repositories** (private repositories require GitHub Enterprise Cloud). Building releases in a public GitHub Actions workflow gives verifiable SLSA (Supply-chain Levels for Software Artifacts) provenance without managing long-lived private keys.
3. **Incremental modular-monolith consolidation.** Maintaining 44 separate internal Python packages fragments a single-user local app. Over Phase 3, StatePort will consolidate toward 6 to 8 clear internal domains (core, runtime, approvals, catalog, providers, backup, API, CLI) enforced by import-boundary tests, following the modular-monolith approach proven by Datasette and Home Assistant. No big-bang rewrite is planned.

# 7. Honest sandboxing, backups, and threat model

- **External coding CLIs and sandbox limits.** On Linux and WSL2, `bubblewrap` isolates mount, user, and network namespaces while **Landlock** (filesystem rules since kernel `5.13`, TCP port bind/connect rules since ABI v4 / kernel `6.7`, `LANDLOCK_RESTRICT_SELF_NO_NEW_PRIVS` in ABI 11 to set `no_new_privs` atomically on success rather than removing that requirement, and capability/namespace rules in ABI 12 / Linux `7.4`) adds defense in depth alongside seccomp `io_uring` blocking (`EPERM`). Landlock is port-based only and cannot restrict traffic by hostname or IP address without a proxy, and it logs denials rather than full-file reads. In `v0.1.0-alpha.35`, all 6 coding CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) run inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus an explicit `127.0.0.1:8414` loopback relay for `pi`), secret files are masked with `/dev/null`, hardlinks (`st_nlink > 1`) are rejected, `lstat` diff checks and startup orphan staging sweeps run, staged `edit`-mode `workspaceDiff` converts to `stateport.file-change-proposal/v1` with `risk_tiers` badges, and `kernel_probe.py` reports `bwrap >= 0.12.0` (`CVE-2026-87766`/`CVE-2026-41163`), `CVE-2026-145930` ("Dirty Wrap", fixed 14 December 2026 in kernels `6.18.68`/`7.3.9`/`7.4-rc6`) plus `tls` module load state, and WSL interop. Repo-local CLI config isolation, per-conversation turn snapshots, and tool/MCP wrappers for byte-range `OPEN_READ` spans in `claim_verify.py` remain open. StatePort displays **honest per-provider capability labels** instead of implying uniform isolation.
- **Same-user threat boundary.** Plaintext `0600` local backups and keyless receipts protect against crashes, accidental edits, and mistaken agent proposals. They do **not** defend against a malicious process running as the same operating-system user.
- **Planned encryption and keyring support.** Phase 3 adds optional `age` passphrase- or key-encrypted backup exports, documentation for `restic`/`borg` offsite encrypted backups, and native operating-system keyring integration (Secret Service on Linux, Windows Credential Manager on Windows) via Python's `keyring` package to replace the unwired mock secret store.

# 8. Risk-tiered approvals, rebuildable SQLite, and stateless MCP

- **Preventing approval fatigue.** Forcing a person to approve dozens of harmless actions trains rubber-stamping, which weakens real safety. StatePort will move to three explicit risk tiers with **no invented daily count caps**:
  - **Tier 0 (Autonomous):** read-only checks, linting, search, and status.
  - **Tier 1 (Bounded workspace edits with batch undo):** reversible writes inside one starter copy, grouped into one reviewable diff bundle.
  - **Tier 2 (Explicit human approval):** destructive deletes, cross-instance restore or overwrite, external network sends, permission/auth changes, and version upgrades.
  - A two-failure circuit breaker halts repeated identical retries, and interrupted external actions record an explicit reconciliation state in a durable outbox.
- **Plain files canonical, SQLite strictly rebuildable.** User work lives in plain files (`state/data.json`, Markdown, YAML). SQLite in WAL (Write-Ahead Logging) mode serves solely as a rebuildable derived index, receipt cache, and outbox. Deleting the SQLite file and restarting must never lose user state. Users should never sync live SQLite WAL files inside tools like Syncthing or cloud drives.
- **Transfer, not custom CRDTs.** StatePort will not build custom CRDTs (Conflict-Free Replicated Data Types) or multi-device sync engines. Use Git or Jujutsu (`jj`) for version history and Syncthing or encrypted archive exports for multi-device plain files. StatePort's bounded, version-pinned `state/data.json` transfer (`<= 1 MiB`) remains strictly for local moves into fresh same-version starter copies, hardened with temp-file writes, `fsync`, atomic rename, and idempotency keys.
- **Stateless MCP boundary instead of becoming an OS.** Rather than growing into a personal operating system, StatePort will expose a narrow local interface aligned with the **28 July 2026 Model Context Protocol (MCP) specification** (stateless core without legacy `Mcp-Session-Id` handshakes, per-request `_meta` metadata, `stdio` as Tier 1 for local tools, Streamable HTTP with OAuth 2.1, RFC 9728, and RFC 8707 for optional remote access, and Tasks as an optional extension).

# 9. Updated 90-day roadmap (starting from `v0.1.0-alpha.35`)

Already shipped across `v0.1.0-alpha.29` through **`v0.1.0-alpha.35`** (21 December 2026): prebuilt `apps/web/dist` (2-second zero-Node install, `117.0 MiB` idle measured on `alpha.29`), `apps/web/.npmrc` (`min-release-age=7`), the keyless GitHub Actions workflow (`actions/attest@v4` + Cosign v3 via `sigstore/cosign-installer@v4`), atomic `stateport rollback`, the collapsed **"Show AI note"** disclosure and honest `SandboxBadge`, optional `age` (`backup_crypt.py`) and OS keyring (`keyring_store.py`) helpers and status wiring, the stateless MCP `2026-07-28` `stdio` adapter (`stateport mcp` with `stateport_host_capabilities` and `layer85.*` `_meta` validation), `risk_tiers.py` (3 tiers, 2-failure circuit breaker, `UNKNOWN_RECONCILE`, atomic JSON), the SQLite WAL delete-and-rebuild test, updated Windows `.wslconfig` guidance (`memory=4GB` + `swap=2GB` under `[wsl2]`; `autoMemoryReclaim=gradual` + `sparseVhd=true` under `[experimental]`), the printable blind human test pack (`docs/USER_TEST_PROTOCOL_ALPHA29.md`), **10 bundled offline stdlib-only starters** (`StatePort-Catalog` `main` @ `4bd149e`), workspace mounting and tool modes (`none` / `read` default / staged `edit` producing `stateport.file-change-proposal/v1` with `risk_tiers` badges), all **6 coding CLIs** (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus `127.0.0.1:8414` loopback relay for `pi`) and `ll_exec.py` (Landlock clamped to probed ABI + seccomp `io_uring` `EPERM` block), `kernel_probe.py` live 2-line `KERNEL`/`PARITY` Proof Card header and `/v1/sandbox/selftest`, `/dev/null` secret masking, hardlink rejection (`st_nlink > 1`), `lstat` diff checks, startup orphan staging sweep, `cli-paths.json` owner/permission checks, `#/updater` HTTP `200 OK` (`no_state`), `claim_verify.py`, backed-up app removal (`DELETE /v1/instances/<id>?mode=archive|remove`), and OpenCode v2 model discovery (`--standalone --log-level error`, 14 models).

Open honest-alpha gates remaining on `v0.1.0-alpha.35`: unsigned prerelease (SHA-256 verified), repo-local CLI config isolation, per-conversation turn snapshots, tool/MCP wrappers for byte-range `OPEN_READ` spans in `claim_verify.py` (Landlock logs denials only), physical 16 GB Windows 11 PC testing, cold reboot survival on `0.1.0-alpha.35`, the blind 5-user usability test, and independent security review.

What remains from 21 December 2026 to 21 March 2027:

| Window | Focus | Remaining work | Measurable outcome | Stop or pivot condition |
| --- | --- | --- | --- | --- |
| **Days 1 to 14** | First real keyless release and physical Windows PC | Trigger `.github/workflows/release-alpha.yml` on a public code release tag (`actions/attest@v4` + Cosign v3 `.sigstore.json` + `SHA256SUMS`); run `v0.1.0-alpha.35` on **one physical 16 GB Windows 11 PC** (install time, `vmmemWSL` before/after `.wslconfig`, cold reboot, upgrade + `rollback`); post 3 good first issues on GitHub | Anonymous `gh attestation verify` passes + 1 physical 16 GB Windows 11 test report published | If cold reboot or `.wslconfig` fails on physical Windows 11, fix Windows reliability before adding features |
| **Days 15 to 45** | Real humans and remaining isolation/snapshot work | Run **5 blind 1-hour tests** (Cards A to E, **1 planted subtle error** on Card C; measure catch rate, not satisfaction); fix top blockers found; add repo-local CLI config isolation, per-conversation turn snapshots, and tool/MCP wrappers for byte-range `OPEN_READ` spans in `claim_verify.py`; retest with a second round of 5 users | At least 5 blind or external users finish unassisted with at most 1 blocker and catch the planted error; zero data loss | If 3 or more of 5 blind users cannot explain StatePort's value over plain Git and templates, narrow focus to starters plus a lightweight viewer |
| **Days 46 to 90** | Security review and Windows MXC spike | Publish peer or independent security review notes (same-user boundary, loopback auth, sandbox limits); run a time-boxed **2-day `microsoft/mxc` (`wxc-exec.exe`) spike** on Windows 11 24H2/25H2 for read-only starter checks *(adopt only if upstream leaks and ACE bugs are fixed)*; evaluate remote Linux host mode if Windows users request zero-WSL; incremental domain cleanup where files are already edited | At least 10 weekly ordinary-laptop users, zero unrecoverable data loss, published security review notes | If recurring active users remain below 5 after Day 90, freeze runtime expansion and maintain standalone templates and docs only |

### Three concrete ways to help test or contribute

1. **Physical 16 GB Windows 11 test report:** Run `v0.1.0-alpha.35` inside WSL2 Ubuntu 24.04 on real hardware, measure memory before and after `.wslconfig` tuning, test a full reboot, and post an issue on [StatePort-Site Issues](https://github.com/lennertvhoy/StatePort-Site/issues).
2. **Prebuilt bundle verification:** Verify that a fresh Linux or WSL2 install of `v0.1.0-alpha.35` works without Node.js or npm installed and matches published `SHA256SUMS` (and later provenance attestations).
3. **Accessibility and cold-reader pass:** Walk through one starter app with keyboard only or a screen reader and file concrete friction points.

# 10. Sources and verification notes

- **Internal evidence (December 2026):** StatePort `v0.1.0-alpha.35` (source `e53f778045d9a9bc084c09a7fa4e05a7484ea306`, audited public snapshot `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6`, tree `b2a0944be4c6e41533efe5691e844482bd4e369e`, 10 bundled starters from `StatePort-Catalog` `main` @ `4bd149e`); earlier `v0.1.0-alpha.29` fresh Linux install measurement (`117.0 MiB` idle, 6 tasks, `1.01` CPU s); historical December 2026 Windows 11 Pro 25H2 KVM guest measurements (`148 MiB` PSS inside Ubuntu, roughly `2,165 MiB` `vmmemWSL`); 240-assignment test-design study (`265/288` without advice vs `245/288` with advice); 72-assignment coding study (`18/18` plain CLI vs `18/18` generated app vs `15/18` frozen preview vs `14/18` text alone). See the [release status page](../releases/) and [practical companion paper](stateport-local-implementation-v1.0.html).
- **Microsoft Execution Containers (MXC):** `https://github.com/microsoft/mxc` (MIT, GA 7 October 2026, Windows 11 24H2/25H2) and public late-2026 OpenAI Codex issue reports (`#64276`, `#56910`, `#55046`, `#58539`, `#52908`, `#59163`, `#67097`).
- **WASI 0.3.0:** Released 11 June 2026 (`https://wasi.dev`), supported in Wasmtime `v46+`; `componentize-py` interpreter bundling and pooling-allocator constraints.
- **Model Context Protocol (MCP):** 28 July 2026 specification update (`https://modelcontextprotocol.io`), removing `Mcp-Session-Id` handshakes in favor of a stateless core, Streamable HTTP, OAuth 2.1 with RFC 9728 and RFC 8707, and Tasks as an official extension.
- **Sigstore and GitHub Artifact Attestations:** Rekor v2 GA (October 2025, `Tessera` tile-backed log), Cosign v3 unified `.sigstore.json` bundles, and GitHub Artifact Attestations documentation (free on public repositories; GitHub Enterprise Cloud required for private repositories).
- **WSL2 configuration:** Microsoft Learn `.wslconfig` reference (`autoMemoryReclaim`: `disabled`, `gradual`, `dropCache`; `sparseVhd=true`).
- **Linux sandboxing:** `bubblewrap` unprivileged namespaces (`>= 0.12.0` checked for `CVE-2026-87766`/`CVE-2026-41163`), `CVE-2026-145930` ("Dirty Wrap", fixed 14 December 2026 in kernels `6.18.68`/`7.3.9`/`7.4-rc6`), seccomp `io_uring` `EPERM` blocking, and Linux `Landlock` LSM (filesystem rules since Linux 5.13; TCP port restrictions since ABI v4 / Linux 6.7; ABI 11 adds `LANDLOCK_RESTRICT_SELF_NO_NEW_PRIVS` to set `no_new_privs` atomically on success without removing that requirement; ABI 12 capability/namespace rules landed in Linux 7.4).
- **Empirical AI studies:** Buçinca, Malaya, and Gajos (CSCW 2021, N=199, cognitive forcing functions); de Jong et al. (CSCW 2025, N=264 and N=210, partial explanations); Bastani et al., *Generative AI Can Harm Learning* (Wharton / PNAS); Lee et al., *The Impact of Generative AI on Critical Thinking* (Microsoft Research / CMU, CHI 2025); METR mid-2025 developer productivity RCT and February 2026 methodological update (`https://metr.org`).
- **Supply-chain security:** March 2026 Axios npm compromise (`1.14.1` and `0.30.4` injected `plain-crypto-js`) and npm `v11.10+` `min-release-age` cooldown setting; `actions/attest@v4` superseding `actions/attest-build-provenance`.

Suggested plain-text citation.

> Van Hoyweghen, Lennert (2026). *StatePort Architecture Direction and 90-Day Roadmap* (Version 1.0, 21 December 2026). StatePort Papers. https://lennertvhoy.github.io/StatePort-Site/papers/stateport-direction-and-roadmap-v1.0.html
