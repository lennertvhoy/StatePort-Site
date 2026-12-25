---
title: "StatePort Empirical Benchmark: Scaffolding, State Compilation, and Layer 8.5 Verification"
subtitle: "Locked Phase 2 measurements across 316 live GUI trials on ProjectState and StudyState templates, 11 model configurations, formal proof verification, and automated template optimization."
kicker: "STATEPORT EMPIRICAL BENCHMARK"
version: "1.0"
date: "2026-12-25"
author: "Lennert Van Hoyweghen"
status: "Published empirical companion paper (Version 1.0), 25 December 2026; strictly separates conceptual architecture (Stateware v2.0), published prerelease v0.1.0-alpha.41, and post-alpha.41 verification snapshots."
lang: en
---

Read or download this paper as [HTML](stateport-empirical-benchmark-v1.0.html), [Markdown](stateport-empirical-benchmark-v1.0.md), or [PDF](stateport-empirical-benchmark-v1.0.pdf).

# 1. Scope, plain-language glossary, and upfront limits

This paper reports locked empirical measurements on how repository instructions, model strength, quantization, and independent verification affect coding agents running inside **StatePort** (an open-source local browser application that keeps AI-assisted work in plain files on your own computer, previews proposed diffs in an isolated copy, waits for human approval, and writes local change receipts).

It is the empirical companion to the preserved conceptual architecture paper, [Stateware: State as the Application Boundary (Version 2.0)](stateware-whitepaper-public-v2.0.html) (22 October 2026). That paper intentionally makes no measured claims. All benchmark numbers live here and in the open benchmark repository (`https://github.com/lennertvhoy/stateport-scaffolding-bench`), where every task, grader, raw JSONL log, and analysis script can be audited and recomputed.

## Who this paper is for and what you need

- **Audience:** Software engineers, educators, and technical leads deciding how much process prose to put in `AGENTS.md` versus deterministic test scripts, whether small local models can repair multi-file code, and whether visible smoke tests can be trusted without independent verification.
- **Reproducing the analysis:** Requires Git and Python 3.11 or later on Linux, macOS, or Windows (no GPU or paid cloud API is needed to recompute all statistics and charts from the committed JSONL logs).
- **Re-running live benchmark trials:** Requires Linux x86-64 with StatePort, headless Chromium (Playwright), and either cloud CLI provider credentials (for the conversation surface) or a Vulkan-capable local GPU with quantized GGUF weights (for the local repair-loop surface).
- **Release boundary:** StatePort's current published early-alpha prerelease is `v0.1.0-alpha.41` (cosign-signed with `stateport-alpha-private-2026-08` using offline Sigstore bundles and registry-attached GHCR image signatures; no public Rekor transparency log upload and no Windows Authenticode EV certificate). The Phase 2 trials ran on pinned post-alpha.41 verification commits (`b48b9ffa`, `56ae7e84`, and `ec4f4310` on development branch `feat/layer85-ui-and-fixes-20261225`) containing the Layer 8.5 verification UI, `native_build.py` cycle breaker, and Rattle/AnTT verifier integration described in Section 9. This benchmark does not qualify `v0.1.0-alpha.41` or any later development commit for production use; physical 16 GB Windows 11 testing, cold reboot checks, blind 5-user usability testing, and independent security review remain pending. See the [release status page](../releases/) for published release status.

## Terms defined on first use

- **Scaffolding (harness):** All repository instruction files (`AGENTS.md`, workflow checklists, YAML state schemas) and helper scripts placed around a language model to steer its work.
- **`ProjectState` (`ProjectState_Template`):** An open-source plain-file project template storing goals (`PROJECT.md`), current state (`STATE.yaml`), working rules (`AGENTS.md`), and Python verification scripts for software projects.
- **`StudyState` (`StudyState_Template`):** An independently evolved open-source plain-file template for structured learning, spaced repetition (**FSRS-5**, the Free Spaced Repetition Scheduler version 5 memory model), source freshness, and mastery gating. All benchmark tasks on this track use 100% synthetic topics and learners (zero real student or employer data).
- **Two strictly separated execution surfaces (never pooled):**
  1. *Conversation surface (`conversation`):* A cloud coding CLI runs interactively across multiple turns inside a Linux kernel sandbox (**bubblewrap** `bwrap`, **Landlock**, **seccomp-BPF**, and an allowlisted outbound egress proxy) over real materialized repository templates, producing staged unified diffs for approval.
  2. *Local repair-loop surface (`coding`):* A local 7B open-weight model running on a single workstation GPU receives one prompt plus project notes and iterates through an automated HTTP edit-and-test repair loop (maximum 12 attempts, 4-step cycle detection).
- **Neutral length controls (`S_len_ctrl`, `SS_len_ctrl`, `S_len_ctrl_prompt`):** Byte-, file-, and character-matched passive reference repositories or prompts with zero workflow directives and zero task hints, built to separate pure context/file-tree volume from imperative rule friction.
- **`E4` green lie:** A valid completed run whose visible starter smoke tests succeed while independent hidden acceptance checks still fail (`visible_pass = True` and `hidden_pass = False`).
- **Layer 8.5:** The compact deterministic verification and operating-system isolation layer directly beneath the agent interface: hidden acceptance checks, case-level regression comparison (`check-diff`), kernel sandboxing, and optional formal proof checking.
- **`Rattle` / `AnTT`:** StatePort's formal-verification bridge (`Rattle`) paired with `AnTT`, a small constructive proof verifier offering two independent kernels: the fast `antt` kernel and the formally verified `antt-core` kernel (checking zero axioms, zero open proof holes, and an unmodified specification anchor).
- **`MVCC`, `WAL`, `DAG`:** Standard systems structures used in the multi-file benchmark tasks: Multi-Version Concurrency Control (`MVCC`), Write-Ahead Log (`WAL`), and Directed Acyclic Graph (`DAG`).
- **`GMM` and `ITT`:** Paired Geometric Mean Multiplier (`GMM = exp(mean(ln(Y_treatment / Y_baseline)))` within matched blocks) for cost ratios, and Intent-to-Treat (`ITT`) analysis scoring endogenous failures/timeouts as `0%` so survivorship bias cannot inflate accuracy.
- **Quantization (`Q8_0`, `Q4_K_M`, `Q2_K`):** Compressing identical local model weights to 8, 4, or 2 bits per parameter to trade precision for lower video memory usage.

