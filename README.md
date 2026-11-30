# architecture-governance-kit

Enterprise architecture and governance artifacts for three real systems I built: a reference architecture with C4, data flow, entity relationship, and process diagrams; a technology standards catalog; an Architecture Review Board charter, checklist, and two completed reviews; architecture decision records; a TOGAF ADM, FEAF, and Zachman mapping; an ITIL 4 change enablement flow; and SDLC gates measured against the systems' actual repos.

The point is to show architecture governance applied to working code, not to templates. Every diagram, standard, and review cites the files it came from, and a script checks that those files exist.

| System | What it is | Repo |
|---|---|---|
| vuln-triage-lab | Vulnerability management pipeline (Trivy, Nmap, SQLite, CISA KEV) | [evwalt/vuln-triage-lab](https://github.com/evwalt/vuln-triage-lab) |
| Licensing Workflow API | ASP.NET Core workflow API with OIDC, T-SQL, and Azure Bicep | [evwalt/licensing-workflow-api](https://github.com/evwalt/licensing-workflow-api) |
| MCP Guardrail Gateway | Security controls on an LLM agent's tool calls | [evwalt/mcp-guardrail-gateway](https://github.com/evwalt/mcp-guardrail-gateway) |

## Contents

| Path | What it holds |
|---|---|
| [architecture/reference-architecture.md](architecture/reference-architecture.md) | Principles, layer table (business requirement to infrastructure), portfolio context, data classification, component inventory |
| [architecture/](architecture/) | One page per system: C4 container (and component where useful), data flow with trust boundaries, ERD from the real schema, process flows |
| [standards/technology-standards.md](standards/technology-standards.md) | 23 standards, each Approved, Contain, or Retire, with rationale, systems, and evidence files; known deviations |
| [standards/technology-request-form.md](standards/technology-request-form.md) | Intake form for a new technology or significant change |
| [governance/arb-charter.md](governance/arb-charter.md) | ARB scope, roles, quorum, process, decision types, communication, measures |
| [governance/arb-review-checklist.md](governance/arb-review-checklist.md) | Security, data classification, interoperability, cost, supportability, accessibility |
| [governance/reviews/](governance/reviews/) | ARB-2026-001 (approved as proposed) and ARB-2026-002 (approved with conditions) |
| [governance/sdlc-governance.md](governance/sdlc-governance.md) | Gates G1 to G8 tied to standards and to the real CI, with conformance results |
| [governance/itil-change-enablement.md](governance/itil-change-enablement.md) | Standard, normal, and emergency changes, and how they meet the ARB |
| [adr/](adr/) | Six ADRs: three from my professional work (generic, no client names) and three from the repos |
| [frameworks/togaf-adm-mapping.md](frameworks/togaf-adm-mapping.md) | Each artifact placed in a TOGAF ADM phase, a FEAF reference model, and a Zachman cell |

## Design decisions

- **Real systems only.** Diagrams come from the code: the ERDs from `vtl/store.py`, the EF Core model, and the gateway's seed schema; the process flows from the transition table, the prioritizer, and the CI workflows.
- **Standards point at evidence.** Each catalog entry names files in the systems' repos. A standard with no system using it does not go in.
- **Statuses that force a decision.** Contain and Retire exist so a standard can limit or end a technology instead of only approving it. Every deviation gets a recorded decision.
- **Gates a machine can check.** The SDLC standards are written as gates that `scripts/conformance.py` verifies from repo files, so conformance is measured instead of asserted.
- **Reviews that can say no.** The two ARB reviews reach different decisions for stated reasons: one changes no trust boundary and passes as proposed; the other widens network exposure for Confidential data and gets five conditions.
- **Mermaid for every diagram.** Diagrams live as text next to the documents, review in a pull request like code, and render on GitHub.

## Use it

```sh
python3 scripts/check.py                     # renders every Mermaid block, checks ADRs, reviews, catalog, links
python3 scripts/check.py --skip-mermaid      # structure checks only, no Node needed
REPOS_ROOT=~/dev python3 scripts/conformance.py   # SDLC gate conformance of the three repos
```

`check.py` renders each diagram with the official Mermaid CLI (`npx -y @mermaid-js/mermaid-cli@11.4.2`, which downloads a headless browser on first run) and fails on any syntax error. With the system repos checked out next to this one (or `REPOS_ROOT` set), it also confirms every evidence file in the catalog exists.

To propose a change, copy the [technology request form](standards/technology-request-form.md) into `governance/reviews/` and review it against the checklist.

## Verified results

Run on 2026-11-29 on macOS 13.7 (x86_64), Python 3.13.7, Node 24, with the three repos checked out under `~/dev`.

- `scripts/check.py`: all 18 Mermaid blocks render (a deliberately broken block fails, as expected); 6 ADRs, 2 ARB reviews, 23 catalog entries with 28 evidence files, and 54 relative links pass.
- `scripts/conformance.py`: the three systems pass 6 of 12 required SDLC gates (50%), with 6 violations. 4 of the 6 are on the internet-facing system; the system built with security CI from the start misses only its lock file.
- Reviewing the Licensing Workflow API's Bicep for ARB-2026-002 found two network exposures not caught by its tests: the App Service hostname bypasses API Management's rate limit, and the SQL firewall rule admits any Azure-hosted address.

## Not built

- Not an official TOGAF deliverable set, and not produced under any EA certification. It applies the frameworks' concepts to small systems.
- No real ARB: one person filled every role in both reviews, and ARB-2026-001's export is approved but not implemented.
- No CMDB, service catalog, or ITSM tool; the change schedule is git history.
- Conformance reads repo files. It does not check GitHub settings, such as branch protection or environment reviewers.
