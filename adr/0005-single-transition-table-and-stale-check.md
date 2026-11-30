# ADR-0005: One status-transition table, and a stale-status check in the database

## Status

Accepted. Context: licensing-workflow-api.

## Context

License applications move through Draft, Submitted, UnderReview, and then Approved or Denied, with Withdrawn open to applicants before review. Each step is allowed only for one role. Rules scattered across controllers drift, and two reviewers acting on the same record at once can overwrite each other's decision.

## Decision

- Keep every allowed change and its role in one table, `Domain/StatusTransitions.cs`. Anything else returns 409 (wrong step) or 403 (wrong role).
- On SQL Server, apply each change through `dbo.usp_RecordTransition`, which updates the record only while it is still in the status the request read, and writes the audit row in the same transaction.

## Alternatives considered

- **Rules in each endpoint.** Fewer files, but every new endpoint is a chance to forget a rule.
- **Optimistic concurrency with a row version column in EF Core.** Also prevents lost updates, but the procedure keeps the update and the audit row atomic in one place and runs the same way for any client of the database.

## Consequences

- The workflow is readable in one place and drives the API's "next allowed steps" list.
- Two concurrent reviewers get one success and one 409, never a lost update; SQL Server-only tests cover it.
- SQLite runs skip the procedure, so local behavior under concurrency differs from production. Tests run on both in CI.

## Source

`licensing-workflow-api`: `src/LicensingWorkflow.Api/Domain/StatusTransitions.cs`, `src/LicensingWorkflow.Api/Data/SqlServer/usp_RecordTransition.sql`, and `.github/workflows/ci.yml`.