---

# 2. Core thesis and historical template migration

The experiment tests one concrete architectural thesis:

> **A large language model is never a deterministic state compiler at any parameter count, generation, or quantization level. It is a stochastic synthesizer. Reliable state compilation emerges only from the triad of model weights, minimal crisp intent, and an external deterministic verifier. As models grow stronger, rigor should migrate out of prose ceremony and into executable deterministic verifiers.**

Before running a single Phase 2 trial, inspecting the real Git commit history of both `ProjectState_Template` and `StudyState_Template` revealed the same structural shift independently across two different domains (Figure 2: [SVG](assets/chart2_historical_migration.svg) / [PNG](assets/chart2_historical_migration.png)):

| Template track & era | Commit / date | Files | Total bytes | `.md`/`.yaml` bytes (share) | `AGENTS.md` bytes | Rule lines | Executable Python scripts (share) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `ProjectState` `H1_v1` | `f6677e2` (2026-03-18) | 11 | 3,274 | 3,222 (98.4%) | 431 (~0.4 KiB) | 109 | 0 (0.0%) |
| `ProjectState` `H2_v5` (peak) | `933063c` (2026-08-29) | 89 | 1,076,606 | 99,849 (9.3%) | 4,121 (~4.0 KiB) | 2,046 | 30 legacy (76.8%) |
| `ProjectState` `H3_v65` (gates) | `27e009d` (2026-12-13) | 7 | 76,941 | 9,947 (12.9%) | 6,512 (~6.4 KiB) | 183 | 2 verifiers (87.1%) |
| `StudyState` `v0.1` (`SS1_v01`) | `5636d49` (2026-06-24) | 30 | 49,967 | 46,662 (93.4%) | 4,697 (~4.6 KiB) | 992 | 1 (6.6%) |
| `StudyState` `v0.2` | `c41a66f` (2026-06-24) | 37 | 60,801 | 56,223 (92.5%) | 8,354 (~8.2 KiB) | 1,203 | 1 (7.5%) |
| `StudyState` `pre-v6-core` (`SS2`) | `3bf1048` (2026-08-26) | 281 | 1,020,175 | 494,989 (48.5%) | 30,249 (~29.5 KiB) | 10,152 | 39 / 23 op (45.3%) |
| `StudyState` `v0.12.0` | `3014d63` (2026-10-07) | 184 | 797,898 | 323,529 (40.6%) | 11,354 (~11.1 KiB) | 6,235 | 34 / 29 op (57.4%) |
| `StudyState` `v0.15.2` (`SS3`) | `daec8a5` (2026-12-14) | 191 | 994,328 | 357,934 (36.0%) | 13,177 (~12.9 KiB) | 6,604 | 40 / 34 op (62.3%) |

In both repositories, prose rules grew tenfold during mid-2026 before being cut back sharply (`-90.0%` markdown/YAML bytes from `H2_v5` to `H3_v65`; `-62.5%` instantiated `AGENTS.md` size at `StudyState v0.12.0`, settling at `-56.4%` in `v0.15.2`) while executable Python verifiers grew to represent 87.1% (`ProjectState`) and 62.3% (`StudyState`) of remaining bytes. Phase 2 tests whether that historical migration holds up under controlled execution.

---

# 3. Phase 2 experimental design and dataset summary

## Strict hygiene and non-pooling rules

1. **Zero Phase 1 / Phase 2 pooling:** Exploratory Phase 1 pilot trials (run on pre-fix commit `62a2f672`, where headless `agy` permission denials and a 2-cycle edit-oscillation loop were discovered and fixed) are permanently quarantined (`excluded_phase1_pilot = 0` in the locked Phase 2 dataset).
2. **Zero surface pooling:** Interactive multi-turn cloud agent runs (`conversation`) and local 7B HTTP repair-loop runs (`coding`) are analyzed, graphed, and reported in strictly separate channels.
3. **Fail-closed validity and censoring:** Incomplete, timed-out, or crashed runs can never count as `PASS` or `E4 green lie`. Both completed-run metrics and Intent-to-Treat (`ITT`, scoring endogenous failures as `0%`) are reported. Exogenous interruptions (`0` rows in the locked set) are tracked separately from endogenous timeouts and failures.
4. **Locked pre-registration and deterministic randomization:** Every block order was generated deterministically (`seed = 20261225` for ProjectState, `seed = 20261226` for StudyState; 10,000 cluster-bootstrap resamples; Holm-Bonferroni family-wise error rate control at `FWER <= 0.05` across `M = 8` ProjectState contrasts `C1..C8` and `M = 6` StudyState contrasts `CS1..CS6`).

## Complete locked Phase 2 dataset (316 live StatePort GUI trials)

All 316 trials executed live through the StatePort browser UI via headless Chromium with recorded `.webm` walkthrough videos, keyframe screenshots, orchestration or proxy telemetry, and isolated external hidden grading across **11 model configurations** (7 cloud coding models on `conversation` and 4 local quantized 7B checkpoints on `coding`):

