# Architecture decision records

Each ADR records one decision: the context, what was decided, the alternatives, and the consequences. Every ADR here is grounded in a decision visible in a repo or confirmed from my own work history. The professional ones are written generically: no client, agency, or product names, and no proprietary detail.

In the professional ADRs, ADR-0001's alternative is the one actually proposed at the time. The other alternatives are the options a reviewer would weigh, written now, not minutes of the original discussion.

`scripts/check.py` requires these sections in every ADR: Status, Context, Decision, Alternatives considered, Consequences, and Source.

| ADR | Decision | Context |
|---|---|---|
| [0001](0001-react-typescript-over-nextjs-in-electron.md) | Plain React and TypeScript with Electron's Node.js APIs instead of Next.js inside Electron | Deloitte, generic, no client names |
| [0002](0002-on-device-llm-for-sensitive-documents.md) | Run language models on the analyst's machine for sensitive vendor documents | Deloitte, generic, no client names |
| [0003](0003-dynamodb-keys-and-gsi-over-scans.md) | Redesign DynamoDB keys and add a global secondary index instead of scanning | Deloitte, generic, no client names |
| [0004](0004-kev-exposure-fix-prioritization.md) | Prioritize findings by CISA KEV, exposure, and fix availability, not raw severity | vuln-triage-lab |
| [0005](0005-single-transition-table-and-stale-check.md) | One status-transition table in code, and a stale-status check in the database | licensing-workflow-api |
| [0006](0006-enforce-agent-controls-in-code.md) | Enforce agent tool controls in code at one choke point, not in the prompt | mcp-guardrail-gateway |
