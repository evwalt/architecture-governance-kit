# Framework mapping: TOGAF ADM, FEAF, and Zachman

This page places each artifact in the kit within three enterprise architecture frameworks. It shows the framework concepts applied to real systems. It is not an official TOGAF deliverable set, and I do not hold a TOGAF, FEAF, or Zachman certification.

## TOGAF Architecture Development Method

```mermaid
flowchart LR
  P[Preliminary] --> A[A: Architecture Vision]
  A --> B[B: Business Architecture]
  B --> C[C: Information Systems Architectures]
  C --> D[D: Technology Architecture]
  D --> E[E: Opportunities and Solutions]
  E --> F[F: Migration Planning]
  F --> G[G: Implementation Governance]
  G --> H[H: Architecture Change Management]
  H --> A
  R((Requirements Management)) --- A & B & C & D & E & F & G & H
```

| ADM phase | What the phase produces | Artifact in this kit |
|---|---|---|
| Preliminary | Principles, governance framework, standards approach | [Architecture principles](../architecture/reference-architecture.md#architecture-principles), [ARB charter](../governance/arb-charter.md), catalog statuses (Approved, Contain, Retire) |
| A: Architecture Vision | Scope, stakeholders, a high-level view of the target | [Portfolio context diagram](../architecture/reference-architecture.md#portfolio-context), the business requirement column of the layer table |
| B: Business Architecture | Business processes and actors | Process flows: [license status workflow](../architecture/licensing-workflow-api.md#process-flow-application-status), [remediation cycle](../architecture/vuln-triage-lab.md#process-flow-one-remediation-cycle) |
| C: Information Systems (Data) | Data entities, data security, data dissemination | ERDs for each system, [data classification](../architecture/reference-architecture.md#data-classification), data flow diagrams with trust boundaries |
| C: Information Systems (Application) | Application portfolio and how applications communicate | C4 container and component diagrams, [component inventory](../architecture/reference-architecture.md#component-inventory) |
| D: Technology Architecture | Technology standards and platform decisions | [Technology standards catalog](../standards/technology-standards.md), the [encryption standard](../standards/encryption-standard.md), the [desktop and mobile computing standard](../standards/desktop-and-mobile-computing.md), the Bicep target state in [Licensing Workflow API](../architecture/licensing-workflow-api.md) |
| E: Opportunities and Solutions | Solution options and the choice between them | [ADRs](../adr/README.md) (alternatives considered), [ARB reviews](../governance/reviews/), the [service catalog](../architecture/service-catalog.md) |
| F: Migration Planning | Moving from current to target state | Retire entries with replacements (STD-21 Debian 11 to STD-20 Debian 12, measured in vuln-triage-lab's before and after runs); ARB-2026-002 conditions as the path to first deploy; the [future-state roadmap](../architecture/roadmap.md) sequences them in waves |
| G: Implementation Governance | Compliance assessments of what is built | [SDLC gates and conformance results](../governance/sdlc-governance.md), ARB conditions verified by the chair |
| H: Architecture Change Management | Handling change requests against the architecture | [Technology request form](../standards/technology-request-form.md), [change enablement](../governance/itil-change-enablement.md), deviation expiry dates |
| Requirements Management | Requirements tracked through every phase | Section 2 of the request form (business need and outcome measure), outcome measures in each ARB review |

## FEAF reference models

The Federal Enterprise Architecture Framework (version 2) organizes an architecture into six reference models.

| FEAF reference model | Artifact in this kit |
|---|---|
| Performance (PRM) | Outcome measures: ARB measures in the charter, conformance percentage, vuln-triage-lab's P1 and closure counts |
| Business (BRM) | Business requirement column of the layer table; process flows |
| Data (DRM) | ERDs, data classification, data flow diagrams |
| Application (ARM) | C4 container diagrams, component inventory, service catalog |
| Infrastructure (IRM) | Technology standards catalog, encryption and desktop and mobile standards, Bicep target state |
| Security (SRM) | Trust boundaries, ARB security checklist, SDLC security gates (G3 to G6) |

## Zachman Framework placement

Zachman is a classification grid, not a method: each cell asks one question (what, how, where, who, when, why) from one perspective. The table places the kit's artifacts in the cells they answer. Empty cells are real gaps.

| Perspective | What (data) | How (function) | Where (network) | Who (people) | When (time) | Why (motivation) |
|---|---|---|---|---|---|---|
| Executive (scope) | Data classes | Layer table | Portfolio context | Personas in the context diagram | | Principles |
| Business (concept) | Data classification examples | Process flows | Trust boundaries | ARB roles | Change types | Business requirement column |
| Architect (logic) | ERDs | Component diagrams | Data flow diagrams | Consulted roles in each review | Status workflow states | ADRs |
| Engineer (physical) | `vtl/store.py` schema, EF Core model | Code at each choke point | Bicep resources | OIDC roles claim | Concurrent reviewer sequence | Catalog rationale |
| Technician (detail) | T-SQL procedure and view | CI jobs | Ports and firewall rules | | Deploy approval gate | |
| Enterprise (operation) | Findings store across runs | Conformance results | | | Scan runs, before and after | Known deviations and decisions |

Not covered: the Meta Architecture Framework named in some EA postings. I have not applied it here.