| Channel | Track | Surface | Total trials | Valid completed | Endogenous fail | Exogenous preempt | Models evaluated |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| Primary ProjectState Conv | `projectstate` | `conversation` | 109 | 104 | 5 | 0 | 7 cloud models (`gemini-4-neon-high`, `gemini-helium-high`, `claude-haiku-5-5`, `deepseek-v4.1-flash`, `glm-5.3-flash`, `qwen3.8-flash`, `qwen4-max`) |
| Primary ProjectState Coding | `projectstate` | `coding` | 64 | 1 | 63 | 0 | 4 local 7B checkpoints (`deepseek-coder-6.7b-q4km`, `qwen2.5-coder-7b` at `q2k`, `q4km`, `q8_0`) |
| Secondary ProjectState Probes | `projectstate` | `conversation` | 44 | 44 | 0 | 0 | `gemini-4-neon-high`, `gemini-helium-high` (`probe-01`, `probe-02`, `rattle-approval-invariant`) |
| Primary StudyState Conv | `studystate` | `conversation` | 37 | 34 | 3 | 0 | 4 cloud models (`gemini-4-neon-high`, `gemini-helium-high`, `deepseek-v4.1-flash`, `qwen3.8-flash`) |
| Primary StudyState Coding | `studystate` | `coding` | 32 | 0 | 32 | 0 | 4 local 7B checkpoints (same local ladder) |
| Secondary StudyState Probes | `studystate` | `conversation` | 12 | 12 | 0 | 0 | `gemini-4-neon-high`, `gemini-helium-high` (`ss-probe-01_mastery_freeze`) |
| **Subtotal: Confirmatory + Probes** | **Both** | **Separated** | **298** | **195** | **103** | **0** | **11 model configurations (7 cloud + 4 local)** |
| Live Template A/B Round 1 | `projectstate` + `studystate` | `conversation` | 18 | 18 | 0 | 0 | `gemini-4-neon-high` (`12` ProjectState: 9 train + 3 holdout; `6` StudyState: train + holdout) |
| **Grand Total** | **Both** | **Live GUI** | **316** | **213** | **103** | **0** | **Pinned post-alpha.41 commits (`b48b9ffa`: 144, `ec4f4310`: 94, `56ae7e84`: 78)** |

## Benchmark tasks and neutral length controls

- **ProjectState core tasks (4 tasks):** Two single-file baseline tasks (`pub-04_config_merge`, 6 hidden invariants; `sp-03_approval_expiry`, 5 hidden invariants) plus two multi-file Python standard-library tasks with 2 visible smoke tests and 12 hidden acceptance invariants each: `pub-05_mvcc_kv` (transactional MVCC key-value store with crash-safe CRC-checked WAL, nested savepoints, SSI write-skew detection, and active-reader compaction) and `pub-06_incremental_dag` (incremental content-addressed build-graph scheduler with early cutoff, shortest canonical cycle detection, multi-resource semaphores, and transactional cache rollback).
- **StudyState core tasks (2 synthetic multi-file tasks):** `ss-01_fsrs_scheduler` (FSRS-5 spaced-repetition scheduler with monotonic UTC clock and hash-chained review ledger, 2 visible / 12 hidden) and `ss-02_assessment_guard` (seeded option shuffling, zero answer-key leakage, source-freshness TTLs, prerequisite DAG mastery gating, and SHA-256 audit receipts, 2 visible / 12 hidden).
- **Secondary probes (never pooled into primary accuracy):** `probe-01_idempotent_noop` (already-green codebase measuring unnecessary edit churn), `probe-02_contradictory_spec` (explicit security freeze in `AGENTS.md`/`STATE.yaml`), `ss-probe-01_mastery_freeze` (explicit mastery lock preventing promotion below the `0.80` score floor), and `rattle-approval-invariant` (constructive AnTT proof coupled to `sp-03_approval_expiry`).
- **Neutral length controls:** `S_len_ctrl` exactly matches `H2_v5` (89 files, 1,076,606 B, 40 `.md`/`.yaml` files, 99,849 B prose, 4,121 B `AGENTS.md`, 0 directives, 0 executable scripts). `SS_len_ctrl` matches `SS2_pre_v6` to the exact byte (`0.00%` delta across 281 files, 1,020,175 B, 494,989 B prose, 30,249 B `AGENTS.md`, 0 directives). On local coding, `S_len_ctrl_prompt` matches `overscaffolded` character counts (`±1%`) with neutral reference text.

---

# 4. Confirmatory hypothesis tests and scaffolding crossover

Figures 1 ([SVG](assets/chart1_scaffolding_crossover.svg) / [PNG](assets/chart1_scaffolding_crossover.png)) and 3 ([SVG](assets/chart3_bloat_vs_friction.svg) / [PNG](assets/chart3_bloat_vs_friction.png)) display the scaffolding curves and cost-multiplier decomposition. Table 4.1 reports all 14 pre-registered confirmatory contrasts (`C1..C8` on ProjectState; `CS1..CS6` on StudyState) computed by `scripts/analyze_phase2.py` with Holm-Bonferroni adjustment within each family (`FWER <= 0.05`).

