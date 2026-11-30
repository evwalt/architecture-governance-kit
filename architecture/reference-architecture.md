# Reference architecture

This is the reference architecture for three systems I built: vuln-triage-lab, Licensing Workflow API, and MCP Guardrail Gateway. It names the principles they follow, the layers they occupy, the data classes they handle, and the standard each component is held to. Each system has its own page with diagrams.

| System | Purpose | Page |
|---|---|---|
| vuln-triage-lab | Scan images, dependencies, and ports, rank findings by real risk, track remediation | [vuln-triage-lab.md](vuln-triage-lab.md) |
| Licensing Workflow API | License or permit application workflow with OIDC auth, audit history, and Azure IaC | [licensing-workflow-api.md](licensing-workflow-api.md) |
| MCP Guardrail Gateway | Deterministic security controls on an LLM agent's tool calls | [mcp-guardrail-gateway.md](mcp-guardrail-gateway.md) |

## Architecture principles

Each principle has a short rationale and the place it shows up in the systems. A proposal that breaks a principle needs an ADR or an ARB exception.

1. **Enforce rules in code at one choke point.** A rule that lives in a prompt, a wiki, or a reviewer's memory drifts. Examples: `SecureGateway.call` in the gateway, `StatusTransitions` in the API, `prioritize()` in the lab.
2. **Keep data where its classification allows.** Restricted data never leaves the boundary its owner trusts. Example: the gateway redacts secrets and personal data from tool output before it reaches the model.
3. **No stored passwords; least-privilege identities.** Services authenticate with managed identities or federated tokens. Example: the API's Bicep uses a managed identity for Key Vault and SQL, and the deploy workflow uses GitHub OIDC.
4. **Every change passes an automated gate before it merges.** Tests, and for internet-facing systems, dependency, static, and secret scans. See [SDLC governance](../governance/sdlc-governance.md).
5. **Prefer open, standard interfaces.** REST with an OpenAPI document, OpenID Connect, SQL, JSON, CSV, and MCP. A proprietary format needs a reason in the review.
6. **AI output is a draft until a person or a validator accepts it.** Model output is schema-constrained and validated before it is stored, and never becomes an automatic decision. Example: vuln-triage-lab's triage drafts.
7. **Measure the outcome, not the activity.** Findings closed between runs, not tickets marked done; attacks blocked, not rules written.

## Layers

The layers follow the usual enterprise architecture split (business, data, application, technology). The table links each system's business requirement to the services, data, applications, and infrastructure that meet it.

| System | Business requirement | Service | Data | Application | Infrastructure |
|---|---|---|---|---|---|
| vuln-triage-lab | Fix the few findings that matter first, and prove they were fixed | Scan, prioritize, track, report | Findings, runs, baseline results, exceptions (SQLite) | Python CLI (`vtl`) | Trivy, Nmap, Docker Hub registry API, CISA KEV feed |
| Licensing Workflow API | Move an application from draft to decision with an audit trail | REST API, workload report | Applications, status changes (SQL Server or SQLite) | ASP.NET Core Web API | App Service, Azure SQL, Key Vault, API Management (Bicep, not deployed) |
| MCP Guardrail Gateway | Let an agent call tools without trusting the model to behave | MCP stdio server, policy middleware | Customer records (SQLite, synthetic) | Python gateway and MCP server | Local process; GitHub Actions security CI |

## Portfolio context

