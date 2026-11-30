# ARB review checklist

Each item is marked **Pass**, **Condition** (pass once a stated change is made), **Fail**, or **N/A** with a one-line note. A single Fail means Rejected or Deferred. Any Condition means at most Approved with conditions.

## 1. Business fit

- [ ] The business need and the measurable outcome are stated.
- [ ] The change fits the target state in the reference architecture, or the gap is explained.
- [ ] An existing approved standard cannot meet the need as well (alternatives listed).

## 2. Security

- [ ] Authentication and authorization are defined, using an approved standard (STD-09 for user-facing auth).
- [ ] No stored passwords; secrets come from a managed store (STD-10) and never from source control.
- [ ] Known vulnerabilities checked: SCA result or CVE search for the exact version.
- [ ] Network exposure is the minimum needed; every public entry point is intended and controlled.
- [ ] A data flow diagram shows each trust boundary the change crosses.
- [ ] Audit logging covers who changed what.

## 3. Data classification

- [ ] Every data class the change reads, stores, or sends is named (Public, Internal, Confidential, Restricted).
- [ ] Confidential and Restricted data stay inside boundaries approved for them, encrypted in transit and at rest.
- [ ] Data sent to a third party (including an AI provider) is the minimum needed and is listed field by field.
- [ ] Retention and deletion are defined.

## 4. Interoperability

- [ ] Interfaces use open standards (REST with OpenAPI, OIDC, SQL, CSV, JSON, MCP).
- [ ] Consumers and producers of each interface are named.
- [ ] Exit path: data can be exported in a standard format if the product is replaced.

## 5. Cost

- [ ] One-time and recurring costs are stated, including licenses, hosting, and support time.
- [ ] Cost scales predictably with use, or the scaling risk is named.
- [ ] Reuse of an existing approved service was considered before buying a new one.

## 6. Supportability

- [ ] A named team supports it after launch.
- [ ] It passes the SDLC gates for its exposure level (see [SDLC governance](sdlc-governance.md)).
- [ ] Health checks, logs, and alerts are defined.
- [ ] Dependencies are pinned or locked, and the update process is stated.
- [ ] Product maturity: release history, maintainer activity, and license are acceptable.

## 7. Accessibility

- [ ] User interfaces meet WCAG 2.1 AA, with how it was tested.
- [ ] Reports and exports are usable with assistive technology (real text, header rows, no meaning carried by color alone).
- [ ] N/A is allowed only for changes with no human-facing output.

## Decision record

- **Decision:** Approved as proposed / Approved with conditions / Deferred / Rejected
- **Conditions:** each with an owner and a due date
- **Consulted:** each role and what they checked
- **Communicated:** to whom, how, and when