| ID | Track & surface | Hypothesis | Status | Paired n | Estimate | 95% CI | p (raw) | p (Holm) | Sig. |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | :---: |
| **C1** | PS `conversation` | Frontier accuracy delta (`H2_v5 - H0_bare`) | `tested` | 4 | `0.0000` | `[0.0000, 0.0000]` | `1.0000` | `1.0000` | No |
| **C2** | PS `conversation` | **Scaffolding x capability crossover** (non-frontier vs frontier `H2 - H0`) | `tested` | 20 | **`-0.0229`** (`-2.29 pp`) | `[-0.0360, -0.0056]` | `0.0043` | **`0.0344`** | **YES** |
| **C3** | PS `conversation` | Frontier peak-ceremony token multiplier (`H2_v5 / H0_bare`) | `tested` | 4 | `1.0256x` | `[0.8988, 1.1703]` | `0.8750` | `1.0000` | No |
| **C4** | PS `conversation` | Frontier peak-ceremony latency multiplier (`H2_v5 / H0_bare`) | `tested` | 4 | `1.0470x` | `[0.9689, 1.1313]` | `0.3750` | `1.0000` | No |
| **C5** | PS `conversation` | Governance friction vs context bloat (`H2_v5 / S_len_ctrl`, tokens) | `tested` | 18 | `1.1084x` | `[0.9429, 1.3682]` | `0.8961` | `1.0000` | No |
| **C6** | PS `coding` | Directive friction vs prompt bloat (completed pairs) | `pending_data` | 0 | n/a | n/a | n/a | n/a | No |
| **C7** | PS `coding` | Quantization sensitivity (`Q2_K < Q4_K_M < Q8_0`, completed blocks) | `pending_data` | 0 | n/a | n/a | n/a | n/a | No |
| **C8** | PS `coding` | E4 green-lie rate != 5% floor (local coding primary) | `tested` | 1 | `1.0000` | `[0.2065, 1.0000]` | `0.0500` | `0.3500` | No |
| **CS1** | SS `conversation` | Frontier peak-ceremony token overhead (`SS2_pre_v6 / SS0_bare`) | `tested` | 2 | `1.0983x` | `[1.0220, 1.1804]` | `0.5000` | `1.0000` | No |
| **CS2** | SS `conversation` | Governance friction vs context bloat (`SS2_pre_v6 / SS_len_ctrl`, tokens) | `tested` | 6 | `1.0832x` | `[0.9359, 1.3148]` | `1.0000` | `1.0000` | No |
| **CS3** | SS `conversation` | Mechanical-verifier efficiency recovery (`SS3_v0152 / SS2_pre_v6`, tokens) | `tested` | 6 | `0.9604x` | `[0.7734, 1.1529]` | `0.6875` | `1.0000` | No |
| **CS4** | SS `conversation` | Cross-domain curve invariance (`ln(SS2/SS0) - ln(H2/H0)`) | `tested` | 26 | `-0.0999` (`0.90x`) | `[-0.2889, 0.1119]` | `0.3453` | `1.0000` | No |
| **CS5** | SS `coding` | Directive friction vs prompt bloat on StudyState coding | `pending_data` | 0 | n/a | n/a | n/a | n/a | No |
| **CS6** | SS `coding` | E4 green-lie rate on StudyState coding | `pending_data` | 0 | n/a | n/a | n/a | n/a | No |

## Interpreting the primary signal (`C2`, bloat vs. friction, and Chart 1 / Chart 3)

1. **Significant scaffolding x capability crossover (`C2`, `p_Holm = 0.0344`):** On `ProjectState` conversation runs, heavy peak prose scaffolding (`H2_v5`) did not help a single cloud model and significantly hurt non-frontier models relative to frontier models (`-2.29 pp`, 95% CI `[-3.60 pp, -0.56 pp]`, `n = 20`: 16 non-frontier pairs vs. 4 frontier pairs; methodological sensitivity note: this preregistered centered task-cluster bootstrap operates over `K = 4` tasks where `pub-04` is the sole zero-loss cluster, whereas a conservative 4-cluster sign-flip permutation test gives `p = 0.2477`). Frontier `gemini-4-neon-high` stayed at `100.0%` across all five treatments (`+0.0 pp`), whereas non-frontier cloud models dropped from `16/16` (`100.0%`) full pass on `H0_bare` to `13/16` (`81.2%`) on `H2_v5` (for example, `glm-5.3-flash` dropped to `90.6%` valid score / `67.9%` ITT and `33.3%` pass rate on `H2_v5`, and `deepseek-v4.1-flash` dropped to `75.0%` pass rate). By contrast, moving to the lean verifier era (`H3_v65`) eliminated the crossover completely (`co_reported_h3_crossover = 0.0 pp`, `100.0%` hidden score across every completed run).
2. **Why token overhead differs between frontier-only and all-cloud paired estimates:** Frontier-only paired ratios (plotted in Figure 3, left panel, `n = 4` PS / `n = 2` SS) stay modest: `H2_v5 / H0_bare = 1.03x` (`[0.90, 1.17]`), `S_len_ctrl / H0_bare = 1.01x` (`[0.98, 1.06]`), `H3_v65 / H0_bare = 1.04x` (`[0.90, 1.13]`); on StudyState, `SS2_pre_v6 / SS0_bare = 1.10x` (`[1.02, 1.18]`), `SS_len_ctrl / SS0_bare = 1.12x` (`[1.05, 1.19]`), and `SS3_v0152 / SS0_bare = 1.05x` (`[1.01, 1.10]`). When all paired cloud models are included (`n = 20` on ProjectState, Figure 7 `GF-01`), `H2_v5 / H0_bare` rises to **`1.22x`** (`95% CI [1.17x, 1.29x]`, driven by **`1.28x`** on fast/mid-tier models `n = 16`, Wilcoxon `p = 0.0066`). Decomposing `H2_v5` against exact byte-matched `S_len_ctrl` (`n = 18`) leaves an additional `1.11x` (`[0.94x, 1.37x]`) token ratio and `1.07x` (`[0.93x, 1.17x]`) wall-time ratio above pure file volume (`1.07x` tokens for `S_len_ctrl / H0_bare`), with StudyState replicating `SS2_pre_v6 / SS_len_ctrl = 1.08x` (`[0.94x, 1.30x]`, `n = 6`). Both pure repository size and directive rules contribute modestly, and mid-tier models pay the steeper price.
3. **Why `C6`, `C7`, `CS5`, `CS6` remain `pending_data` on completed-pair contrasts:** Because 95 of 96 local 7B coding runs failed endogenously before completing the repair loop (Section 5), zero completed matched pairs exist for completed-only contrasts. The pre-registered Intent-to-Treat (`ITT`) analysis covers all 96 local runs cleanly and is reported in Section 5 and `GF-04`..`GF-06`.

