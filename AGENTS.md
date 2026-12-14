---
repo_role: downstream_project
projectstate_version: "projectstate-template-v6"
profile: core
initialized_on: 2026-09-04
last_updated: 2026-12-14
---

# StatePort Site outcome-first contract

ProjectState helps organize the public StatePort website repository. It is not the product and does not replace release verification.

## Read order

1. Read `AGENTS.md`.
2. Read `PROJECT.md` for the human-owned outcome and durable boundaries.
3. Read `STATE.yaml` for the current slice and next action.
4. Read the active slice's `evidence/<slice-id>/summary.md` when proof is needed.

## Authority

- The maintainer owns the user outcome, scope, non-goals, acceptance criteria, and release acceptance.
- Agents may update observed implementation status, documentation, evidence, blockers, risks, and the next action. They may not weaken acceptance criteria or infer human acceptance from automated evidence.
- Secrets and private signing material stay outside Git and logs.

## Workflow

1. Work on one current slice at a time.
2. Run validation before committing:
   - `python3 scripts/validate_repo.py`
   - `python3 scripts/check_site_quality.py`
   - `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s scripts -p 'test_*.py'`
   - `python3 scripts/projectstate_gate.py`
3. Update the site, checks, docs, evidence, and observed state coherently.

## Public release constraints

- Published versioned and signed release trees under `download/0.1.0-alpha.*/` are immutable. Never rewrite Alpha.2, Alpha.3, Alpha.5, Alpha.6, Alpha.7, Alpha.10, Alpha.11, Alpha.12, Alpha.13, Alpha.15, Alpha.16, or Alpha.20 through Alpha.26.
- `release-index.json` is the authority for version, target, source, artifact, image, trust, and signature identity. Public prose and the mutable installer route (`download/install.sh`) must agree with it.
- Keep implemented, locally validated, VM-measured, bare-metal verified, human accepted, independently reviewed, and qualified as distinct claims.
- Keep the static site accessible without JavaScript. Do not add analytics, tracking, third-party runtime scripts, or secrets.
- `StatePort-Source` was archived read-only on 2026-12-13 at Alpha.26; keep security vulnerability reporting pointed at `StatePort-Site` (`https://github.com/lennertvhoy/StatePort-Site/security/advisories/new`).

## Recorded journey semantics

Journey status is only `not_run`, `passed`, `failed`, or `blocked`. `scripts/projectstate_gate.py` checks recorded consistency; it does not execute journeys or authenticate human approval.
