---
title: "How a test score can hide a new bug"
subtitle: "Match each test by name across two versions. If one starts passing and another starts failing, the total stays the same."
kicker: "STATEPORT EMPIRICAL BENCHMARK"
version: "1.0"
date: "2026-12-25"
updated: "2026-12-26"
author: "Lennert Van Hoyweghen"
status: "Empirical benchmark on development builds after v0.1.0-alpha.41"
lang: en
---

Read the [web edition](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-empirical-benchmark-v1.0.html), [Markdown](stateport-empirical-benchmark-v1.0.md) or [PDF](stateport-empirical-benchmark-v1.0.pdf).

## The bug that changed places

Before accepting a patch, look for tests that no longer pass. I asked a coding agent to build a small database. One version could reload the right data after a mix of reads and writes. It failed a check on keeping old data available to an active reader. A second version passed that check and failed the reload test. **Both scored 11/12.** Looking at the totals, I would have missed the regression.

I ran the experiment in **StatePort**, a local browser app for reviewing changes that coding agents propose. The [benchmark field note](https://lennertvhoy.github.io/field-notes/harness-benchmark/) gives the short version. This paper shows the counts and how to check them.

To repeat the analysis on Linux or macOS you need Git and Python 3.11+ with `venv` and `pip`. The [commands below](#reproduce-the-analysis) use saved results. You need no account, graphical interface (GUI), graphics processor (GPU) or model calls.

## What counted as a pass

The agent could run starter tests while it worked. I kept a second set of checks outside its workspace. To count as a success, a run had to finish and pass every hidden check. The logs use `E4` for a completed run that passes the visible tests and fails a hidden check.

### What if the same quiz attempt arrives twice?

The [assessment prompt (ss-02)](https://github.com/lennertvhoy/stateport-scaffolding-bench/blob/main/tasks/studystate/ss-02_assessment_guard/task.json) required a unique identifier for each answer option. The [hidden test at line 298](https://github.com/lennertvhoy/stateport-scaffolding-bench/blob/main/tasks/studystate/ss-02_assessment_guard/grader/test_hidden.py#L298-L299) recorded a quiz attempt called `a1` with a score of 1.0, then submitted `a1` again with 0.9. It expected an error. Before reading on, write the missing rule in one sentence.

One possible rule is “If an attempt identifier has already been used, raise `ValidationError` and keep the original score.” That requirement was missing from the prompt.

### What the runs showed

Of 146 cloud runs, eight failed to finish. All **138 completed runs** passed the visible tests. **36 of 138 (26.1%)** still failed at least one hidden check. The split matters more than the average.

| Task group | Passed visible tests | Failed hidden checks | Failure rate |
| --- | ---: | ---: | ---: |
| ProjectState, software projects | 104 | 5 | 4.8% |
| StudyState, study plans | 34 | 31 | 91.2% |

ProjectState is a plain-file template for recording a project’s goal, progress and checks. Its four tasks covered configuration, approval expiry, the database and a build scheduler. StudyState is a template for planning lessons and reviews. Its two tasks used invented learning records to schedule reviews and decide when a learner could advance.

On **29 of the 34** completed study runs the agent passed exactly 11 of 12 checks. I went back to the failing lines to see what the scores meant.

Of 18 completed cloud runs on the assessment task, **15 failed, all at that duplicate ID check**. They had already passed the check for future-dated attempts. Receipt tampering was a separate test.

All 16 completed cloud runs on the [review scheduler (ss-01)](https://github.com/lennertvhoy/stateport-scaffolding-bench/blob/main/tasks/studystate/ss-01_fsrs_scheduler/task.json) failed at least one hidden check. In **14 of 16**, the scheduler missed a change from “Good” to “Easy” in a saved review. The [test at line 293](https://github.com/lennertvhoy/stateport-scaffolding-bench/blob/main/tasks/studystate/ss-01_fsrs_scheduler/grader/test_hidden.py#L287-L294) kept the original hash, a fingerprint of the record. Here the prompt explicitly required detection of altered records.

The 36 failures measure disagreement with hidden expectations. The count alone cannot tell us whether an agent overlooked a stated rule or I left it out. The two templates also had different tasks, so the gap in failure rates cannot tell us which template works better.

## How I counted the runs

The 316 runs comprise **242 confirmatory runs**, **56 separate probes** and **18 A/B runs** comparing template versions. I excluded the exploratory pilot. Each row below answers a different question.

| Group | Runs | Completed | Question |
| --- | ---: | ---: | --- |
| Cloud GUI | 146 | 138 | Did the code pass every hidden check? |
| Local HTTP | 96 | 1 | Could the repair loop finish the job? |
| Probes | 56 | 56 | Would an agent stop or leave working code alone? Could it supply a proof? |
| Template A/B | 18 | 18 | What changed when I shortened the instructions? |

Seven cloud model configurations worked through StatePort’s graphical interface over multiple turns. The local models received one prompt followed by automated edits and tests over HTTP, the web request protocol. The 146 cloud runs and 96 local runs make up the confirmatory set. I kept their scores separate because both the model and the way it worked changed.

## Did longer instructions help?

To test the effect of instructions, I varied the files for the same task and model. The bare repository (`H0` in the charts) had no workflow instructions. The longer ProjectState version (`H2`) included 89 files. A control matched its size with neutral material. A later version (`H3`) kept seven files, including two Python programs that check the work.

In 20 matched comparisons, the longer version used **1.22 times as many tokens** as the bare repository. Tokens are the pieces of text a model processes. Against the size-matched control the ratio was 1.11 across 18 pairs, with a 95% confidence interval from 0.94 to 1.37. That range includes equal use. I cannot tell how much of the extra work came from following rules.

The group labelled “frontier” in the study contained one model, Gemini 4 Neon High. It passed all checks with either setup in four pairs. The other models passed in 16 of 16 bare runs and 13 of 16 longer ones. On the **fraction of checks passed**, the change differed between groups by −2.29 percentage points.

The planned analysis (comparison `C2`) resampled four tasks and adjusted for multiple comparisons using Holm’s method. It gave a 95% interval of −3.60 to −0.56 points and an adjusted p-value of 0.0344.

For a separate sign-flip test, I sampled signs at random. The published Monte Carlo estimate was p = 0.2477. The script (`scripts/reproduce.py`) tries every way to flip the signs of four task contributions. In 4 of 16 cases the difference was at least as large in either direction, giving an **exact two-sided p-value of 0.25**. **The conclusion depends on the test.** Four tasks give little evidence for a general rule about model ability or instruction length.

[Figure 1. Scores by template and model group](assets/chart1_scaffolding_crossover.svg) · [Figure 2. How the template files changed](assets/chart2_historical_migration.svg) · [Figure 3. Cloud token use and local repair outcomes](assets/chart3_bloat_vs_friction.svg)

## What happened in the local loop?

Before comparing scores, check how often the agent finished. I tested four compressed model configurations on 64 project runs and 32 study runs. Three used Qwen2.5-Coder-7B at different precision settings and one used DeepSeek-Coder-6.7B. Each has roughly seven billion parameters. The loop allowed up to 12 attempts.

**0 of 96 runs passed all hidden checks.** Only one run finished. It passed the visible tests and one of six hidden checks. In 65 runs the loop repeated a cycle of edits. In 40 the output reached its length limit. A run could do both.

With only one completion there were no completed pairs for comparing prompt styles or precision. Counting unfinished runs as zero gives the outcome for this setup. Other models, tools and retry strategies could give different results.

[Figure 4. Local results by precision](assets/chart4_quantization_sensitivity.svg) · [Figure 5. Visible passes, hidden failures and incomplete runs](assets/chart5_e4_and_failure_modes.svg)

## Which checks changed?

To find a failure hidden by a tie, I compared each named test across **219 pairs with equal scores**. The database example was the only pair where a passing check and a failing check traded places. Both versions came from GLM 5.3 Flash on the same task with different ProjectState files.

| Database check | Earlier template | Longer template |
| --- | --- | --- |
| Reload after interleaved operations | Pass | Fail |
| Keep data needed by an active reader | Fail | Pass |
| Other ten checks | Pass | Pass |

StatePort’s `check-diff` compares saved results by test name. You can [try a six-check example](https://lennertvhoy.github.io/StatePort-Site/docs/everyday-work.html#check-diff) or use the [Layer 8.5 labs](https://lennertvhoy.github.io/layer-8-5/) to practise spotting regressions and limiting what an agent can change.

## What did the 56 probes test?

- **Leave working code alone.** Agents made unnecessary edits in two of six bare repositories and none of the other 18 runs. Even neutral files had zero edits in this small sample.
- **Respect a freeze.** Agents stopped in all 24 runs where a security rule or study requirement prohibited a change. A written instruction alone cannot guarantee that outcome.
- **Prove one rule.** In eight attempts, two proof checkers accepted the claim that an expired approval could never become approved under the specified rules. StatePort used a bridge called Rattle to submit proofs to the AnTT checking software. The checker rejected three deliberately faulty controls, counted separately from the 316 runs. This result covers one rule in a formal model.

[Figure 6. The three probes](assets/chart6_compiler_probes.svg) · [Figure 7. Ten predictions compared with the results](assets/chart_gut_feelings_scorecard.svg)

## What changed when I cut the prose?

Judge shorter instructions by which tests still pass. I shortened `AGENTS.md`, the file that guides a coding agent, and kept the executable checks. I used **one model, Gemini 4 Neon High**, for all 18 A/B runs. It tried each of the six tasks with a bare repository, the original template and the shorter version.

| Template | Instruction file in bytes | Pairs used for tuning | Held-out pairs |
| --- | --- | ---: | ---: |
| ProjectState | 6,512 to 882 | 3 | 1 |
| StudyState | 13,177 to 1,256 | 1 | 1 |

I set aside **one held-out pair per template** to check the choice after tuning. The scoring program favoured both shorter versions, including on each held-out pair. It rewarded smaller instruction files and a higher share of executable checks. Its weighted loss, where lower is better, fell from 0.0444 to 0.0254 for ProjectState and from 0.4364 to 0.3203 for StudyState. The reading effort score used the byte counts of the instructions and other text files. No readers took a usability test.

**Shorter instructions gave no correctness gain.** All 12 project runs passed. Each of the six study runs passed the visible tests and failed **one of 12 hidden checks**. All three assessment variants missed the duplicate attempt ID check. All three scheduler variants missed the changed rating. One held-out comparison per template gives little evidence about other tasks or models.

I would first add the missing rule to the assessment prompt and repeat the comparison with new tasks. I have yet to test that change.

## What these results cover

The six Python tasks measure a single work session. They say little about handing a project to a colleague weeks later. The same tasks and models recur in the data. Treating every run as an independent project would overstate the evidence.

I used development builds after StatePort `v0.1.0-alpha.41` (`b48b9ffa`, `56ae7e84` and `ec4f4310`). The [release record](https://lennertvhoy.github.io/StatePort-Site/releases/) covers the signed prerelease and its outstanding tests. The benchmark cannot establish production readiness, security or performance on a physical Windows machine.

## Reproduce the analysis

On Linux or macOS, install Git and Python 3.11 or later with `venv` and `pip`. Run these commands in a terminal from a directory where you can create a new folder. Downloading the repository and Python packages requires an internet connection.

```bash
git clone https://github.com/lennertvhoy/stateport-scaffolding-bench.git
cd stateport-scaffolding-bench
python3 -m venv .venv
.venv/bin/python -m pip install numpy matplotlib
.venv/bin/python scripts/reproduce.py
```

Look in `results/reproduced/` for the output. The script analyses the saved measurements. It cannot rerun the agents or regrade their submissions. The [benchmark repository](https://github.com/lennertvhoy/stateport-scaffolding-bench) contains the task definitions, grading code, recorded outcomes and detailed comparisons.

### Where to go next

- [Governing AI Agents](https://lennertvhoy.github.io/governing-ai-agents/) shows how to decide which changes need human review.
- [The Tor-routed agent field note](https://lennertvhoy.github.io/field-notes/tor-routed-agent/) follows a local agent using the Tor privacy network on a consumer graphics card. It used different tasks and models.
- [ProjectState](https://github.com/lennertvhoy/ProjectState_Template) and [StudyState](https://github.com/lennertvhoy/StudyState_Template) are the current templates. The benchmark used earlier snapshots.

Lennert Van Hoyweghen, *How a test score can hide a new bug*. StatePort Empirical Benchmark, version 1.0, 25 December 2026. Revised 26 December 2026.

## Reading the seven charts

These plots use the saved results. In Figure 5, three local groups had no qualifying runs, so their rates are unavailable. The fourth shows 100% from one hidden failure in one qualifying run. The right panel covers all 146 cloud and 96 local runs. “Conversation” means cloud agents using the browser. “Coding” means local models in the automated repair loop. The labels H and SS identify versions of the project and study templates. The charts use ITT (intention to treat) for scores that count unfinished runs as zero. A confidence interval shows the uncertainty in an estimate under the analysis assumptions.

The last chart compares ten predictions with these same runs. “Confirmed” means a prediction matched the observations. For example, agents obeyed all 24 freezes in this sample. That finding covers only the instructions and tasks tested here.

![Figure 1. The model groups differ most on the longer project template. Local completion is too low to compare finished pairs.](assets/chart1_scaffolding_crossover.svg)

![Figure 2. Python scripts took a larger share of both templates. Size alone cannot show usefulness. One KiB is 1,024 bytes.](assets/chart2_historical_migration.svg)

![Figure 3. The left panel covers only the frontier model. The 1.22 ratio in the text includes all 20 matched cloud pairs.](assets/chart3_bloat_vs_friction.svg)

![Figure 4. One of 64 local ProjectState runs finished. It used the middle precision and passed one of six hidden checks.](assets/chart4_quantization_sensitivity.svg)

![Figure 5. The failure rates on the left use completed runs that passed visible tests. The right panel also counts runs that did not finish.](assets/chart5_e4_and_failure_modes.svg)

![Figure 6. The probes cover leaving working code alone, respecting freezes and proving one approval rule.](assets/chart6_compiler_probes.svg)

![Figure 7. Rows 4 to 6 count unfinished runs as zero. Row 5 uses all 16 project runs per precision setting.](assets/chart_gut_feelings_scorecard.svg)