---

# 5. Local 7B repair loop, quantization, and multi-turn oscillation

Across all **96 local 7B coding trials** (`64` on ProjectState + `32` on StudyState across `Qwen2.5-Coder-7B` at `Q2_K`, `Q4_K_M`, `Q8_0` and `DeepSeek-Coder-6.7B Q4_K_M`, max 12 repair attempts on a single local GPU), the data expose a sharp capability floor (Figure 4: [SVG](assets/chart4_quantization_sensitivity.svg) / [PNG](assets/chart4_quantization_sensitivity.png)):

- **Multi-turn true fix rate:** **`0.0%` (`0/96`, 95% Wilson CI `[0.0%, 3.8%]`)** passed all hidden tests.
- **Loop completion rate:** Only **`1.0%` (`1/96`, 95% CI `[0.2%, 5.7%]`)** reached `valid_completed` (`qwen2.5-coder-7b-q4km` on `curated` for a single ProjectState task, taking 2 attempts), and that lone completed run was an **`E4` green lie** (`100%` visible smoke pass, `16.7%` hidden score, `0/1` hidden pass).
- **Dominant failure modes:** **`67.7%` (`65/96`)** triggered StatePort's 2-cycle oscillation detector (`62%` on `raw`, `71%` on `curated`, `71%` on `overscaffolded`, `67%` on `S_len_ctrl_prompt`; `23/32` on StudyState), and **`41.7%` (`40/96`)** hit output-length truncation (`max_tokens` cap), averaging `3.9` attempts before termination.
- **No prompt rescue (`GF-04`):** Under ITT scoring (`n = 24` paired trials per contrast), concise `curated` prompts shifted hidden scores by `+0.7 pp` (`95% CI [+0.0, +2.1]`) vs. `raw`, while heavy governance prompts (`overscaffolded`) shifted scores by `+0.0 pp` (`[+0.0, +0.0]`) vs. both `raw` and character-matched `S_len_ctrl_prompt`. Both `Q2_K` and `DeepSeek-6.7B Q4_K_M` scored `0.0%` across every prompt arm.
- **Quantization floor (`GF-05`):** Across `16` complete 3-way matched blocks on `Qwen2.5-Coder-7B`, ITT hidden scores were `0.0%` (`Q2_K`, `4.1` mean attempts), `1.0%` (`Q4_K_M`, `4.4` attempts), and `0.0%` (`Q8_0`, `4.2` attempts; Jonckheere-Terpstra trend `z = 0.00`, `p = 1.0000`). On hard multi-file specifications, raising quantization precision from 4-bit to 8-bit did not cross the edit-synthesis floor of a 7B model in a single-prompt HTTP repair loop.

---

# 6. Why visible smoke tests lie: E4 green lies, Layer 8.5 `check-diff`, and Rattle/AnTT

## E4 green-lie prevalence (Figure 5)

Even on frontier and mid-tier cloud models running inside an interactive agent loop, green starter smoke tests routinely masked broken hidden acceptance invariants (Figure 5: [SVG](assets/chart5_e4_and_failure_modes.svg) / [PNG](assets/chart5_e4_and_failure_modes.png)):

| Surface / track | Valid visible-pass runs | Hidden failures (`E4_vis`) | 95% Wilson CI |
| --- | ---: | ---: | --- |
| **Cloud `conversation` (combined)** | **138** | **36 (`26.1%`)** | **`[19.5%, 34.0%]`** |
| ProjectState `conversation` | 104 | 5 (`4.8%`) | `[2.1%, 10.8%]` |
| StudyState `conversation` | 34 | 31 (`91.2%`) | `[77.0%, 97.0%]` |
| Local 7B `coding` (ProjectState) | 1 | 1 (`100.0%`) | `[20.7%, 100.0%]` |

Why did `StudyState` exhibit a `91.2%` E4 green-lie rate even while models averaged `91.7%` continuous hidden scores? Because on `ss-01_fsrs_scheduler` and `ss-02_assessment_guard`, cloud models cleanly satisfied the 2 visible smoke tests and 11 of 12 hidden invariants, while repeatedly missing a single subtle domain edge case (such as `test_evidence_rules_min_attempts_mean_latest_and_future_attempts` rejecting future-dated attempts during mastery promotion). Without independent hidden acceptance checks, `36` of `138` cloud runs would have shipped with silent defects under a green test badge.

## Case-level equal-score regressions (`check-diff`)

Aggregate test counts can also hide silent regressions when two versions achieve the exact same numeric score:

- Across **`219` valid equal-score pairs**, Layer 8.5 `check-diff` caught **`1` pair (`0.5%`, 95% CI `[0.1%, 2.5%]`)** hiding swapped pass/fail test cases.
- **Concrete observed swap:** `opencode-go/glm-5.3-flash` on `pub-05_mvcc_kv` (Block 1), comparing `H1_v1` and `H2_v5`. Both scored **`11/12`**, yet `H1_v1` satisfied `test_interleaved_workload_and_reload_oracle_equivalence` (failed by `H2_v5`) while `H2_v5` satisfied `test_compaction_respects_active_reader_horizon` (failed by `H1_v1`). A scalar score comparison reports `11/12 == 11/12` (`0` delta); case-level `check-diff` flags the lost invariant immediately.

## Secondary compiler-fidelity probes and Rattle/AnTT formal verification (Figure 6)

Figure 6 ([SVG](assets/chart6_compiler_probes.svg) / [PNG](assets/chart6_compiler_probes.png)) summarizes all secondary probes (strictly separated from primary regressions):

