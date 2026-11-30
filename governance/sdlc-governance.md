# SDLC governance

Standards only matter if something checks them. This page ties each SDLC standard to a gate a machine can verify, names where that gate runs in the real CI of these systems, and shows how well the systems conform today.

The approach comes from delivery work: on a team I worked on at Deloitte, every pull request needed a review and a passing build, a dependency and security scan ran in the pipeline, end-to-end tests gated merges, and production deploys needed a manual approval. The gates below apply the same idea to these four systems.

## Gates

| Gate | Standard | What passes | Required for |
|---|---|---|---|
| G1 CI | STD-13 | A CI workflow runs on every push or pull request | Internet-facing |
| G2 tests | STD-13 | The test suite runs in CI and fails the build on any failure | Internet-facing |
| G3 SCA | STD-16 | A dependency vulnerability scan runs in CI | Internet-facing |
| G4 SAST | STD-16 | A static analysis scan runs in CI | Internet-facing |
| G5 secrets | STD-16 | A secret scan runs over the history in CI | Internet-facing |
| G6 pinned actions | STD-07 | Every third-party CI action is pinned to a commit SHA | Internet-facing |
| G7 locked deps | STD-23 | Dependencies are exact pins or a lock file | All |
| G8 .env ignored | STD-10 | `.gitignore` excludes `.env` files | All |

A production deploy also needs a recorded approval (see [change enablement](itil-change-enablement.md)). Only licensing-workflow-api has a deploy workflow, and ARB-2026-002 makes its approval gate a condition.

## Where the gates run today

| System | CI file | Jobs |
|---|---|---|
| licensing-workflow-api | `.github/workflows/ci.yml` | `test-sqlite` (G2), `test-sqlserver` (G2, against a SQL Server 2022 container), `bicep` (IaC compiles) |
| licensing-workflow-api | `.github/workflows/deploy.yml` | Manual: tests, `production` environment approval, deploy with GitHub OIDC, `/health` smoke test |
| mcp-guardrail-gateway | `.github/workflows/security-ci.yml` | `test` (G2, red-team suite as a merge gate), `semgrep` (G4), `gitleaks` (G5), `pip-audit` (G3); every action SHA-pinned (G6) |
| vuln-triage-lab | none | Tests run locally with `pytest` |

## Conformance

Measured with `REPOS_ROOT=~/dev python3 scripts/conformance.py` on 2026-11-29, reading each repo's files. "pass" and "FAIL" are required gates for that system's tier; "yes" and "no" are recorded but not required.

| System | Tier | G1 CI | G2 tests | G3 SCA | G4 SAST | G5 secrets | G6 pinned actions | G7 locked deps | G8 .env ignored | Required gates failed |
|---|---|---|---|---|---|---|---|---|---|---|
| vuln-triage-lab | local | no | no | no | no | no | n/a | FAIL | pass | 1 |
| mcp-guardrail-gateway | local | yes | yes | yes | yes | yes | yes | FAIL | pass | 1 |
| licensing-workflow-api | internet | pass | pass | FAIL | FAIL | FAIL | FAIL | pass | pass | 4 |

Required gates passed: 6 of 12 (50%). Violations: 6. Every violation has a decision in the catalog's [Known deviations](../standards/technology-standards.md#known-deviations).

The internet-facing system accounts for 4 of the 6. The project built with security CI from the start (mcp-guardrail-gateway) misses only its lock file. That is the case for setting gates at intake instead of after launch.
