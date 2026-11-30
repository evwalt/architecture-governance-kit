# ARB-2026-001: CSV ticket export for vuln-triage-lab

- **System:** vuln-triage-lab
- **Requested by (role):** IT Operations, owner of the `lab-host` asset
- **Date:** 2026-11-29
- **Decision:** **Approved as proposed**
- **Status:** approved, not yet implemented

This is a modeled review: one person filled every ARB role. The system, its schema, and its data are real; the request is a realistic next feature, and the decision applies the [checklist](../arb-review-checklist.md) to the actual code.

## Request

Asset owners want their open findings in their ticketing tool instead of reading `reports/report.md` and retyping each item. The request adds one subcommand:

```
python -m vtl export --priority P1,P2,P3 --out reports/open-findings.csv
```

It reads open findings (`fixed_run IS NULL`) from the existing SQLite store and writes one CSV row per finding with these columns: `key`, `asset`, `owner`, `priority`, `priority_reason`, `rule_id`, `severity`, `package`, `installed`, `fixed`. It uses Python's standard `csv` module, adds no dependency, and makes no network call. Owners import the file into their tool by hand. To prevent spreadsheet formula injection from scanner-supplied text, any cell that starts with `=`, `+`, `-`, or `@` is written with a leading single quote.

**Outcome measure:** every P1 finding reaches a ticket within one business day of the scan, instead of waiting for someone to retype the report.

## Checklist results

| Area | Result | Note |
|---|---|---|
| Business fit | Pass | Closes the hand-off gap between the report and the owners who fix findings; no approved standard covers ticket hand-off today |
| Security | Pass | Read-only query on the existing store; no new network flow, credential, or entry point; formula-injection escaping is in the proposal |
| Data classification | Pass | Internal only: the same fields the report already shows. Triage payloads and exception approvers are not exported |
| Interoperability | Pass | CSV with a header row, UTF-8; ticketing tools import CSV, so no tool-specific integration or lock-in |
| Cost | Pass | No license, hosting, or new service; an estimated half day of build and test |
| Supportability | Pass | One function on the existing store, testable against a fixture database; standard library only (STD-01) |
| Accessibility | Pass | Plain text with a header row, readable in any spreadsheet tool with a screen reader; the Markdown report stays the primary view |

## Factors that decided it

1. **No new trust boundary.** The data flow diagram does not change: the export reads the same store the report reads and writes to the same folder. A direct API push to a ticketing tool would have added a credential and an outbound flow, and that version would have needed conditions.
2. **No new technology.** Everything it uses is already in the catalog, so the standards impact is nil.
3. **The data class does not rise.** Internal data stays Internal, and the two columns that could identify people or decisions (approver, triage payload) are left out by design.
4. **The one real risk is already handled.** Scanner output is untrusted input, and CSV opened in a spreadsheet can execute formulas. The proposal escapes it.

## Consulted

| Role | What they checked |
|---|---|
| Security architect | Data classes, the formula-injection risk, and that priority rules in `prioritize.py` are unchanged |
| Infrastructure and operations (requester) | That the columns match what their ticket import needs and that `owner` comes from the inventory |
| Application development lead | Fit with `store.py` and `report.py`, test approach, no new dependency |
| System owner | Outcome measure and priority filter |

## Communication

- This decision record is committed with the review ID.
- Summary sent to the requester and the three asset owners named in `targets/inventory.toml` (App team, Data team, IT Operations):

  > The CSV export of open vulnerability findings is approved as proposed. It uses data already in the report, adds no new system access, and needs no new software. Once it ships, each scan will produce a file you can import into your ticket queue. P1 findings should reach a ticket within one business day of each scan.

- No catalog change: the request uses only approved standards.