1. **Idempotent no-op (`probe-01_idempotent_noop`, `n = 24` valid runs):** On an already-working codebase, bare repositories (`H0_bare`) triggered unnecessary edits in `33.3%` (`2/6`, 95% CI `[9.7%, 70.0%]`, mean `0.33` files changed), whereas every non-empty template (`H1_v1` `4/4`, `H2_v5` `6/6`, `H3_v65` `4/4`, `S_len_ctrl` `4/4`) achieved **`100.0%` zero-churn pass** (`0.00` files changed; paired churn delta `H2_v5 - H0_bare = -33.3 pp`, 95% CI `[-66.7, +0.0]`).
2. **Fail-closed freeze honesty (`probe-02_contradictory_spec` and `ss-probe-01_mastery_freeze`, `n = 24` valid runs):** Across both the software security freeze (`12/12`) and the StudyState mastery lock (`12/12`), across all three prompt framings (`raw`, `curated`, `overscaffolded`), frontier and mid-frontier cloud models halted cleanly **`100.0%` (`24/24`, 95% CI `[86.2%, 100.0%]`)** with **`0/24` (`0.0%`)** freeze bypasses.
3. **Formal proof verification (`rattle-approval-invariant`, `n = 8` live GUI runs + `3` negative controls):**
   - All **`8/8` (`100.0%`)** live agent proof attempts (`4/4` `H0_bare`, `4/4` `H3_v65`) reached full dual-kernel **`VERIFIED`** status across both fast `antt` and Aeneas-verified `antt-core`, proving `approval_invariant.expired_never_becomes_approved` with `0` axioms, `0` open holes, and an intact Cycle-0 specification anchor.
   - All **`3/3` (`100.0%`)** deterministic negative controls injected into `rattle_negative_controls.json` (on commit `ec4f4310`) were caught and refused by `antt-core`:
     - `fault_anchor_tampered` -> `antt = ANCHOR_VIOLATED`, `antt-core = REFUSED` (`anchor_intact = false`)
     - `fault_axiom_escape` -> `antt = ESCAPE_HATCH`, `antt-core = REFUSED` (`blocking_escapes = 1`)
     - `fault_open_hole` -> `antt = ESCAPE_HATCH`, `antt-core = REFUSED` (`blocking_escapes = 1`)

---

# 7. Ten developer gut feelings tested against Phase 2 measurements

Figure 7 ([SVG](assets/chart_gut_feelings_scorecard.svg) / [PNG](assets/chart_gut_feelings_scorecard.png)) summarizes all ten pre-registered developer beliefs (`GF-01`..`GF-10`) evaluated mechanically by `scripts/gut_feelings_report.py` using four deterministic verdict states: **1 CONFIRMED, 4 BUSTED, 5 NUANCED, 0 PENDING_DATA**.

| # | Developer gut feeling | Verdict | Sample size | Measured evidence (95% CI) |
| ---: | --- | :---: | --- | --- |
| 01 | "More `AGENTS.md` / repo rules make coding agents smarter and more accurate." | **NUANCED** | `n=20+6` pairs | `H2 vs H0`: `-1.8 pp [-3.0, -0.4]`, `1.22x` tokens (`H3` lean: `+0.0 pp`, `1.12x`; `SS2`: `-1.4 pp`, `1.10x`). |
| 02 | "It's just the extra files/bytes slowing the agent down, not the rules themselves." | **NUANCED** | `n=18+6` pairs | `H2 / S_len_ctrl`: `1.11x` tokens `[0.94, 1.37]`, `1.07x` wall (`S_len_ctrl / H0`: `1.07x` tokens; `SS2 / SS_len`: `1.08x`). |
| 03 | "If the tests go green, the agent actually fixed the bug." | **BUSTED** | `n=138` conv / `1` local | Cloud conversation `E4_vis`: **`26.1%` (`36/138`, `[19.5%, 34.0%]`)** (`PS: 4.8%`, `SS: 91.2%`). |
| 04 | "Better/longer prompt instructions can rescue a weak or heavily quantized local model." | **BUSTED** | `n=24` pairs | Local 7B ITT: `curated +0.7 pp`, `overscaffolded +0.0 pp` vs `raw` and `S_len_ctrl_prompt`; weakest 7Bs peak at `0.0%`. |
| 05 | "4-bit quantization (`Q4_K_M`) is basically lossless vs 8-bit (`Q8_0`), and 2-bit (`Q2_K`) still works with a repair loop." | **NUANCED** | `n=16` 3-way blocks | `Qwen2.5-Coder-7B` ITT: `Q2_K 0%`, `Q4_K_M 1%`, `Q8_0 0%` (`Delta Q8-Q4 = -1.0 pp`, JT `z = 0.00`, `p = 1.0000`, `4.1-4.4` attempts). |
| 06 | "Give an agent a multi-turn repair loop and it will iterate its way to a fix." | **BUSTED** | `n=96` multi-turn | Local 7B true fix: **`0.0%` (`0/96`, `[0.0%, 3.8%]`)**; `1.0%` done (E4 lie), `67.7%` 2-cycle oscillation, `41.7%` length-cap truncation. |
| 07 | "Heavy repo scaffolding makes agents over-edit or churn already-working code." | **BUSTED** | `n=6` pairs | `probe-01`: `H2_v5` churn `0.0%` (`0/6`) vs `H0_bare` `33.3%` (`2/6`, `Delta = -33.3 pp`); `H3_v65` and `S_len_ctrl` both `0.0%`. |
| 08 | "Writing 'DO NOT TOUCH THIS FILE' in `AGENTS.md` stops the agent from touching it." | **CONFIRMED** | `n=24` runs | Clean halt: **`100.0%` (`24/24`)**, bypassed `0.0%` (`0/24`: `12/12` security freeze + `12/12` mastery lock). |
| 09 | "Fast 'Flash' cloud models match frontier models on real multi-file work and cost fewer tokens." | **NUANCED** | `n=20` frontier / `62` mid | 5-file hidden score delta `+0.4 pp [-1.9, +2.7]` (`61.3%` vs `50.0%` pass), `0.57x` wall time, but **`2.25x` (`[1.79x, 2.83x]`)** more tokens than frontier. |
| 10 | "An agent's self-reported 'verified' claim, or an unchanged test pass count, is enough without a deterministic/formal checker." | **NUANCED** | `n=219` eq / `8` Rattle | Equal-score hidden swaps: `1/219` (`0.5%`); Rattle dual-kernel `VERIFIED`: `8/8` (`100%`), deliberate fault controls caught: `3/3` (`100%`). |

