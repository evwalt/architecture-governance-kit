# architecture-governance-kit

Enterprise architecture and governance artifacts for four real systems I built: a reference architecture with C4, data flow, entity relationship, and process diagrams; a technology standards catalog with an encryption standard and a desktop and mobile computing standard; a service catalog and a future-state roadmap; an Architecture Review Board charter, checklist, and three completed reviews; architecture decision records; a TOGAF ADM, FEAF, and Zachman mapping; an ITIL 4 change enablement flow; and SDLC gates measured against the systems' actual repos.

The point is to show architecture governance applied to working code, not to templates. Every diagram, standard, and review cites the files it came from, and a script checks that those files exist.

| System | What it is | Repo |
|---|---|---|
| vuln-triage-lab | Vulnerability management pipeline (Trivy, Nmap, SQLite, CISA KEV) | [evwalt/vuln-triage-lab](https://github.com/evwalt/vuln-triage-lab) |
| Licensing Workflow API | ASP.NET Core workflow API with OIDC, T-SQL, and Azure Bicep | [evwalt/licensing-workflow-api](https://github.com/evwalt/licensing-workflow-api) |
| MCP Guardrail Gateway | Security controls on an LLM agent's tool calls | [evwalt/mcp-guardrail-gateway](https://github.com/evwalt/mcp-guardrail-gateway) |
| aws-platform-baseline | Terraform security and operations baseline for one AWS account (not deployed) | [evwalt/aws-platform-baseline](https://github.com/evwalt/aws-platform-baseline) |

## Contents

| Path | What it holds |
|---|---|
| [architecture/reference-architecture.md](architecture/reference-architecture.md) | Principles, layer table (business requirement to infrastructure), portfolio context, data classification, component inventory |
| [architecture/](architecture/) | One page per system: C4 container (and component where useful), data flow with trust boundaries, ERD from the real schema, process flows |
| [standards/technology-standards.md](standards/technology-standards.md) | 25 standards, each Approved, Contain, or Retire, with rationale, systems, and evidence files; known deviations |
| [standards/encryption-standard.md](standards/encryption-standard.md) | STD-24: AES-128 or stronger at rest, TLS 1.2 or later in transit, FIPS 140 where required, key management and rotation, as eight checkable requirements |
| [standards/desktop-and-mobile-computing.md](standards/desktop-and-mobile-computing.md) | Vendor-neutral baseline for desktops, laptops, and mobile devices, with an 11-item purchase-support checklist |
| [architecture/service-catalog.md](architecture/service-catalog.md) | Service-Oriented Architecture view: 11 services with owner role, interface, data class, and dependencies |
| [architecture/roadmap.md](architecture/roadmap.md) | One-page future state: current state, target state, 10 transition steps in three waves, no dollar figures |
| [standards/technology-request-form.md](standards/technology-request-form.md) | Intake form for a new technology or significant change |
| [governance/arb-charter.md](governance/arb-charter.md) | ARB scope, roles, quorum, process, decision types, communication, measures |
| [governance/arb-review-checklist.md](governance/arb-review-checklist.md) | Security, data classification, interoperability, cost, supportability, accessibility |
| [governance/reviews/](governance/reviews/) | ARB-2026-001 (approved as proposed), ARB-2026-002 (approved with conditions), and ARB-2026-003 (encryption conformance of aws-platform-baseline: approved with conditions, one exception with expiry) |
| [governance/sdlc-governance.md](governance/sdlc-governance.md) | Gates G1 to G8 tied to standards and to the real CI, with conformance results |
| [governance/itil-change-enablement.md](governance/itil-change-enablement.md) | Standard, normal, and emergency changes, and how they meet the ARB |
| [adr/](adr/) | Six ADRs: three from my professional work (generic, no client names) and three from the repos |
| [frameworks/togaf-adm-mapping.md](frameworks/togaf-adm-mapping.md) | Each artifact placed in a TOGAF ADM phase, a FEAF reference model, and a Zachman cell |

## Design decisions

- **Real systems only.** Diagrams come from the code: the ERDs from `vtl/store.py`, the EF Core model, and the gateway's seed schema; the process flows from the transition table, the prioritizer, and the CI workflows.
- **Standards point at evidence.** Each catalog entry names files in the systems' repos. A standard with no system using it does not go in.
- **Statuses that force a decision.** Contain and Retire exist so a standard can limit or end a technology instead of only approving it. Every deviation gets a recorded decision.
- **Gates a machine can check.** The SDLC standards are written as gates that `scripts/conformance.py` verifies from repo files, so conformance is measured instead of asserted.
- **Reviews that can say no.** The ARB reviews reach different decisions for stated reasons: one changes no trust boundary and passes as proposed; one widens network exposure for Confidential data and gets five conditions; the encryption review finds every store encrypted but 4 of 8 requirements unmet, and ends with three conditions and a dated exception.
- **Mermaid for every diagram.** Diagrams live as text next to the documents, review in a pull request like code, and render on GitHub.

## Use it

```sh
python3 scripts/check.py                     # renders every Mermaid block, checks ADRs, reviews, catalog, links
python3 scripts/check.py --skip-mermaid      # structure checks only, no Node needed
REPOS_ROOT=~/dev python3 scripts/conformance.py   # SDLC gate conformance of the three application repos
```

`check.py` renders each diagram with the official Mermaid CLI (`npx -y @mermaid-js/mermaid-cli@11.4.2`, which downloads a headless browser on first run) and fails on any syntax error. With the system repos checked out next to this one (or `REPOS_ROOT` set), it also confirms every evidence file in the catalog exists.

To propose a change, copy the [technology request form](standards/technology-request-form.md) into `governance/reviews/` and review it against the checklist.

## Verified results

Run on 2026-11-29 on macOS 13.7 (x86_64), Python 3.13.7, Node 24, with the three repos checked out under `~/dev`. The encryption review (ARB-2026-003) was added 2026-12-02 and is a static read of code.

- `scripts/check.py`: all 18 Mermaid blocks render (a deliberately broken block fails, as expected); 6 ADRs, 2 ARB reviews, 23 catalog entries with 28 evidence files, and 54 relative links pass.
- `scripts/conformance.py`: the three systems pass 6 of 12 required SDLC gates (50%), with 6 violations. 4 of the 6 are on the internet-facing system; the system built with security CI from the start misses only its lock file.
- ARB-2026-003 checked aws-platform-baseline against eight encryption requirements: 3 conform, 4 do not, 1 is not verified, with 6 findings. All 8 data stores are encrypted; the gaps are an AWS-managed volume key, an SNS topic with no TLS-only deny, no TLS minimum on bucket policies, 7-day key deletion windows, no FIPS assessment, and no detective rule for two stores. The same read of the Azure Bicep gave 3 of 8.
- Reviewing the Licensing Workflow API's Bicep for ARB-2026-002 found two network exposures not caught by its tests: the App Service hostname bypasses API Management's rate limit, and the SQL firewall rule admits any Azure-hosted address.

## Not built

- Not an official TOGAF deliverable set, and not produced under any EA certification. It applies the frameworks' concepts to small systems.
- No real ARB: one person filled every role in all three reviews, and ARB-2026-001's export is approved but not implemented.
- ARB-2026-003 is a static review: aws-platform-baseline is not deployed, so no encryption control was measured on a running account. FIPS 140 validation was not assessed, and `scripts/conformance.py` has no encryption gate yet.
- The service catalog is a table, not a registry tool, and the roadmap has no cost, schedule, or business owner behind it.
- The desktop and mobile standard has no device inventory, management tool, or support desk behind it; its only evidence is a generic description of a past project.
- No CMDB, service catalog, or ITSM tool; the change schedule is git history.
- Conformance reads repo files. It does not check GitHub settings, such as branch protection or environment reviewers.
