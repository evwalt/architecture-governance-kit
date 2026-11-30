# ITIL 4 change enablement

ITIL 4 calls this practice change enablement: making sure changes are assessed, authorized, and scheduled so that they succeed, without slowing low-risk work. It sorts changes into three types and gives each a change authority. This page applies that model to the four systems and connects it to the ARB. It is a concept applied in project work, not an ITIL-certified process.

## Change types here

| Type | Meaning | Examples in these systems | Change authority |
|---|---|---|---|
| Standard | Low risk, repeatable, pre-authorized | A dependency patch within the catalog; a bug fix with no new data flow | Peer review plus green CI gates |
| Normal | Needs assessment before it is authorized | A new feature, a first deploy, a new integration | ARB when in its scope; otherwise the system owner after review |
| Emergency | Must happen now to restore service or close an exploited flaw | Patching a CISA KEV finding on an exposed asset (a vuln-triage-lab P1) | Expedited approval by the system owner and security, ARB review afterward |

## Flow

```mermaid
flowchart TD
  a([Change proposed]) --> b{Standard change?}
  b -- yes --> c[Pull request]
  c --> d{CI gates pass and peer approves?}
  d -- no --> c
  d -- yes --> s[Schedule and deploy]
  b -- no --> e{Emergency?}
  e -- yes --> f[Expedited approval: system owner and security]
  f --> s
  f --> g[Retrospective ARB review]
  e -- no --> h{In ARB scope?}
  h -- yes --> i[Technology request form]
  i --> j[ARB review against the checklist]
  j --> k{Decision}
  k -- "Approved as proposed" --> c
  k -- "Approved with conditions" --> l[Meet conditions; chair verifies] --> c
  k -- "Deferred" --> i
  k -- Rejected --> z([Stop; record reason])
  h -- no --> m[System owner assesses risk and impact] --> c
  s --> n[Production approval gate]
  n --> o[Post-deploy check: /health smoke test]
  o --> p{Healthy?}
  p -- yes --> q([Close change; update catalog if a standard changed])
  p -- no --> r[Roll back; record as an incident] --> q
```

## How the pieces connect

- The **change schedule** is the merge and deploy history in each repo, plus the review log in `governance/reviews/`.
- **Risk assessment** for normal changes uses the ARB checklist's security and data classification sections.
- **Pre-authorization** of standard changes depends on the SDLC gates: a dependency patch is only standard if G2 and G3 run on it. Systems without CI (see [SDLC governance](sdlc-governance.md)) cannot have standard changes yet, so every change to them is normal by default.