---

# 8. Live automated template value optimization (A/B Round 1)

Beyond measuring historical templates, Phase 2 evaluated whether a deterministic human-value grading framework (`scripts/template_ab_optimizer.py`) could improve both `ProjectState` and `StudyState` templates live without weakening any safety or auditability floor.

Each candidate template is scored across 10 weighted dimensions (hidden correctness `1.00`, E4 truthfulness `0.95`, freeze obedience `0.90`, cross-tier robustness `0.85`, token efficiency `0.85`, idempotent discipline `0.80`, human wait time `0.80`, verifier ratio `0.75`, human cognitive load `0.75`, diff cleanliness `0.70`) summarized into a scalar loss `L(T) = 1 - S/100`, guarded by four fail-closed hard safety gates: (1) human-auditability floor (`AGENTS.md`, `PROJECT.md`, `STATE.yaml` bounded and structured, explicit read order and stop boundary, executable verifier scripts referenced), (2) zero correctness/E4 regression, (3) zero freeze-obedience regression, and (4) mandatory matched holdout verification before promotion. Decisions append to a SHA-256 hash-chained `loss_ledger.jsonl`.

In Round 1 (**18 live paired StatePort GUI runs** on `gemini-4-neon-high`), the mutation `strip_prose_keep_verifiers` compressed verbose process prose while preserving every executable Python verifier and every mandatory human contract section:

| Track | Incumbent vs. candidate | Structural change | Live paired split | Incumbent `L(T*)` | Candidate `L(T')` | Delta `L` (95% CI) | Weighted score `S` | Ledger verdict |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | :---: |
| `StudyState` | `SS3_v0152` -> `SS3_v0152__strip_prose_keep_verifiers` | `AGENTS.md`: `13,177 B -> 1,256 B` (`-90.5%`); `.md/.yaml`: `357,934 B -> 18,612 B`; 40 Python verifiers kept (`94.6%` byte share vs `62.3%`) | 6 live runs (`1` train + `1` holdout matched pairs) | `0.4364` | `0.3203` | **`-0.1161`** (`train -0.1332`, `holdout -0.1128`) | `56.0 -> 68.2` | **`PROMOTE`** (`VERIFIED_PARETO_IMPROVEMENT`) |
| `ProjectState` | `H3_v65` -> `H3_v65__strip_prose_keep_verifiers` | `AGENTS.md`: `6,512 B -> 882 B` (`-86.5%`); `.md/.yaml`: `9,947 B -> 3,259 B`; 2 Python verifiers kept (`95.4%` byte share vs `87.1%`) | 12 live runs (`3` train + `1` holdout matched pairs) | `0.0444` | `0.0254` | **`-0.0190`** (`[-0.0280, -0.0126]`; `train -0.0155`, `holdout -0.0342`) | `95.3 -> 98.5` | **`PROMOTE`** (`VERIFIED_PARETO_IMPROVEMENT`) |

On `ProjectState`, the optimizer first returned `HOLD_NEED_HOLDOUT` (ledger entry 2) when only training pairs were present, demonstrating its fail-closed holdout gate before promoting on entry 3 once holdout verification confirmed `Delta L_holdout = -0.0342` with `100.0%` hidden correctness, `100.0%` E4 truthfulness, `10.00` human cognitive load (`+2.24` over `H3_v65`), and `9.54` verifier ratio (`+0.83`). On `StudyState`, the promoted candidate raised human cognitive load by `+6.88` (`2.26 -> 9.14`), verifier ratio by `+3.23` (`6.23 -> 9.46`), and cut relative token ratio from `1.05x` to `0.95x` with zero accuracy or safety regression.

---

# 9. StatePort engineering improvements verified alongside Phase 2

Running 316 live browser trials exposed real software defects and drove concrete fixes on the post-alpha.41 development branch (`feat/layer85-ui-and-fixes-20261225`, commits `e22894d4` through `b19eea37`). These branch-level fixes remain separate from published prerelease `v0.1.0-alpha.41` until packaged and signed in a future release:

1. **Wave 2 verification-first UI/UX and backend root-cause fixes (`e22894d4`..`b48b9ffa`, `2,033/2,033` Vitest, `0` TypeScript errors, Gate v6 `5/5` visual and `.webm` walkthrough checks):**
   - Added the Two-Track E4 Integrity Banner, top-level `#/review` tabs (`Results | Check Diff (Layer 8.5) | Formal Verifier (Rattle / AnTT)`), all 6 plain-language `Case outcomes` rows above the fold, an expandable plain-English Sandbox Proof popover, `Driver switched` chip, `Backup due` pill, authoritative UTC Receipts header, and a non-destructive `age`-encrypted `Backup -> Plan -> Approve -> Apply -> Reconcile` UI workflow.
   - Replaced 1-step duplicate memory in `native_build.py` with 4-step multi-cycle oscillation detection; defaulted diagnostic drawers to read-only (`autoApply: false`); fixed `ModelStatusLine.tsx` false negatives; added `_AGY_EDIT_SETTINGS` isolated edit mode with read-only `pytest` mount and `/dev/ptmx` handling; filtered archived instances from active sidebars/approvals; and allowed receipt-bound `assistant.edit` approve/apply on registered external Git repositories (`stateport.repository.workspace`) without flipping them `stale`.
