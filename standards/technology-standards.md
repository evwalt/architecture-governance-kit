# Technology standards catalog

Every technology the four systems use, with a status, the reason for it, and where it appears. A new technology enters this catalog only through a [technology request](technology-request-form.md) and an ARB review.

## Statuses

- **Approved:** use it for new work without a review.
- **Contain:** allowed only within the stated limit. New use outside that limit needs an ARB review. Existing use stays until a planned change replaces it.
- **Retire:** do not use for new work. Existing use gets a removal plan with a date.

The Evidence column names a file in each system's repo (`repo:path`). `scripts/check.py` fails if a system is not one of the three, or, when the repos are checked out next to this one, if an evidence file does not exist.

## Catalog

| ID | Technology | Category | Status | Rationale | Systems | Evidence |
|---|---|---|---|---|---|---|
| STD-01 | Python 3.12 or later | Language | Approved | Supported runtime with the typing and `tomllib` features the tools use | vuln-triage-lab, mcp-guardrail-gateway | vuln-triage-lab:vtl/__main__.py, mcp-guardrail-gateway:pyproject.toml |
| STD-02 | OpenAPI document for every REST API | Integration | Approved | Consumers and reviewers work from one machine-readable contract | licensing-workflow-api | licensing-workflow-api:src/LicensingWorkflow.Api/Program.cs |
| STD-03 | C# on .NET 10 with ASP.NET Core and EF Core | Language and API framework | Approved | Built-in JwtBearer validation, policies, health checks, and LINQ that runs as SQL | licensing-workflow-api | licensing-workflow-api:src/LicensingWorkflow.Api/LicensingWorkflow.Api.csproj |
| STD-04 | Python 3.9 and older | Language | Retire | Past upstream end of life; the lab's 3.9 image is the "before" state it remediates | vuln-triage-lab | vuln-triage-lab:targets/inventory.toml |
| STD-05 | SQL Server or Azure SQL Database | Database | Approved | Multi-user production data with transactions, T-SQL procedures, and Entra-only auth | licensing-workflow-api | licensing-workflow-api:src/LicensingWorkflow.Api/Data/SqlServer/usp_RecordTransition.sql |
| STD-06 | SQLite | Database | Contain | Single-user tools, local development, and tests only; no concurrent writers or network access control | vuln-triage-lab, licensing-workflow-api, mcp-guardrail-gateway | vuln-triage-lab:vtl/store.py, licensing-workflow-api:src/LicensingWorkflow.Api/Data/AppDbContext.cs, mcp-guardrail-gateway:src/db/seed.py |
| STD-07 | Third-party CI actions pinned to a commit SHA | CI/CD supply chain | Approved | A tag can be moved to new code; a SHA cannot | mcp-guardrail-gateway | mcp-guardrail-gateway:.github/workflows/security-ci.yml |
| STD-08 | HS256 shared-secret JWT | Authentication | Contain | Acceptable for one service that both issues and checks the token; user-facing auth uses STD-09 | mcp-guardrail-gateway | mcp-guardrail-gateway:src/security/middleware.py |
| STD-09 | OpenID Connect bearer tokens | Authentication | Approved | Provider-neutral; issuer, audience, lifetime, and signature checked on every request | licensing-workflow-api | licensing-workflow-api:src/LicensingWorkflow.Api/Program.cs |
| STD-10 | Managed identity with Key Vault references | Secrets | Approved | No stored passwords; secrets resolved at startup by the platform | licensing-workflow-api | licensing-workflow-api:infra/main.bicep |
| STD-11 | Bicep for Azure infrastructure | Infrastructure as code | Approved | Reviewable, compiled in CI, one file per environment | licensing-workflow-api | licensing-workflow-api:infra/main.bicep |
| STD-12 | API gateway with a rate limit in front of public APIs | Integration | Approved | Throttling and subscription keys outside the application code | licensing-workflow-api | licensing-workflow-api:infra/main.bicep |
| STD-13 | GitHub Actions CI with tests as a merge gate | CI/CD | Approved | Every change runs the same checks before it merges | licensing-workflow-api, mcp-guardrail-gateway | licensing-workflow-api:.github/workflows/ci.yml, mcp-guardrail-gateway:.github/workflows/security-ci.yml |
| STD-14 | Trivy for image and dependency scanning | Security tooling | Approved | One scanner for OS packages, language libraries, and image config, without a Docker daemon | vuln-triage-lab | vuln-triage-lab:vtl/trivy.py |
| STD-15 | Nmap connect scans on approved ranges only | Security tooling | Approved | Service and version detection without root; scope fixed in the inventory | vuln-triage-lab | vuln-triage-lab:vtl/portscan.py |
| STD-16 | SAST, SCA, and secret scanning in CI (Semgrep, pip-audit, Gitleaks) | Security tooling | Approved | Required for internet-facing systems (see SDLC governance) | mcp-guardrail-gateway | mcp-guardrail-gateway:.github/workflows/security-ci.yml |
| STD-17 | Model Context Protocol for agent tool access | Integration | Contain | Only behind a policy gateway that enforces identity and egress rules in code | mcp-guardrail-gateway | mcp-guardrail-gateway:src/mcp_server/server.py |
| STD-18 | LLM APIs with schema-constrained output and local validation | AI | Approved | Output is a draft; shape enforced by the API and validated again before storage | vuln-triage-lab | vuln-triage-lab:vtl/triage.py |
| STD-19 | Health check endpoint that tests dependencies | Operations | Approved | The platform can restart or stop routing to an instance that cannot reach its database | licensing-workflow-api | licensing-workflow-api:src/LicensingWorkflow.Api/Program.cs |
| STD-20 | Debian 12 (bookworm) base images | Platform | Approved | Moving to it closed every P1 finding in the lab's remediation run | vuln-triage-lab | vuln-triage-lab:targets/inventory.toml |
| STD-21 | Debian 11 (bullseye) base images | Platform | Retire | Both bullseye images carried the CISA KEV glibc flaw (CVE-2023-4911) in the lab's before scan | vuln-triage-lab | vuln-triage-lab:targets/inventory.toml |
| STD-22 | Mutable container image tags in CI (for example `:latest`) | CI/CD supply chain | Contain | A scanner image can change between runs; pin a digest when results must be reproducible | mcp-guardrail-gateway | mcp-guardrail-gateway:.github/workflows/security-ci.yml |
| STD-23 | Dependency version ranges without a lockfile | Dependency management | Contain | Builds are not reproducible and a vulnerable release can arrive silently; pin or lock for deployed systems | vuln-triage-lab, mcp-guardrail-gateway | vuln-triage-lab:requirements.txt, mcp-guardrail-gateway:pyproject.toml |
| STD-24 | Encryption: AES-128 or stronger at rest, TLS 1.2 or later in transit, customer-managed keys with rotation for Confidential and Restricted data ([full standard](encryption-standard.md)) | Security | Approved | One minimum for every store and endpoint, checkable from infrastructure code | aws-platform-baseline, licensing-workflow-api | aws-platform-baseline:logging.tf, aws-platform-baseline:resilience.tf, licensing-workflow-api:infra/main.bicep |
| STD-25 | Provider-managed default encryption keys (for example the AWS-managed EBS key) | Security | Contain | Acceptable for Internal data only; Confidential and Restricted data need a customer-managed key (ENC-4) | aws-platform-baseline | aws-platform-baseline:compute.tf |
| STD-26 | Open source licenses: permissive and weak copyleft allowed, no strong copyleft at runtime, every unknown license reviewed ([full standard](open-source-license-standard.md)) | Legal and supply chain | Approved | Each dependency's license is read from package metadata and checked against the policy, not assumed | licensing-workflow-api, mcp-guardrail-gateway, vuln-triage-lab | licensing-workflow-api:src/LicensingWorkflow.Api/LicensingWorkflow.Api.csproj, mcp-guardrail-gateway:pyproject.toml, vuln-triage-lab:requirements.txt |

