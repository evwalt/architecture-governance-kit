# Future-state roadmap

One page: where the four systems are, where the [reference architecture](reference-architecture.md) says they should be, and the steps between. It is the TOGAF Phase E (opportunities and solutions) and Phase F (migration planning) view, and it gives the ARB a sequence for technology investments without dollar figures: effort is relative (S under a day, M a few days, L a week or more) and every step cites the finding it closes.

## Current state

- SDLC gates: 6 of 12 required gates pass; 6 violations ([SDLC governance](../governance/sdlc-governance.md)).
- Encryption: every store is encrypted; 3 of 8 STD-24 requirements conform on aws-platform-baseline, 6 findings ([ARB-2026-003](../governance/reviews/ARB-2026-003-encryption-conformance.md)).
- Deployment: licensing-workflow-api and aws-platform-baseline are defined as code and not deployed. Nothing here has been measured on a live environment.
- Retire items still in use: Python 3.9 images and Debian 11 images (both are the lab's deliberate "before" state).
- Governance: one person fills every ARB role; the service catalog and standards are documents, with no tool behind them.

## Target state

- Every internet-facing system passes all eight SDLC gates, and every system meets STD-24 or holds a dated exception.
- Systems that hold Confidential data run in a deployed environment where conformance is measured by rules, not read from code.
- The ARB has more than one reviewer, a schedule, and open exceptions that never pass their expiry.
- Every service in the [service catalog](service-catalog.md) has a published contract and a named owner role with a backup.
- No Retire technology remains in a deployed system.

## Transition steps

| # | Step | Closes | Effort | Needs first | Phase |
|---|---|---|---|---|---|
| 1 | Add dependency, static, and secret scans to the API's CI, and pin its actions to commit SHAs | Gates G3 to G6 (conditions 3 and 4, ARB-2026-002) | S | none | F, wave 1 |
| 2 | Apply the three encryption conditions to aws-platform-baseline (root volume key, TLS denies, 30-day deletion window) | ARB-2026-003 conditions 1 to 3 | S | none | F, wave 1 |
| 3 | Pin dependencies or add lock files for the lab and the gateway | Gate G7 (STD-23) | S | none | F, wave 1 |
| 4 | Require reviewers on the API's `production` environment, and publish the OpenAPI document with each release | ARB-2026-002 condition 5, service catalog gap | S | none | F, wave 1 |
| 5 | Deploy aws-platform-baseline to a test account, run `compliance_snapshot.sh`, and record results | ENC-8 and the unmeasured controls | M | step 2 | E, wave 2 |
| 6 | Add custom rules for DynamoDB and SNS encryption, and assess whether a FIPS 140 requirement applies | Findings 4 and 6; exception 1 | M | step 5 | E, wave 2 |
| 7 | Move the lab's base images from Debian 11 to 12 and its Python target from 3.9 to 3.12 or later | STD-04 and STD-21 Retire | M | none | F, wave 2 |
| 8 | Deploy the API to Azure with the SQL firewall and API Management restrictions in place | ARB-2026-002 conditions 1 and 2 | M | steps 1 and 4 | F, wave 3 |
| 9 | Add a second ARB reviewer role per system, a standing agenda, and an expiry report | Single-person governance | M | none | E, wave 3 |
| 10 | Publish tool schemas and export formats as contracts, and retire the gateway's HS256 tokens if it is ever deployed | Service catalog gaps, STD-08 | L | step 8 | E, wave 3 |

Wave 1 has no dependencies and closes 6 of the 6 SDLC violations plus the encryption conditions. Waves 2 and 3 depend on a deployed environment, which is the largest open assumption in this plan.

## Risks to the sequence

- Deployment to a live account costs money while it runs, and the decision to deploy is not made. Steps 5, 6, and 8 move only if it is.
- Step 9 cannot be completed by one person; it needs real reviewers.
- The plan prioritizes by closing recorded findings. It does not weigh business value, because these systems have no business owners other than me.