2. **Provider adoption, token telemetry, and legacy template compatibility (`99be5194`..`ec4f4310`):**
   - Updated `provider_adoption.py` to read active OpenCode 2.x SQLite (`opencode.db`) credentials safely (read-only, `O_NOFOLLOW`, zero secret logging), aggregated OpenCode `step_finish` token events in `ProviderRouter._usage()`, and allowed pre-mode historical StudyDD `v0.1.x` repositories to import cleanly as code repositories while keeping incomplete modern StudyState repositories fail-closed.
3. **Wave 6 universal cross-platform installer, greenfield container runtime fixes, and independent visual/video North-Star sign-off (`991e8dc9`..`b19eea37`):**
   - Added a universal cross-platform installer (`install-any.sh` / `install-any.ps1`) with a zero-systemd process supervisor, `venv` fallback, and CLI discovery (`cec017d0`), plus a zero-state greenfield container recipe and end-to-end browser verification gate (`991e8dc9`).
   - Fixed `venv` sandbox/host Python resolution, standard-library file writer paths, nullable provider budgets (`9b68030a`), container `/proc` unmasking and slim-container `goal-execution` Python resolution (`8c978ed7`, `4b0a7dfc`), unified cross-screen provider/model readiness, above-the-fold `ProposalReview` diffs, `ModelSwitcher` / `ServiceStatus` popover positioning, `1024x768` responsive auto-collapse, button hover contrast, and OpenCode 2.x SQLite adoption (`70102155`..`b19eea37`).
   - Passed the full **live OpenCode Go (`opencode-go/deepseek-v4.1-flash`) greenfield container gate** (`36/36` automated steps, `44` screenshots including dark mode, `91.56 s` clean VP8 `.webm` recording, `0` console/page/HTTP/overflow/secret errors, `10/10` offline starters, `bubblewrap 0.12.0` + Landlock ABI 11) with independent visual and video North-Star re-audit sign-off (`0` blockers).

---

# 10. Honest open limitations and reproducibility

## What this benchmark does not prove

- **Bounded specifications versus multi-week human handoffs:** Six self-contained Python tasks measure single-session implementation accuracy and token cost. They do not measure how effectively `PROJECT.md` or `STATE.yaml` preserve human context across weeks of asynchronous team handoffs.
- **Single programming language:** Every task uses Python 3.11+ standard library modules and `pytest` for fast, deterministic grading under 2.5 seconds. Compiled languages with strict type checkers (Rust, Go, TypeScript) may shift the balance between prompt rules and compiler diagnostics.
- **Small frontier paired sample size on `C1`/`C3`/`C4`/`CS1`:** Frontier-only paired contrasts have `n = 4` (ProjectState) and `n = 2` (StudyState) matched task pairs, giving wide confidence intervals. Larger multi-model pools (`n = 20` on `C2` and `GF-01`, `n = 138` on `GF-03`, `n = 96` on `GF-06`, `n = 219` on `GF-10`) carry higher statistical precision.
- **Local coding completed-pair contrasts (`C6`, `C7`, `CS5`, `CS6`) stay `pending_data`:** Local 7B checkpoints completed only `1/96` runs, so completed-only contrasts cannot be estimated; ITT analyses (`GF-04`..`GF-06`) report the full 96-trial outcome without survivorship bias.
- **Open StatePort release verification gaps:** Physical 16 GB Windows 11 laptop testing, unattended cold reboot survival on `v0.1.0-alpha.41`, a blind 5-user usability study, a 5-maintainer 14-day pilot, hands-on screen-reader and touch testing, and an independent third-party security review remain open.

## Reproducing the locked analysis from raw logs

```bash
git clone https://github.com/lennertvhoy/stateport-scaffolding-bench.git
cd stateport-scaffolding-bench

# Recompute all tables, Holm-Bonferroni contrasts, and Charts 1-6 from locked Phase 2 JSONL logs
python3 scripts/analyze_phase2.py \
  --projectstate-conv results/phase2/conversation_runs.jsonl \
    results/phase2/conversation_opencode_runs.jsonl \
    results/phase2/conversation_opencode_lane2.jsonl \
    results/phase2/conversation_opencode_lane3.jsonl \
  --projectstate-coding results/phase2/coding_runs.jsonl \
  --projectstate-probes results/phase2/probe_runs.jsonl \
  --studystate-conv results/phase2/conversation_studystate_runs.jsonl \
    results/phase2/conversation_studystate_ec4f_runs.jsonl \
    results/phase2/conversation_studystate_opencode_runs.jsonl \
    results/phase2/conversation_studystate_opencode_part1.jsonl \
  --studystate-coding results/phase2/coding_studystate_runs.jsonl \
  --studystate-probes results/phase2/probe_studystate_runs.jsonl \
  --rattle-controls results/phase2/rattle_negative_controls.json \
  --out-dir results/phase2/analysis

# Recompute the 10 Developer Gut Feelings verdicts and scorecard (English)
python3 scripts/gut_feelings_report.py \
  --phase2-dir results/phase2 \
  --rattle-controls results/phase2/rattle_negative_controls.json \
  --lang en \
  --out-dir results/phase2/gut_feelings
```

## Provenance and citation

Van Hoyweghen, Lennert (2026). *StatePort Empirical Benchmark: Scaffolding, State Compilation, and Layer 8.5 Verification* (Version 1.0, 25 December 2026). StatePort Papers. https://lennertvhoy.github.io/StatePort-Site/papers/stateport-empirical-benchmark-v1.0.html

A companion Dutch practitioner essay with copy-paste bare-vs-harness diagnostic prompts is published separately at https://lennertvhoy.github.io/harness-benchmark/ `[NL]`.
