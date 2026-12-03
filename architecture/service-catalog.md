# Service catalog

The services the four systems offer, who owns each, how another system calls it, how sensitive the data is, and what it depends on. This is the Service-Oriented Architecture view of the [reference architecture](reference-architecture.md): each system exposes a small set of services behind a published interface, and a consumer depends on the interface, not on the implementation.

Owners are roles, because one person owns all four systems. Classes are the four data classes in the reference architecture. `scripts/check.py` does not validate this page; the interface column names the file that defines each contract.

## Services

| Service | System | Owner (role) | Interface | Data class | Depends on |
|---|---|---|---|---|---|
| Application intake and status | licensing-workflow-api | Application development lead | REST, `api/applications` (create, list, get, `transitions`), OpenAPI document, OIDC bearer token (`Controllers/ApplicationsController.cs`) | Confidential | Azure SQL (`usp_RecordTransition`), OIDC provider, Key Vault |
| Workload report | licensing-workflow-api | Application development lead | REST, `GET api/reports/workload` (`Controllers/ReportsController.cs`) | Internal | Azure SQL (`vw_DecisionTimes`) |
| Health check | licensing-workflow-api | Infrastructure and operations | `GET /health`, reports database reachability (`Program.cs`) | Public | Azure SQL |
| Customer record lookup | mcp-guardrail-gateway | Security architect | MCP tool `query_customer_records`, JWT session token (`src/mcp_server/server.py`) | Confidential | SQLite store, `SecureGateway.call` policy middleware |
| External document fetch | mcp-guardrail-gateway | Security architect | MCP tool `fetch_external_doc`, egress allow-list (`src/mcp_server/server.py`) | Public in, Internal out | Policy middleware, DNS resolution check |
| Scan and prioritize | vuln-triage-lab | Security analyst lead | CLI (`vtl scan`, `triage`, `report`), results in SQLite (`vtl/__main__.py`) | Internal | Trivy, Nmap, CISA KEV feed, Anthropic API (triage drafts) |
| Findings export | vuln-triage-lab | Security analyst lead | `vtl siem` (JSON Lines file or HTTP collector with a token), `vtl servicenow` (HTTPS to an instance, basic auth from the environment), `vtl report` (Markdown) (`vtl/__main__.py`) | Internal | Findings store, ticketing system and SIEM (external) |
| Audit logging | aws-platform-baseline | Platform engineering lead | CloudTrail trail to an S3 bucket and CloudWatch Logs (`logging.tf`) | Confidential | KMS logs key, S3 |
| Security alerts | aws-platform-baseline | Platform engineering lead | SNS topic `alerts`; the Terraform defines no subscribers (`main.tf`) | Internal | CloudWatch alarms, budgets, KMS logs key |
| Configuration compliance | aws-platform-baseline | Platform engineering lead | AWS Config rules and Security Hub findings (`detect.tf`) | Internal | Config recorder, Config bucket |
| Backup and restore | aws-platform-baseline | Platform engineering lead | AWS Backup plan, DynamoDB point-in-time restore, `scripts/restore_test.sh` (`resilience.tf`) | Confidential | KMS backup key, DynamoDB |

## Dependencies between services

Few services call each other, which is the honest state of four separate systems. The real links are:

- `vuln-triage-lab` findings export pushes to an external ticketing system and a SIEM, through APIs it does not own.
- `licensing-workflow-api` depends on an external OIDC provider for every request.
- `aws-platform-baseline` is a shared platform service: it would hold the audit trail and alerts for any workload placed in the account, including the API when it is deployed to AWS instead of Azure (not planned).

## Principles for this catalog

1. **Reuse before build.** A new service checks this table first. Two services doing the same thing need an ADR.
2. **Contract first.** An interface has a machine-readable contract (OpenAPI, MCP tool schema, CSV header) before it has consumers.
3. **Version in the contract, not the code.** Breaking a contract adds a new version beside the old one with a retirement date.
4. **Classify at the interface.** Each service names the highest data class that crosses it, and the checklist item for that class applies.
5. **Owner is a role with a backup.** An unowned service goes to the ARB's open items.

## Gaps

- No service is registered in a tool: this table is the registry, and git history is the change log.
- Only the API has a machine-readable contract (OpenAPI is served in Development only, per ARB-2026-002). The MCP tool schemas are in code; the exports have no published schema.
- No service level objective except the gateway's (`docs/SLO.md` in that repo).
