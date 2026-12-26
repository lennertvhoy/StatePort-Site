---
title: "StatePort Architecture Direction and 90-Day Roadmap"
subtitle: "Decide in advance when new features should wait. In this historical Alpha.40 plan, a failed Windows restart test puts repairs first."
kicker: "STATEPORT DIRECTION AND ROADMAP"
version: "1.0"
date: "2026-12-21"
author: "Lennert Van Hoyweghen"
status: "Published direction paper (Version 1.0), 21 December 2026; updated for unsigned prerelease v0.1.0-alpha.40"
lang: en
---

**Reading guide.** Pick a feature you want to add. Which test result would make you postpone it? Compare your rule with the proposed Windows test in section 9 of this historical plan.

Read or download this paper as [HTML](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-direction-and-roadmap-v1.0.html), [Markdown](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-direction-and-roadmap-v1.0.md), or [PDF](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-direction-and-roadmap-v1.0.pdf).

# 1. Why this paper exists

StatePort is an open-source, local-first browser application (`AGPL-3.0-or-later` code, `CC BY 4.0` documentation) that runs small, file-backed starter apps on your own computer. The goal is simple: keep AI-assisted work in plain files you can inspect, diff, back up, and move instead of burying it inside chat threads.

By December 2026, the codebase and idea backlog had grown wide enough to need a clear cut. Alongside a working unified prerelease (`v0.1.0-alpha.40`, unsigned, verify published `SHA256SUMS` for file integrity; source `eb574ab2a590215d35173f658b681e1789c0ce76`, audited public snapshot `9e475b688ae02c6427d9a82a3193f7510b12871d`), the project carried dozens of internal Python packages, overlapping design ideas (starter runner, coding workbench, container host, multi-instance personal control plane), and zero completed blind user tests or physical 16 GB Windows 11 laptop runs.

This paper locks down one coherent direction for the next 90 days. It separates verified facts from proposals, names what will be cut or frozen, summarizes late-2026 platform research, and sets measurable stop conditions so the project optimizes for real daily use instead of feature count.

> **Early-alpha boundary.** This roadmap does not mark `v0.1.0-alpha.40` as finished, signed, production-safe, or qualified. It is an unsigned early-alpha prerelease for testing with non-critical data. Windows 11 support currently requires WSL2 (Windows Subsystem for Linux 2) with Ubuntu 24.04 and `systemd` (the Linux service manager). Standalone plain-file templates (`ProjectState_Template` and `StudyState_Template`) run with Git and a text editor alone, without WSL or any StatePort runtime.


> **21 December 2026 · StatePort 0.1.0-alpha.40.** Staged assistant edits now approve, apply, seal with typed `stateport.assistant-edit-closure-receipt/v1` closure receipts, and survive restarts cleanly (preserving older pre-fix runs intact). The Repair agent drawer opens safely in read-only mode (`useAgent: false`) and executes the chosen safe fix (including `clear_stale_leases`) with read-back verification and a receipt when clicked. A compact `Fallback: <provider> · <model>` pill (and `{N} starts`) reports real provider fallbacks, remaining UI audit fixes are complete, and `audience-lab` is upgraded to 18 actions on a synthetic Belgian SME B2B SQLite dataset (pure Python stdlib, local-fixture sinks).

Verification on 21 December 2026: backend `ruff check` clean, pytest **140 passed** (`test_assistant_edit_apply.py` + 4 regression suites), `verify_starter_catalog.py` **10/10 verified** (`test_verify_starter_catalog` **11/11**, `test_catalog_seed` **14/14**, `test_web_control` **23/23**, seeded `audience-lab` **16/16**); frontend `npm run check:frontend` exit 0 (**147/147 Vitest files / 2,017/2,017 tests**, `tsc -b --noEmit`, `eslint .`, `vite build`, bundle `2,797,301` bytes, 0 violations); live multi-turn test on a fresh `Audience lab` install (read, auto fallback, staged edit approved and applied to disk, live Repair agent fixed budget and issued receipt); and upgraded local Linux install healthy with all 3 systemd services active. These checks do not measure performance on unfamiliar repositories.

