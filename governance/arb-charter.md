# Architecture Review Board charter

## Purpose

The Architecture Review Board (ARB) decides whether a proposed technology or system change fits the [reference architecture](../architecture/reference-architecture.md) and the [technology standards catalog](../standards/technology-standards.md) before money or engineering time is committed to it. It also keeps the catalog current: every decision either confirms an existing standard, adds one, or records a time-limited deviation.

In this repository the ARB is a modeled process. One person filled every role in the reviews here. The charter is written so that a real board could adopt it unchanged.

## Scope

A request comes to the ARB when it:

- introduces a technology, product, library, or vendor not in the catalog;
- uses a Contain technology outside its stated limit;
- adds a data flow that crosses a trust boundary, or moves Confidential or Restricted data to a new place;
- changes hosting, identity, or network exposure for a system; or
- asks for a deviation from an SDLC gate.

Changes inside the catalog and inside existing boundaries (a bug fix, a dependency patch, a feature that adds no new data flow) do not need the ARB. They follow normal change enablement (see [ITIL 4 change enablement](itil-change-enablement.md)).

## Roles

| Role | Responsibility |
|---|---|
| Chair (enterprise architect) | Runs the meeting, owns the catalog, writes and publishes the decision record |
| Security architect | Data classification, threat model, identity, and vulnerability review |
| Infrastructure and operations | Hosting, network, monitoring, backup, and supportability |
| Application development lead | Fit with existing code, interfaces, and the SDLC gates |
| System owner | Business need, priority, and acceptance of residual risk |
| Requester | Presents the request and answers questions; does not vote |

Quorum is the chair, the security architect, and one of the other voting roles. The system owner must agree to any accepted risk.

## Process

1. The requester submits the [technology request form](../standards/technology-request-form.md).
2. The chair checks it is complete within two business days and assigns a review ID.
3. Reviewers score it against the [review checklist](arb-review-checklist.md) before the meeting and note questions.
4. The board meets (or reviews asynchronously for low-risk requests) and reaches one decision.
5. The chair publishes the decision record in `governance/reviews/` and notifies the requester and every affected system owner within two business days.
6. If the decision adds or changes a standard, the chair updates the catalog in the same change.

## Decisions

| Decision | Meaning |
|---|---|
| Approved as proposed | Proceed exactly as described; no conditions |
| Approved with conditions | Proceed once each listed condition is met; the chair verifies them |
| Deferred | More information needed; the record lists what and by when |
| Rejected | Do not proceed; the record gives the reason and any alternative |

Every deviation the board accepts has a compensating control, a named approver, and an expiry date. On expiry it returns to the board.

## Communication

- The decision record is the source of truth: request, checklist results, decision, conditions, who was consulted, and the date.
- A short decision summary goes to the requester and affected owners, written for a non-technical reader: what was decided, why, and what happens next.
- Standards changes are announced with the catalog change so teams see the new rule and its reason together.

## Measures

The board tracks a few outcome numbers instead of meeting counts:

- time from complete request to decision;
- share of decisions with conditions that were met on time;
- open deviations past expiry (target zero); and
- conformance of systems to the SDLC gates (`scripts/conformance.py`).