## Known deviations

Found by applying the catalog and the [SDLC gates](../governance/sdlc-governance.md) to the real repos with `scripts/conformance.py` (run 2026-11-29), plus the encryption findings from [ARB-2026-003](../governance/reviews/ARB-2026-003-encryption-conformance.md) (2026-12-02), which are listed after the table. Each has an owner decision instead of a silent pass. Together they are the 6 required-gate violations in the conformance table.

| System | Deviation | Gate or standard | Decision |
|---|---|---|---|
| licensing-workflow-api | No dependency, static, or secret scan in CI | G3, G4, G5 (STD-16) | Add before the first deploy (condition 3 in ARB-2026-002) |
| licensing-workflow-api | CI actions referenced by tag (`actions/checkout@v4`, `azure/login@v2`) | G6 (STD-07) | Pin before the first deploy (condition 4 in ARB-2026-002) |
| vuln-triage-lab | `requirements.txt` uses version ranges | G7 (STD-23) | Accept for now (local lab); pin before any shared deployment |
| mcp-guardrail-gateway | Version ranges in `pyproject.toml` | G7 (STD-23) | Accept: demo project; add a lock file if it is ever deployed |

Not counted as violations, but recorded: vuln-triage-lab has no CI at all (not required for a local tool, and the first thing to add if it is shared), and mcp-guardrail-gateway runs `semgrep/semgrep:latest` in CI (STD-22).

Encryption deviations from ARB-2026-003 (not part of the 6 SDLC violations above):

| System | Deviation | Standard | Decision |
|---|---|---|---|
| aws-platform-baseline | Root volume uses the AWS-managed EBS key, not a customer-managed key | STD-24 (ENC-4), STD-25 | Condition 1: set `kms_key_id` before deploy |
| aws-platform-baseline | No FIPS endpoints or FIPS requirement recorded | STD-24 (ENC-3) | Exception, expires 2027-03-31 |