The next question is whether examples selected from the observed effects of a change catch more unfamiliar faults within the same review time. Compare against ordinary project tests, protected tests, tests targeting changed lines and a fixed list of historical examples. Reserve entire repositories for the final comparison. Count wrong approvals, wrong refusals, timeouts and review time separately. Keep the simpler approach if the added evidence does not improve decisions.

# 2. One product wedge and what we are cutting

StatePort cannot out-build full integrated development environments, raw command-line coding agents, or cloud-hosted multi-agent platforms as a solo-maintained project. Its strongest job-to-be-done is narrower:

> **Plain-file local starter apps with deterministic checks, diff-reviewed writes, rebuildable receipts, and reliable recovery, usable offline on ordinary laptops without a cloud account.**

To protect solo-maintainer sustainability, we are explicitly freezing or retiring speculative surface area:

| Component or idea | Decision | Plain reason |
| --- | --- | --- |
| Built-in native runtime (`web`, `api`, `worker`) and cockpit interface | **Keep (sole default)** | Measured at 117.0 MiB idle memory (down from 120.8 to 123.0 MiB in `0.1.0-alpha.28`) and 6 tasks on Linux x86-64. |
| Standalone `ProjectState_Template` and `StudyState_Template` | **Keep (zero-WSL option)** | Serve readers who want plain files with Git alone on Windows, macOS, or Linux. |
| `StatePort-Catalog` (`main` @ `4bd149e`, 10 offline stdlib-only starters) | **Keep (data-only)** | All 10 starters (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) are bundled inside `0.1.0-alpha.40`; validation never executes starter code. |
| Full-stack 7-image rootless Podman/Quadlet edition | **Retire for new releases** | The WSL2 measurements (`1.26` to `3.08 GiB` working set, `1.9 GB` image pull) cover the whole setup. Separate editions split testing, docs and signing. Rootless Podman stays strictly as an optional per-job worker backend that exits when finished. Historical `Alpha.26` stays archived. |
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

# 4. Windows laptops and memory use

Native StatePort on Linux used 121 to 123 MiB (mebibytes) at idle. In a Windows 11 virtual machine with 6 GiB of memory, the four Preview 1.1 services in Ubuntu 24.04 used 148 MiB, counting shared pages proportionally. Windows reported about 2,165 MiB for the whole Linux subsystem (vmmemWSL). Without an idle baseline, dividing 2,165 by 148 cannot tell us how much memory StatePort added. To estimate the app’s added cost, measure vmmemWSL on the same host with the subsystem idle, then with StatePort running. Keep other workloads fixed and repeat both measurements.

The plan compared six options in late 2026.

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
2. **Keyless public signing and provenance.** `v0.1.0-alpha.40` remains unsigned (verify published `SHA256SUMS`) because earlier manual private-key signing did not scale reliably across releases. Sigstore **Rekor v2** (generally available October 2025, tile-backed transparency log) and **Cosign v3** unified signing into a single `.sigstore.json` bundle, and **GitHub Artifact Attestations** (`actions/attest@v4`, which supersedes `actions/attest-build-provenance`) are **free for all public repositories** (private repositories require GitHub Enterprise Cloud). Building releases in a public GitHub Actions workflow gives verifiable SLSA (Supply-chain Levels for Software Artifacts) provenance without managing long-lived private keys.
3. **Incremental modular-monolith consolidation.** Maintaining 44 separate internal Python packages fragments a single-user local app. Over Phase 3, StatePort will consolidate toward 6 to 8 clear internal domains (core, runtime, approvals, catalog, providers, backup, API, CLI) enforced by import-boundary tests, following the modular-monolith approach proven by Datasette and Home Assistant. No big-bang rewrite is planned.

# 7. Honest sandboxing, backups, and threat model

