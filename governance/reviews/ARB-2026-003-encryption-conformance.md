# ARB-2026-003: Encryption standard conformance of aws-platform-baseline

- **System:** aws-platform-baseline
- **Requested by (role):** Platform engineering lead
- **Date:** 2026-12-02
- **Decision:** **Approved with conditions**
- **Status:** conditions 1 to 3 open; exception 1 expires 2027-03-31; not deployed

This is a modeled review: one person filled every ARB role. The Terraform and the findings are real and cite the files reviewed. It is a static review of code. The baseline has not been deployed, so nothing here was measured on a running account.

## Request

Adopt [STD-24, the encryption standard](../../standards/encryption-standard.md), and check the first system against it before it is deployed: the Terraform baseline for a single AWS account (audit logging, detective controls, a private workload network, backups). The request also asks the board to set the decision rule for the standard: pass, conditions, or exception with expiry.

Data in scope: CloudTrail and Config records and CloudWatch logs (Confidential: they name users, resources, and API calls), the DynamoDB records table and its backups (Confidential), alert messages (Internal), and the workload instance volume (Internal).

## Options considered

| Question | Options | Choice |
|---|---|---|
| AES-128 or AES-256 | Either meets the floor. AWS KMS symmetric keys are AES-256-GCM by default, so no team has to choose | Floor AES-128, default AES-256 |
| Platform-managed or customer-managed keys | Platform-managed: no setup, no control over the key policy. Customer-managed: key policy, rotation, and disable under the owner's control, at a per-key and per-request cost | Customer-managed for Confidential data; the platform default for Internal data is Contain (STD-25) |
| One key or several | One key for all data is simple but widens every grant. Separate keys per purpose limit the blast radius | Two keys: logs (CloudTrail, Config, log groups, SNS) and backup (DynamoDB table, Backup vault) |

## Checklist results

Each row is one STD-24 requirement. Evidence is the file and line in `aws-platform-baseline`.

| ID | Requirement | Result | Evidence and note |
|---|---|---|---|
| ENC-1 | AES-128 or stronger at rest | **Conform** | 8 of 8 stores are encrypted: trail bucket (`logging.tf:105`), Config bucket (`detect.tf:21`), CloudWatch log groups (`logging.tf:188`, `network.tf:90`), SNS topic (`main.tf:62`), DynamoDB table (`resilience.tf:18`), Backup vault (`resilience.tf:20`), instance root volume (`compute.tf:50`). The algorithm is the AWS default (AES-256-GCM); the code does not set it |
| ENC-2 | TLS 1.2 or later, plaintext denied | **Does not conform** | Both S3 buckets deny `aws:SecureTransport = false` (`logging.tf:163`, `detect.tf:92`), and the endpoints are HTTPS. Finding 2: the SNS topic policy has no deny-insecure-transport statement (`main.tf:65`). Finding 3: no bucket policy sets a minimum TLS version (`s3:TlsVersion`), so TLS 1.2 depends on AWS's endpoint behavior |
| ENC-3 | FIPS 140 validated modules where required | **Does not conform** (exception) | The provider block sets no FIPS endpoints (`main.tf:11`), and no FIPS requirement is recorded for this system. AWS documents KMS as backed by FIPS 140 validated HSMs; I did not verify the validation level here. Finding 4 |
| ENC-4 | Customer-managed keys for Confidential data | **Does not conform** | 7 of 8 stores use a customer-managed key. The root volume sets `encrypted = true` without `kms_key_id` (`compute.tf:50`), so it uses the AWS-managed EBS key. Data on it is Internal, so this is a Contain (STD-25) case, but the account-level default (`hardening.tf:13`) is behind `-var harden=true` and also uses the AWS key. Finding 1 |
| ENC-5 | Automatic rotation at least every 365 days | **Conform** | `enable_key_rotation = true` on both keys (`logging.tf:72`, `resilience.tf:33`). No `rotation_period_in_days` is set, so the AWS default of 365 days applies |
| ENC-6 | Least-privilege key policy, deletion delay of 30 days or more | **Does not conform** | Services get only the actions they need, with encryption-context conditions for CloudTrail and CloudWatch Logs (`logging.tf:20` to `logging.tf:62`). The account-root `kms:*` statement is the AWS default and is recorded as accepted in Checkov. Finding 5: `deletion_window_in_days = 7` on both keys (`logging.tf:73`, `resilience.tf:34`), below the 30-day requirement |
| ENC-7 | No key material in source, managed key service | **Conform** | No keys, passwords, or tokens in the repo; all key use goes through KMS grants. No stored credentials: the instance has no SSH key and is administered through Session Manager |
| ENC-8 | Conformance is detected | **Not verified** | Config rules for the controls exist: `s3-bucket-ssl-requests-only`, `cloudtrail-encryption-enabled`, `ec2-ebs-encryption-by-default`, `cloudwatch-log-group-encrypted` (`detect.tf:146` to `detect.tf:165`). There is no rule for DynamoDB or SNS encryption (finding 6), and the rules have never run because the baseline is not deployed |

