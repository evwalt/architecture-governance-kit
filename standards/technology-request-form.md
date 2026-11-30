# Technology request form

Use this form to propose a new technology, a new use of a Contain technology outside its limit, or a significant change to an existing system (a new integration, a new data flow, a new hosting platform). The completed form goes to the Architecture Review Board, which reviews it against the [review checklist](../governance/arb-review-checklist.md).

Copy everything below the line into `governance/reviews/ARB-YYYY-NNN-<short-name>.md` and fill it in.

---

## 1. Request

- **Request ID:** ARB-YYYY-NNN
- **Title:**
- **Requested by (role):**
- **System(s) affected:** (from the [reference architecture](../architecture/reference-architecture.md))
- **Date submitted:**
- **Decision needed by, and why:**

## 2. Business need

- What problem does this solve, and for whom?
- What happens if we do nothing?
- How will we know it worked? (one measurable outcome)

## 3. Proposed solution

- Technology, product, or library, with version and license:
- Vendor or maintainer, release history, and open issue activity (product maturity):
- Where it runs (hosting, network zone):
- What it replaces, if anything:
- Diagram: link a container or data flow diagram showing the change.

## 4. Data

- Data classes it reads, stores, or sends (Public, Internal, Confidential, Restricted):
- New data flows that cross a trust boundary:
- Retention and deletion:

## 5. Security

- Authentication and authorization:
- Secrets it needs and where they are stored:
- Known vulnerabilities (CVE search, SCA result):
- Logging and audit trail:

## 6. Interoperability

- Interfaces and formats (REST/OpenAPI, OIDC, SQL, CSV, JSON, MCP, other):
- Systems it integrates with:
- Lock-in: how hard is it to leave?

## 7. Cost and support

- License and run cost (one-time and recurring):
- Who supports it after launch, and how are updates applied?
- Training needed:

## 8. Accessibility

- User-facing interfaces and their WCAG 2.1 AA status:
- Outputs people read (reports, exports) and how assistive technology handles them:

## 9. Alternatives considered

| Option | Why not chosen |
|---|---|
| | |

## 10. Standards impact

- Catalog entries it uses (STD-NN):
- New catalog entry proposed (technology, status, rationale):
- Deviations requested, with compensating control and expiry:
