# ADR-0003: Redesign DynamoDB keys and add an index instead of scanning

## Status

Accepted. Context: Deloitte, generic, no client names.

## Context

An agentic AI permitting application stored permit records and status in DynamoDB behind a Python/FastAPI API. Filtering permits by status, applicant, or date needed table scans, which read every item and grew slower and costlier as data grew. The slow queries were blocking the project's demo and pilot.

## Decision

Redesign the table's keys around the actual access patterns and add a global secondary index (GSI) so the filters run as queries instead of scans.

## Alternatives considered

- **Keep scanning with filter expressions.** No schema change, but cost and latency grow with the whole table, not with the result.
- **Move to a relational database.** Flexible filtering, but a platform change late in the project, with migration and new infrastructure.

## Consequences

- Filters by status, applicant, and date became index queries, which unblocked the demo and pilot.
- Access patterns now had to be designed up front; a new filter may need a new index.
- A follow-up was planned: split permit items as AI steps added history, so items would not grow too large.

## Source

Confirmed from my own work (Deloitte, story bank 2026-11-22): I redesigned the keys and added the GSI. The item-split follow-up was planned, not built by me.