```mermaid
C4Context
  title Portfolio system context
  Person(analyst, "Security analyst", "Runs scans, reviews priorities and exceptions")
  Person(applicant, "Applicant", "Creates and submits license applications")
  Person(reviewer, "Reviewer", "Moves applications to a decision")
  Person(agentuser, "Agent user", "Asks an LLM agent to act on their records")
  System(vtl, "vuln-triage-lab", "Vulnerability management pipeline")
  System(lwa, "Licensing Workflow API", "Workflow API with audit history")
  System(gw, "MCP Guardrail Gateway", "Policy layer for agent tool calls")
  System_Ext(registry, "Docker Hub", "Container image registry")
  System_Ext(kev, "CISA KEV feed", "Known exploited vulnerabilities")
  System_Ext(anthropic, "Anthropic API", "Drafts triage for no-fix findings")
  System_Ext(idp, "OIDC provider", "Issues access tokens")
  Rel(analyst, vtl, "Runs")
  Rel(vtl, registry, "Pulls image layers")
  Rel(vtl, kev, "Downloads catalog")
  Rel(vtl, anthropic, "Sends no-fix findings")
  Rel(applicant, lwa, "HTTPS + bearer token")
  Rel(reviewer, lwa, "HTTPS + bearer token")
  Rel(lwa, idp, "Reads signing keys")
  Rel(agentuser, gw, "Tool calls via MCP client")
```

## Data classification

Four classes, from least to most sensitive. Every data flow diagram labels its stores and flows with one of them, and the ARB checklist asks for it on every proposal.

| Class | Meaning | Examples in these systems |
|---|---|---|
| Public | Safe to publish | CISA KEV catalog, public container images |
| Internal | Not secret, but not for publication | Vulnerability findings and asset owners, workload report counts |
| Confidential | Harm if disclosed; access limited to a role | License applications and audit history, customer records |
| Restricted | Credentials and secrets; serious harm if disclosed | Database connection strings, JWT signing secrets, API keys |

The gateway's customer table is synthetic, and the SSN in it is the publicly voided 078-05-1120, but it is modeled as Confidential because that is how the real data would be classified.

## Component inventory

Every component in the container diagrams, with the standard from the [technology standards catalog](../standards/technology-standards.md) that governs it. `scripts/check.py` fails if a standard ID here is missing from the catalog.

| System | Component | Technology | Standard |
|---|---|---|---|
| vuln-triage-lab | CLI and pipeline | Python 3.13 | STD-01 |
| vuln-triage-lab | Image and dependency scanner | Trivy | STD-14 |
| vuln-triage-lab | Port scanner | Nmap (`-sT -sV`) | STD-15 |
| vuln-triage-lab | Findings store | SQLite | STD-06 |
| vuln-triage-lab | AI triage | Anthropic Messages API, JSON schema output, Pydantic | STD-18 |
| vuln-triage-lab | Container base images (scan targets) | Debian 12 | STD-20 |
| Licensing Workflow API | Web API | ASP.NET Core on .NET 10 (C#) | STD-03 |
| Licensing Workflow API | Data access | EF Core, LINQ | STD-03 |
| Licensing Workflow API | Production database | Azure SQL / SQL Server (T-SQL) | STD-05 |
| Licensing Workflow API | Local and test database | SQLite | STD-06 |
| Licensing Workflow API | Authentication | OpenID Connect bearer tokens | STD-09 |
| Licensing Workflow API | Infrastructure as code | Bicep | STD-11 |
| Licensing Workflow API | Secrets | Key Vault reference, managed identity | STD-10 |
| Licensing Workflow API | API gateway | API Management (rate limit) | STD-12 |
| Licensing Workflow API | CI/CD | GitHub Actions | STD-13 |
| Licensing Workflow API | API description | OpenAPI document (`MapOpenApi`) | STD-02 |
| Licensing Workflow API | Health endpoint | `/health` with a database check | STD-19 |
| MCP Guardrail Gateway | Gateway and MCP server | Python 3.12, `mcp` SDK | STD-01 |
| MCP Guardrail Gateway | Tool protocol | Model Context Protocol (stdio) | STD-17 |
| MCP Guardrail Gateway | Session tokens | HS256 JWT | STD-08 |
| MCP Guardrail Gateway | Customer store | SQLite | STD-06 |
| MCP Guardrail Gateway | CI/CD and security scans | GitHub Actions, Semgrep, Gitleaks, pip-audit | STD-13 |