- **External coding CLIs and sandbox limits.** On Linux and WSL2, `bubblewrap` isolates mount, user, and network namespaces while **Landlock** (filesystem rules since kernel `5.13`, TCP port bind/connect rules since ABI v4 / kernel `6.7`, `LANDLOCK_RESTRICT_SELF_NO_NEW_PRIVS` in ABI 11 to set `no_new_privs` atomically on success rather than removing that requirement, and capability/namespace rules in ABI 12 / Linux `7.4`) adds defense in depth alongside seccomp `io_uring` blocking (`EPERM`). Landlock is port-based only and cannot restrict traffic by hostname or IP address without a proxy, and it logs denials rather than full-file reads. Across `v0.1.0-alpha.35` and `v0.1.0-alpha.36`, all 6 coding CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) run inside `--unshare-net` / `--network none` with `sandbox_forwarder.py` multi-relay allowlisted egress (plus an explicit `127.0.0.1:8414` loopback relay for `pi`), secret files are masked with `/dev/null`, hardlinks (`st_nlink > 1`) are rejected, `lstat` diff checks and startup orphan staging sweeps run, staged `edit`-mode `workspaceDiff` converts to `stateport.file-change-proposal/v1` with `risk_tiers` badges, and `kernel_probe.py` reports `bwrap >= 0.12.0` (`CVE-2026-87766`/`CVE-2026-41163`), `CVE-2026-145930` ("Dirty Wrap", fixed 14 December 2026 in kernels `6.18.68`/`7.3.9`/`7.4-rc6`; WSL2 kernel `6.18.64.2` tracked in `microsoft/WSL#42554`) plus `tls` module load state, and WSL interop. `v0.1.0-alpha.36` added `_AGY_READ_SETTINGS` allow-rules for `read(*)` and read-only commands in `agy` plus explicit `provider_permission_denied`, `provider_timed_out`, and `provider_upstream_unavailable` classifications (with known `/dev/ptmx` `EACCES` fallback to read-only file lookup). `v0.1.0-alpha.40` adds `enforcementLayers` in `kernel_probe.py` (separating host `supported` capabilities from `requested`, `installed`, and `tested`, defaulting to `unknown`/`not_verified`), optional writable `/run/stateport-ll-status` parent mount for `ll_exec.py` status receipts (leaving `egress_dir` read-only), and runtime `claim_verify.py` wiring that marks uninstrumented CLI runs `outside_observed_channel` instead of fabricating `OPEN_READ` spans. Repo-local CLI config isolation, per-conversation turn snapshots, and instrumented tool/MCP wrappers emitting byte-range `OPEN_READ` spans remain open. StatePort displays **honest per-provider capability labels** instead of implying uniform isolation.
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

# 9. Updated 90-day roadmap (starting from `v0.1.0-alpha.40`)

The release includes ten offline starters, a prebuilt browser interface, model selection across six coding tools, staged edits and a comparison of individual test outcomes. Review records distinguish a shortened preview from a changed-file manifest. A report of host capabilities alone cannot show what a process enforced.

The release is unsigned. The comparison uses supplied outcomes and the restore example uses invented records. The journal tool can classify an interrupted change when a journal was recorded. It does not automatically repair conflicts. Physical Windows testing, a cold restart, independent security review and the maintainer pilot remain open.

For the plan covering 21 December 2026 to 21 March 2027, cover the last column. How many of five users must spot the error on Card C for you to continue? Write down your stopping rule, then compare it with the plan. Does explaining a product’s value measure error detection?

