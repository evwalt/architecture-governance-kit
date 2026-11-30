# ADR-0004: Prioritize by CISA KEV, exposure, and fix availability

## Status

Accepted. Context: vuln-triage-lab.

## Context

The lab's before scan produced 1,381 raw findings across four assets. Ranking by CVSS severity alone put 437 findings in critical or high, too many to act on, and buried the one flaw known to be exploited in the wild.

## Decision

`vtl/prioritize.py` assigns P1 to P4 from four inputs in order: listing in the CISA Known Exploited Vulnerabilities catalog, an unapproved cleartext port, a fixable critical on an exposed asset, and then severity with fix availability. High-severity findings with no fix become P3, candidates for a compensating control or a time-limited exception.

## Alternatives considered

- **Raw CVSS severity.** Simple and standard, but it treats a critical nobody exploits the same as one being exploited now.
- **EPSS exploit probability scores.** A useful next input, but it adds another feed; KEV is a smaller, higher-confidence list to start from.

## Consequences

- 1,381 raw findings came down to 14 P1 items (1.0%), including CVE-2023-4911 (glibc) on both images.
- Priority depends on the inventory's `exposed` flag, so a wrong flag gives a wrong priority. The inventory becomes a governed input.
- Findings with no fix get a path (compensating control, exception with approver and expiry) instead of sitting open with no owner.

## Source

`vuln-triage-lab`: `vtl/prioritize.py`, `targets/inventory.toml`, and the measured results in its README (run 2026-11-29).
