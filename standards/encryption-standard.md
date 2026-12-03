# Encryption standard (STD-24)

This is the technology standard behind catalog entry STD-24. It sets the minimum for protecting data at rest and in transit, and for managing the keys. A system is checked against it in an ARB review; [ARB-2026-003](../governance/reviews/ARB-2026-003-encryption-conformance.md) is the worked example.

Applies to every system that stores, processes, or sends Internal, Confidential, or Restricted data (see the data classes in the [reference architecture](../architecture/reference-architecture.md)). Public data is exempt.

## Requirements

| ID | Requirement | Applies to |
|---|---|---|
| ENC-1 | Data at rest is encrypted with AES-128 or stronger. AES-256 is preferred and is the default where the platform offers a choice. | Every data store, volume, backup, log, and queue or topic that holds the data |
| ENC-2 | Data in transit uses TLS 1.2 or later. Plaintext listeners are disabled or denied by policy. TLS 1.0, TLS 1.1, and SSL are Retire. | Every endpoint, bucket or storage policy, and database connection |
| ENC-3 | Where a regulation or contract requires FIPS 140 validated cryptography, the system uses validated modules (a FIPS endpoint or a validated HSM-backed key). Where it is not required, the review records that decision. | Systems handling regulated data |
| ENC-4 | Confidential and Restricted data use customer-managed keys, so that access, rotation, and disabling are under the owner's control. Provider-managed default keys are Contain (STD-25). | Confidential and Restricted stores |
| ENC-5 | Keys rotate automatically at least every 365 days. Secrets that cannot rotate automatically have an owner and an expiry. | Every key and secret |
| ENC-6 | Key policies grant each service or role only the operations it needs. Keys have a deletion delay of 30 days or more (soft delete and purge protection on a vault). | Every key |
| ENC-7 | No key material, password, or token in source control. Keys live in a managed key service and applications reach them with a managed identity. | Every repo |
| ENC-8 | Conformance is detected, not assumed: a policy or rule flags an unencrypted store or a plaintext endpoint. | Every environment |

## Review gate

The ARB marks each requirement **Conform**, **Does not conform** (with a finding), or **Not verified** (with what would verify it). The decision follows from the results:

| Result | Decision |
|---|---|
| Every requirement conforms | Approved as proposed |
| Findings that can be fixed in configuration | Approved with conditions; each condition has an owner and a check |
| A requirement cannot be met now, with a compensating control | Exception: named approver, compensating control, and expiry date; on expiry it returns to the board |
| A store or endpoint is unencrypted, with no fix or compensating control | Rejected or Deferred |

## Options considered

- **AES-128 or AES-256.** Both meet the requirement. The platform key services used here default to AES-256 (AWS KMS symmetric keys use AES-256-GCM), so the standard sets AES-128 as the floor and AES-256 as the default instead of making a team choose.
- **Platform-managed or customer-managed keys.** Platform-managed keys cost nothing to run and rotate on their own, but the owner cannot restrict, audit by key, or disable them. The standard requires customer-managed keys for Confidential and Restricted data and allows the platform default for Internal data.

## Where it shows up

- `aws-platform-baseline`: two customer-managed KMS keys with rotation, deny-non-TLS bucket policies (`logging.tf`, `detect.tf`, `resilience.tf`).
- `licensing-workflow-api`: HTTPS only, TLS 1.2 minimum, Entra-only SQL, Key Vault references (`infra/main.bicep`).