| Window | Focus | Remaining work | Measurable outcome | Stop or pivot condition |
| --- | --- | --- | --- | --- |
| **Days 1 to 14** | First real keyless release and physical Windows PC | Trigger `.github/workflows/release-alpha.yml` on a public code release tag (`actions/attest@v4` + Cosign v3 `.sigstore.json` + `SHA256SUMS`); run `v0.1.0-alpha.40` on **one physical 16 GB Windows 11 PC** (install time, `vmmemWSL` before/after `.wslconfig`, cold reboot, upgrade + `rollback`); post 3 good first issues on GitHub | Anonymous `gh attestation verify` passes + 1 physical 16 GB Windows 11 test report published | If cold reboot or `.wslconfig` fails on physical Windows 11, fix Windows reliability before adding features |
| **Days 15 to 45** | Real humans and remaining isolation/snapshot work | Run **5 blind 1-hour tests** (Cards A to E, **1 planted subtle error** on Card C; measure catch rate, not satisfaction); fix top blockers found; run the held-out multi-repository benchmark (arms A to E); add repo-local CLI config isolation, per-conversation turn snapshots, and tool/MCP wrappers for byte-range `OPEN_READ` spans in `claim_verify.py`; retest with a second round of 5 users | At least 5 blind or external users finish unassisted with at most 1 blocker and catch the planted error; zero data loss | If 3 or more of 5 blind users cannot explain StatePort's value over plain Git and templates, narrow focus to starters plus a lightweight viewer |
| **Days 46 to 90** | Security review and Windows MXC spike | Publish peer or independent security review notes (same-user boundary, loopback auth, sandbox limits); run a time-boxed **2-day `microsoft/mxc` (`wxc-exec.exe`) spike** on Windows 11 24H2/25H2 for read-only starter checks *(adopt only if upstream leaks and ACE bugs are fixed)*; evaluate remote Linux host mode if Windows users request zero-WSL; incremental domain cleanup where files are already edited | At least 10 weekly ordinary-laptop users, zero unrecoverable data loss, published security review notes | If recurring active users remain below 5 after Day 90, freeze runtime expansion and maintain standalone templates and docs only |

### Three concrete ways to help test or contribute