**Count: 3 of 8 requirements conform, 4 do not, 1 is not verified. 6 findings.** The 4 that do not conform are small configuration gaps, not an unencrypted store: every store holds encrypted data.

## Findings

| # | Finding | Severity | Requirement |
|---|---|---|---|
| 1 | Root volume uses the AWS-managed EBS key | Low (Internal data) | ENC-4, STD-25 |
| 2 | SNS topic policy does not deny non-TLS publishers | Medium | ENC-2 |
| 3 | No minimum TLS version condition on the bucket policies | Low | ENC-2 |
| 4 | FIPS 140 requirement not assessed; no FIPS endpoints configured | Informational for a lab, blocking for a regulated workload | ENC-3 |
| 5 | KMS deletion window is 7 days, not 30 | Low | ENC-6 |
| 6 | No Config rule for DynamoDB or SNS encryption; rules never run | Low | ENC-8 |

## Conditions

| # | Condition | Owner | Standard |
|---|---|---|---|
| 1 | Set `kms_key_id` on the root volume to the logs or a dedicated customer-managed key, or record it as a STD-25 use for Internal data in `README.md` | Platform engineering lead | ENC-4 |
| 2 | Add an `aws:SecureTransport = false` deny statement to the SNS topic policy, and an `s3:TlsVersion < 1.2` deny to both bucket policies | Platform engineering lead | ENC-2 |
| 3 | Raise `deletion_window_in_days` to 30 on both keys | Platform engineering lead | ENC-6 |

Advisory, not blocking: add custom Config rules (or Security Hub controls) for DynamoDB and SNS encryption, and run `scripts/compliance_snapshot.sh` once deployed so ENC-8 is measured.

## Exceptions

| # | Exception | Compensating control | Approver (role) | Expiry |
|---|---|---|---|---|
| 1 | ENC-3: no FIPS endpoints and no FIPS 140 requirement assessment | The system holds no regulated data and is not deployed; KMS keys are AES-256 and never leave the service | System owner | 2027-03-31. On expiry it returns to the board; it must be resolved before any regulated workload uses this baseline |

## Cross-check: licensing-workflow-api (not a board decision)

The same requirements read against the Azure Bicep, as a second data point. No decision is recorded because ARB-2026-002 already governs that deployment.

| ID | Result | Evidence and note |
|---|---|---|
| ENC-1 | Conform (by platform default) | Azure SQL encrypts data at rest by default (transparent data encryption); the Bicep does not set it, so this cannot be checked from the code |
| ENC-2 | Conform | `httpsOnly: true`, `minTlsVersion: '1.2'`, `ftpsState: 'Disabled'` (`infra/main.bicep:150` to `:154`); SQL `minimalTlsVersion: '1.2'` (`:57`); connection string `Encrypt=True` (`:129`); API Management API `protocols: ['https']` (`:209`). The API Management client TLS settings are not set in the Bicep, so its minimum protocol version is not verified |
| ENC-3 | Does not conform (not assessed) | Key Vault is the Standard SKU (software-protected); no FIPS requirement recorded |
| ENC-4 | Does not conform | SQL uses the service-managed key, not a customer-managed key, for Confidential data |
| ENC-5 | Does not conform | The Key Vault holds secrets, not keys. `gateway-key` has no rotation and no expiry |
| ENC-6 | Does not conform | Soft delete is on with 7-day retention; purge protection is not set (`:109` to `:122`) |
| ENC-7 | Conform | Key Vault references with managed identity, Entra-only SQL, no passwords |
| ENC-8 | Not verified | No Azure Policy assignment in the Bicep |

Result: 3 of 8 conform, 4 do not, 1 is not verified.

## Factors that decided it

Every data store is encrypted and the rotation, key separation, and no-stored-credential choices are right, which are the hard parts to retrofit. The four non-conformances are each a one-line configuration change or a recorded exception, so the board approved with conditions instead of deferring. It did not approve as proposed because the SNS topic accepts non-TLS publishers (finding 2) and the key deletion window is below the standard. The FIPS gap is an exception with an expiry because it does not matter for a lab and would block a regulated workload.

## Consulted

| Role | What they checked |
|---|---|
| Security architect | Key policies, rotation, TLS conditions, and FIPS applicability |
| Infrastructure and operations | Cost of customer-managed keys, deletion window, and the Config rules |
| Platform engineering lead (requester) | Conditions 1 to 3 |
| System owner | Acceptance of exception 1 and its expiry |

## Communication

- This decision record is committed with the review ID, and the catalog's Known deviations table lists the encryption deviations.
- Summary to the requester and system owner:

  > The baseline's encryption is approved with three conditions. Every store is already encrypted and both keys rotate. Before deploying: give the root volume a customer-managed key, make the SNS topic and buckets refuse old TLS and plaintext, and lengthen the key deletion window to 30 days. FIPS validation is recorded as an exception that expires 2027-03-31. Measurements will start after the first deploy.
