# ARB-2026-002: First Azure deployment of Licensing Workflow API

- **System:** licensing-workflow-api
- **Requested by (role):** Application development lead
- **Date:** 2026-11-29
- **Decision:** **Approved with conditions**
- **Status:** conditions open; not deployed

This is a modeled review: one person filled every ARB role. The Bicep file, workflows, and findings are real and cite the lines reviewed.

## Request

Deploy the API to Azure for the first time using `infra/main.bicep` and the manual `Deploy` workflow, following `docs/azure.md`. The request moves Confidential data (license applications and their audit history) into a new hosting environment, which puts it in ARB scope.

Proposed resources: App Service on Linux (system-assigned managed identity, HTTPS only, TLS 1.2, FTPS disabled, `/health` check), Azure SQL Database serverless (`GP_S_Gen5_2`, Entra-only authentication), Key Vault (connection string as a Key Vault reference), and API Management Consumption tier (subscription key, 60 calls per minute by default).

## Checklist results

| Area | Result | Note |
|---|---|---|
| Business fit | Pass | Moves a tested API to a hosted environment; matches the reference architecture's target state |
| Security: identity and secrets | Pass | OIDC bearer validation (STD-09); managed identity to Key Vault and SQL, no stored passwords (STD-10); GitHub OIDC for deploys |
| Security: network exposure | **Condition** | The App Service default hostname is public, so callers can bypass API Management's key and rate limit. The SQL firewall rule `AllowAllWindowsAzureIps` admits any Azure-hosted address, not only this subscription |
| Security: CI scans | **Condition** | No dependency, static, or secret scan in `ci.yml` (STD-16 applies to internet-facing systems) |
| Security: supply chain | **Condition** | Actions referenced by tag (`actions/checkout@v4`, `azure/login@v2`, `azure/webapps-deploy@v3`) instead of commit SHA (STD-07) |
| Change control | **Condition** | The production approval gate exists only if required reviewers are set on the GitHub `production` environment; the workflow comment says so, but nothing enforces it |
| Data classification | Pass | Confidential data stays in one subscription, TLS 1.2 minimum in transit, Azure SQL encrypted at rest by default; audit rows written in the same transaction as each change |
| Interoperability | Pass | REST, provider-neutral OIDC, standard SQL Server; the OpenAPI document is served only in Development, so consumers need a published copy (advisory) |
| Cost | Pass | Consumption API Management and serverless SQL scale with use; App Service defaults to F1. Recurring cost to be confirmed with the Azure pricing calculator before deploy |
| Supportability | Pass with advisory | Health check and post-deploy smoke test exist; no Application Insights or log workspace is defined, so add one before real users |
| Accessibility | N/A | API only, no user interface. Any future UI follows WCAG 2.1 AA |

## Conditions

| # | Condition | Owner | Standard |
|---|---|---|---|
| 1 | Restrict App Service to API Management (access restriction on the API Management address or a private endpoint), and point the smoke test at the API Management URL | App development lead | Principle 1, checklist 2 |
| 2 | Replace `AllowAllWindowsAzureIps` with a private endpoint or VNet rule, or record an exception with Entra-only auth and TLS 1.2 as the compensating control, an approver, and an expiry | Infrastructure and operations | Checklist 2 |
| 3 | Add a dependency vulnerability scan (`dotnet list package --vulnerable`) and a secret scan to `ci.yml` as merge gates | App development lead | STD-16 |
| 4 | Pin every third-party action to a commit SHA | App development lead | STD-07 |
| 5 | Configure required reviewers on the `production` environment and record it in `docs/azure.md` | System owner | Change enablement |

Advisory, not blocking: publish the OpenAPI document with each release, and add Application Insights before onboarding users.

## Factors that decided it

The design follows the identity and secrets standards fully, which is the hardest part to retrofit. The open items are configuration, each small and verifiable, so the board approved with conditions instead of deferring. It did not approve as proposed because two of the gaps (the API Management bypass and the broad SQL firewall rule) widen network exposure for Confidential data.

## Consulted

| Role | What they checked |
|---|---|
| Security architect | Network exposure, identity, secrets, CI scans, and supply chain |
| Infrastructure and operations | SQL firewall, App Service access restrictions, monitoring, and SKUs |
| Application development lead (requester) | Workflow changes for conditions 1, 3, and 4 |
| System owner | Approval gate and acceptance of any network exception |

## Communication

- This decision record is committed with the review ID, and the catalog's Known deviations table lists conditions 3 and 4.
- Summary to the requester and system owner:

  > The Azure deployment is approved with five conditions. The design already avoids stored passwords, which is the hardest part to fix later. Before the first deploy: route all traffic through API Management, narrow the database firewall, add vulnerability and secret scans to CI, pin the CI actions, and turn on the production approval step. The board will confirm each item and then clear the deploy.
