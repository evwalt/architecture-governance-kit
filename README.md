# Architecture Governance Kit

Architecture Governance Kit applies enterprise architecture and governance to four systems I built. It connects standards, architecture decisions, and review outcomes to evidence in the system repositories so teams can verify how requirements are implemented.

## Overview

The kit includes a technology standards catalog with dedicated encryption, open source license, and desktop and mobile computing standards, a license inventory of every dependency, a service catalog, a case management value stream assessment, and a future-state roadmap. The governance artifacts include an Architecture Review Board (ARB) charter, a review checklist, three completed reviews, architecture decision records (ADRs), and an ITIL 4 change enablement flow. The kit maps artifacts to TOGAF ADM, FEAF, and Zachman and measures software development lifecycle (SDLC) gates against the system repositories.

## Architecture

The reference architecture describes how business requirements map to infrastructure across the portfolio. System documentation includes C4 diagrams, data flows with trust boundaries, entity-relationship diagrams (ERDs), and process flows.

| System | Description | Repository |
|---|---|---|
| vuln-triage-lab | Vulnerability management pipeline (Trivy, Nmap, SQLite, CISA KEV) | [evwalt/vuln-triage-lab](https://github.com/evwalt/vuln-triage-lab) |
| Licensing Workflow API | ASP.NET Core workflow API with OIDC, T-SQL, and Azure Bicep | [evwalt/licensing-workflow-api](https://github.com/evwalt/licensing-workflow-api) |
| MCP Guardrail Gateway | Security controls on an LLM agent's tool calls | [evwalt/mcp-guardrail-gateway](https://github.com/evwalt/mcp-guardrail-gateway) |
| aws-platform-baseline | Terraform security and operations baseline for one AWS account (105 resources planned) | [evwalt/aws-platform-baseline](https://github.com/evwalt/aws-platform-baseline) |

## Design decisions

- **Architecture derived from implementation.** The ERDs come from `vtl/store.py`, the EF Core model, and the gateway's seed schema. The process flows come from the transition table, the prioritizer, and the CI workflows.
- **Source citations.** Diagrams, standards, and reviews cite their source files. Each catalog entry cites files from the system repositories, and a script checks that those files exist. The catalog includes standards used by at least one system.
- **Explicit adoption and retirement decisions.** The Approved, Contain, and Retire statuses let the catalog approve, limit, or end use of a technology. Every deviation has a recorded decision.
- **Automated conformance checks.** `scripts/conformance.py` evaluates SDLC gates against repository files.
- **Review decisions tied to findings.** The first proposal changes no trust boundaries and was approved as proposed. The second widens network exposure for Confidential data and was approved with five conditions. The encryption review found that every store was encrypted and that 4 of 8 requirements were unmet. It resulted in three conditions and a dated exception.
- **Mermaid diagrams in version control.** Every diagram is stored as text alongside the documentation, can be reviewed in pull requests, and renders on GitHub.

## Getting started

### Prerequisites

- Python 3 for the verification scripts.
- Node.js with `npx` for rendering diagrams. The official Mermaid CLI (`npx -y @mermaid-js/mermaid-cli@11.4.2`) downloads a headless browser on the first run.
- The .NET 10 SDK for the case management probe, and populated `.venv` directories in the Python system repositories plus `dotnet restore` in licensing-workflow-api for the license inventory.
- Local system repository checkouts for evidence and conformance checks. Place them next to this repository or set `REPOS_ROOT` to their parent directory.

### Run the checks

```sh
python3 scripts/check.py                     # renders every Mermaid block, checks ADRs, reviews, catalog, links
python3 scripts/check.py --skip-mermaid      # structure checks only, no Node needed
REPOS_ROOT=~/dev python3 scripts/conformance.py   # SDLC gate conformance of the three application repos
REPOS_ROOT=~/dev python3 scripts/licenses.py      # license inventory against STD-26; --write updates the CSV
python3 -m unittest discover tests              # license classifier and scope rules
dotnet test probes/lwa-case-management           # value stream findings against the Licensing Workflow API
```

`check.py` renders each diagram with the Mermaid CLI and fails on syntax errors. When the system repositories are available locally, it also verifies that every evidence file in the standards catalog exists.

### Propose a change

Copy the [technology request form](standards/technology-request-form.md) into `governance/reviews/` and review it against the ARB checklist.

## Results

The verification run on 2026-11-29 used macOS 13.7 (x86_64), Python 3.13.7, and Node 24, with the three application repositories checked out under `~/dev`. The encryption review (ARB-2026-003) was added on 2026-12-02 and used static code inspection.

- **Documentation checks.** `scripts/check.py` rendered all 18 Mermaid blocks and correctly rejected a deliberately broken block. It also validated 6 ADRs, 2 ARB reviews, 23 catalog entries with 28 evidence files, and 54 relative links.
- **SDLC conformance.** The three systems passed 6 of 12 required SDLC gates (50%), with 6 violations. The internet-facing system accounted for 4 of the 6 violations. The system built with security CI from the start had one violation, a missing lock file.
- **Encryption conformance.** ARB-2026-003 evaluated aws-platform-baseline against eight requirements and recorded 3 conforming, 4 nonconforming, and 1 unverified. All 8 data stores were encrypted. The review recorded 6 findings, covering an AWS-managed volume key, an SNS topic missing a TLS-only deny, bucket policies without a minimum TLS version, 7-day key deletion windows, a missing FIPS assessment, and two stores without a detective rule. Applying the same static review to the Azure Bicep showed conformance with 3 of 8 requirements.
- **Network exposure.** The ARB-2026-002 review of the Licensing Workflow API's Bicep found two exposures its tests missed. The App Service hostname bypasses API Management's rate limit, and the SQL firewall rule admits any Azure-hosted address.

## Roadmap

- Add an encryption gate to `scripts/conformance.py` to check ARB-2026-003's requirements in CI alongside the other SDLC gates.
- Measure the encryption controls from ARB-2026-003 on a running account after applying aws-platform-baseline, and add FIPS 140 validation checks.
- Implement the CSV ticket export approved in ARB-2026-001.
- Move the service catalog and change schedule from tables and Git history into an ITSM or registry tool, and add cost, schedule, and owner fields to the roadmap.
- Extend conformance checks to GitHub settings such as branch protection and environment reviewers.

## Repository structure

| Path | Contents |
|---|---|
| [architecture/reference-architecture.md](architecture/reference-architecture.md) | Principles, a layer table spanning business requirements through infrastructure, portfolio context, data classification, and a component inventory |
| [architecture/](architecture/) | One page per system with C4 container diagrams, component diagrams where useful, data flows with trust boundaries, an ERD based on the schema, and process flows |
| [standards/technology-standards.md](standards/technology-standards.md) | 26 standards classified as Approved, Contain, or Retire, with rationale, applicable systems, evidence files, and known deviations |
| [standards/encryption-standard.md](standards/encryption-standard.md) | Eight verifiable requirements in STD-24 covering AES-128 or stronger at rest, TLS 1.2 or later in transit, FIPS 140 where required, and key management and rotation |
| [standards/open-source-license-standard.md](standards/open-source-license-standard.md) | STD-26: which license classes each system may depend on, at runtime and in test, and how unknown licenses are reviewed |
| [governance/license-inventory.csv](governance/license-inventory.csv) | Every direct and transitive dependency of the three application systems with its license and class, generated by `scripts/licenses.py` |
| [standards/desktop-and-mobile-computing.md](standards/desktop-and-mobile-computing.md) | Vendor-neutral baseline for desktops, laptops, and mobile devices, with an 11-item purchase-support checklist |
| [architecture/case-management/value-stream.md](architecture/case-management/value-stream.md) | Value stream assessment of the Licensing Workflow API's case flow: six findings, a target state, and a sequence, each finding pinned by a test in `probes/lwa-case-management` |
| [architecture/service-catalog.md](architecture/service-catalog.md) | Service-oriented architecture view of 11 services with owner roles, interfaces, data classes, and dependencies |
| [architecture/roadmap.md](architecture/roadmap.md) | One-page roadmap covering the current state, target state, and 10 transition steps in three waves, with costs left unspecified |
| [standards/technology-request-form.md](standards/technology-request-form.md) | Intake form for a new technology or significant change |
| [governance/arb-charter.md](governance/arb-charter.md) | ARB scope, roles, quorum, process, decision types, communication, and measures |
| [governance/arb-review-checklist.md](governance/arb-review-checklist.md) | Security, data classification, interoperability, cost, supportability, and accessibility |
| [governance/reviews/](governance/reviews/) | ARB-2026-001 (approved as proposed), ARB-2026-002 (approved with conditions), and ARB-2026-003 (aws-platform-baseline encryption conformance approved with conditions and one time-limited exception) |
| [governance/sdlc-governance.md](governance/sdlc-governance.md) | Gates G1 to G8 mapped to standards and the systems' CI workflows, with conformance results |
| [governance/itil-change-enablement.md](governance/itil-change-enablement.md) | Standard, normal, and emergency changes and how each interacts with the ARB |
| [adr/](adr/) | Six ADRs, including three generalized records from my professional work with client names omitted and three from the system repositories |
| [frameworks/togaf-adm-mapping.md](frameworks/togaf-adm-mapping.md) | Each artifact placed in a TOGAF ADM phase, a FEAF reference model, and a Zachman cell |