1. **Physical 16 GB Windows 11 test report:** Run `v0.1.0-alpha.40` inside WSL2 Ubuntu 24.04 on real hardware, measure memory before and after `.wslconfig` tuning, test a full reboot, and post an issue on [StatePort-Site Issues](https://github.com/lennertvhoy/StatePort-Site/issues).
2. **Prebuilt bundle verification:** Verify that a fresh Linux or WSL2 install of `v0.1.0-alpha.40` works without Node.js or npm installed and matches published `SHA256SUMS` (and later provenance attestations).
3. **Accessibility and cold-reader pass:** Walk through one starter app or the `restore_replay.py` clean-room example with keyboard only or a screen reader and file concrete friction points.

# 10. Sources and verification notes

- **Internal evidence (December 2026):** StatePort `v0.1.0-alpha.40` (source `eb574ab2a590215d35173f658b681e1789c0ce76`, audited public snapshot `9e475b688ae02c6427d9a82a3193f7510b12871d`, 10 bundled starters from `StatePort-Catalog` base `4bd149e` with `audience-lab` upgraded to `5c1e038473febdb1e274625b8e12f7adcb693f5a`, 18 actions; catalog bundle `abde77ffc4cb2d8b40a868ed91c6f6bdaad96aefa00a997b0618f4db7dd24687`); backend `ruff check` clean, pytest **140 passed** (`test_assistant_edit_apply.py` + 4 regression suites), `verify_starter_catalog.py` **10/10 verified** (`test_verify_starter_catalog` 11/11, `test_catalog_seed` 14/14, `test_web_control` 23/23, seeded `audience-lab` 16/16); frontend `npm run check:frontend` exit 0 (**147/147 Vitest files / 2,017/2,017 tests**, `tsc -b --noEmit`, `eslint .`, `vite build`, bundle `2,797,301` bytes, 0 violations); live multi-turn test on a fresh `Audience lab` install (read, auto fallback, staged edit approved and applied to disk, live Repair agent fixed budget and issued receipt). Prior `v0.1.0-alpha.37`–`alpha.39` baselines verified `check-diff`, `restore_replay.py --materialize`, `ll_exec.py --status-file`, `reconcile` fault test, Focus Mode, GitHub sync, and live execution trace strip. Earlier `v0.1.0-alpha.29` fresh Linux install measured `117.0 MiB` idle, 6 tasks, an unresolved processor time (1.01 seconds in the original Markdown, 1.05 in the original HTML and PDF). The historical December 2026 Windows 11 Pro 25H2 KVM guest measured `148 MiB` PSS inside Ubuntu and roughly `2,165 MiB` `vmmemWSL`; 240-assignment test-design study (`265/288` without advice vs `245/288` with advice); 72-assignment coding study (`18/18` plain CLI vs `18/18` generated app vs `15/18` frozen preview vs `14/18` text alone). See the [release status page](https://lennertvhoy.github.io/StatePort-Site/releases/) and [practical companion paper](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-local-implementation-v1.0.html).
- **Microsoft Execution Containers (MXC):** `https://github.com/microsoft/mxc` (MIT, GA 7 October 2026, Windows 11 24H2/25H2) and public late-2026 OpenAI Codex issue reports (`#64276`, `#56910`, `#55046`, `#58539`, `#52908`, `#59163`, `#67097`).
- **WASI 0.3.0:** Released 11 June 2026 (`https://wasi.dev`), supported in Wasmtime `v46+`; `componentize-py` interpreter bundling and pooling-allocator constraints.
- **Model Context Protocol (MCP):** 28 July 2026 specification update (`https://modelcontextprotocol.io`), removing `Mcp-Session-Id` handshakes in favor of a stateless core, Streamable HTTP, OAuth 2.1 with RFC 9728 and RFC 8707, and Tasks as an official extension.
- **Sigstore and GitHub Artifact Attestations:** Rekor v2 GA (October 2025, `Tessera` tile-backed log), Cosign v3 unified `.sigstore.json` bundles, and GitHub Artifact Attestations documentation (free on public repositories; GitHub Enterprise Cloud required for private repositories).
- **WSL2 configuration:** Microsoft Learn `.wslconfig` reference (`autoMemoryReclaim`: `disabled`, `gradual`, `dropCache`; `sparseVhd=true`).
- **Linux sandboxing:** `bubblewrap` unprivileged namespaces (`>= 0.12.0` checked for `CVE-2026-87766`/`CVE-2026-41163`), `CVE-2026-145930` ("Dirty Wrap", fixed 14 December 2026 in kernels `6.18.68`/`7.3.9`/`7.4-rc6`; WSL2 kernel `6.18.64.2` tracked in `microsoft/WSL#42554`), seccomp `io_uring` `EPERM` blocking, and Linux `Landlock` LSM (filesystem rules since Linux 5.13; TCP port restrictions since ABI v4 / Linux 6.7; ABI 11 adds `LANDLOCK_RESTRICT_SELF_NO_NEW_PRIVS` to set `no_new_privs` atomically on success without removing that requirement; ABI 12 capability/namespace rules landed in Linux 7.4).
- **Empirical AI studies:** Buçinca, Malaya, and Gajos (CSCW 2021, N=199, cognitive forcing functions); de Jong et al. (CSCW 2025, N=264 and N=210, partial explanations); Bastani et al., *Generative AI Can Harm Learning* (Wharton / PNAS); Lee et al., *The Impact of Generative AI on Critical Thinking* (Microsoft Research / CMU, CHI 2025); METR mid-2025 developer productivity RCT and February 2026 methodological update (`https://metr.org`).
- **Supply-chain security:** March 2026 Axios npm compromise (`1.14.1` and `0.30.4` injected `plain-crypto-js`) and npm `v11.10+` `min-release-age` cooldown setting; `actions/attest@v4` superseding `actions/attest-build-provenance`.

Suggested plain-text citation.

> Van Hoyweghen, Lennert (2026). *StatePort Architecture Direction and 90-Day Roadmap* (Version 1.0, 21 December 2026). StatePort Papers. https://lennertvhoy.github.io/StatePort-Site/papers/stateport-direction-and-roadmap-v1.0.html
