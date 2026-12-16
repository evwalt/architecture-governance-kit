# Case management value stream: Licensing Workflow API

This assessment maps the license application value stream as the [Licensing Workflow API](../licensing-workflow-api.md) implements it, from an applicant's first draft to a decision. It names where work waits, where it is lost or redone, and where the system cannot measure its own flow, and then proposes a target state.

Every finding is pinned by a test in [probes/lwa-case-management](../../probes/lwa-case-management/CaseProbeTests.cs). The probe runs the unmodified API in memory, with its real JwtBearer pipeline, transition table, and reports. A passing test means the behavior described here is still present. When the API changes to close most of these gaps, the matching test fails and this page is due for an update. Two gaps can close without a failure, and are noted in the sequence below. The probe expects licensing-workflow-api checked out next to this repository:

```sh
dotnet test probes/lwa-case-management   # 8 tests, run 2026-12-16 against licensing-workflow-api 9f1cd1d
```

The API has no production traffic, so this page measures no real cycle times. The one timing example below uses a modeled clock and is labeled as such.

## Scope

- **Value delivered:** a license decision the applicant can act on, either approved, or denied with a reason they can fix.
- **Trigger:** an applicant creates a draft application.
- **Actors:** applicant, reviewer, and the API (`Domain/StatusTransitions.cs` holds the only allowed status changes).
- **Out of scope:** payment, background checks, and license issuance, which the API does not implement.

## Current state

```mermaid
flowchart LR
  D[Draft] -->|applicant submits| S[Submitted]
  S -->|waits in the reviewer work list| Q{{Queue wait}}
  Q -->|any reviewer takes it| R[Under review]
  R -->|reviewer| A[Approved]
  R -->|reviewer, reason optional| X[Denied]
  D -->|applicant| W[Withdrawn]
  S -->|applicant| W
  X -.->|applicant starts over| D2[New unlinked draft]
```

| Step | Who | What the API records | What it cannot show |
|---|---|---|---|
| Draft | Applicant | Creation, license type | |
| Submit | Applicant | Status change with time and user | |
| Queue wait | Nobody | Nothing until a reviewer acts | How long a case has waited, or which case is oldest |
| Under review | Any reviewer | Status change with the reviewer's identity | Who owns the case after that |
| Decision | Any reviewer | Status change and an optional note | Why a case was denied, if no note was given |
| Report | Reviewer | Case count by status, count of decided cases, and average days from submit to decision | Queue time, review time, and how long open cases have waited |

## Findings

| # | Finding | Waste or risk | Evidence (probe test) |
|---|---|---|---|
| 1 | Taking a case records the reviewer, but any reviewer can then decide it. Two reviewers can work the same case, and a decision can come from someone who never reviewed it. | Duplicate work; weak separation of duties | `A_reviewer_can_decide_a_case_another_reviewer_took` |
| 2 | The reviewer work list sorts by newest application ID (`OrderByDescending(a => a.Id)`), not by submission time, 20 to a page. With 25 submitted cases the oldest is not on the first page, and a case drafted early but submitted late is placed by when it was drafted. | Waiting; oldest cases age unseen | `Reviewer_work_list_puts_the_oldest_submitted_case_last` |
| 3 | No rework loop. From Under review the only exits are Approved and Denied. A reviewer who needs one more document must deny, and the applicant's new application starts with no history and no link to the denied one. | Rework; lost context; denials that are really requests for information | `A_reviewer_cannot_return_a_case_to_the_applicant`, `A_denied_case_is_closed_and_a_retry_is_an_unlinked_new_case` |
| 4 | A denial needs no reason. | The applicant cannot correct the problem; appeals and audits have nothing to review | `A_denial_without_a_reason_is_accepted` |
| 5 | The workload report counts cases by status, but its only time measure is the average days from submit to decision, over decided cases. In the modeled run (submit on day 0, review starts day 5, decision day 6, report on day 30), the report shows 6.0 days and hides that 5 of them were queue wait. A case open for 30 days adds one to the Submitted count, with nothing to show its age. | Flow is not measurable; the report looks better as the backlog grows | `Workload_report_hides_queue_wait_and_open_case_age` |
| 6 | An applicant cannot withdraw once review starts. | Reviewer time spent on cases the applicant has abandoned | `An_applicant_cannot_withdraw_after_review_starts` |

Findings 2 and 5 compound. The cases that have waited longest are the ones reviewers see last, and the report shows how many cases are open but not how long they have waited.

## Target state

```mermaid
flowchart LR
  D[Draft] --> S[Submitted]
  S -->|oldest first| R[Under review, assigned]
  R -->|assigned reviewer| A[Approved]
  R -->|assigned reviewer, reason code required| X[Denied]
  R -->|assigned reviewer, what is missing| I[Information requested]
  I -->|applicant responds| S
  X -.->|reapply, linked to prior case| D
  D --> W[Withdrawn]
  S --> W
  R --> W
```

| Change | Closes | Size | Where it lands in the API |
|---|---|---|---|
| Only the assigned reviewer can decide; a supervisor role can reassign | 1 | Small | `ApplicationWorkflow` transition check, new reassign endpoint |
| Work list sorted by submission time, oldest first, with days waiting on each row | 2 | Small | `ApplicationWorkflow` list query and `ApplicationSummary` |
| New status Information requested, back to Submitted when the applicant responds | 3 | Medium | `StatusTransitions` rules, applicant notification |
| Required reason code on Denied, with an optional note | 4 | Small | Transition request validation |
| `PriorApplicationId` on a reapplication | 3 | Small | Domain model, migration |
| Flow report: queue time, review time, work in progress by status, age of the oldest open case, and flow efficiency (review time over total time) | 5 | Medium | `/api/reports/workload`, computed from `StatusChanges` |
| Applicant may withdraw from Under review | 6 | Small | `StatusTransitions` rules |

The history table already records every status change with a time and a user, so for cases created in the API the flow report needs no new data capture, only a different query. Two limits apply. Cases brought in by the legacy importer carry a history entry stamped at import, so their earlier queue and review time is lost. And time in Under review is elapsed time, not hands-on work, so flow efficiency is an upper bound until reviewers record when they start and stop. Even so, the report is the first change to make, because it gives the baseline that every other change is measured against.

## Sequence

1. **Measure.** Ship the flow report and record the baseline queue time and open-case age, and then switch the work list to oldest submission first, so that the baseline shows the effect of the new order.
2. **Control.** Enforce assignment and require denial reason codes. These are policy changes with an ARB review, since they change who may make a decision.
3. **Reduce rework.** Add Information requested, linked reapplications, and withdrawal during review, and compare denial and reapplication rates against the baseline.

Most of these changes turn a probe test red, which is the signal to update this assessment and add the work to the [roadmap](../roadmap.md). Two do not: a flow report that adds fields keeps the workload test green, and a `PriorApplicationId` on a new case keeps the reapplication test green. Each of those changes adds its own assertion to the probe.
