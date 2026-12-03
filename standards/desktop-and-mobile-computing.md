# Desktop and mobile computing standard

A short, vendor-neutral standard for desktop, laptop, tablet, and phone purchases, and a checklist for deciding whether a purchase can be supported. It exists so that each purchase is consistent with the enterprise standards in the [technology standards catalog](technology-standards.md), and so that support staff are not handed a device they cannot patch, encrypt, or manage.

The kit's four systems are servers, command-line tools, and a hosted API, so none of them is a desktop product. The evidence for this standard is the desktop application described in [ADR-0001](../adr/0001-react-typescript-over-nextjs-in-electron.md) and [ADR-0002](../adr/0002-on-device-llm-for-sensitive-documents.md), written generically from professional work: it shipped on Windows and macOS and ran models on analysts' own machines, so hardware fit was a real purchase question. The numbers below are examples, not measurements.

## Supported baseline

| Area | Standard |
|---|---|
| Operating system | A vendor-supported release with security updates: current or previous major version of Windows, macOS, or a supported mobile OS. Releases past end of life are Retire |
| Patching | Security updates applied within a stated window by a managed process (critical: 14 days or fewer; others: 30 days). Devices that cannot be patched are not purchased |
| Encryption | Full-disk encryption on laptops and mobile devices, per [STD-24](encryption-standard.md), with the recovery key in the enterprise key service |
| Management | Enrolled in the enterprise device management service before it holds Internal or higher data; remote lock and wipe for mobile |
| Identity | Sign-in with the enterprise identity provider, multi-factor authentication, no shared local accounts |
| Endpoint protection | Endpoint detection and anti-malware agent supported on the OS |
| Network | Connects over TLS 1.2 or later; a VPN or zero-trust access path for internal services |
| Accessibility | Supports assistive technology to WCAG 2.1 AA for the user interfaces the enterprise ships on it |

## Purchase-support checklist

Answer each item before a purchase request is approved. One "no" without a compensating control means the request returns to the requester or goes to the ARB as an exception.

1. **Need.** What job does the device or software do, and why can an existing approved model not do it?
2. **Standard.** Is the model on the approved list? If not, which approved model is closest?
3. **Support.** Can the service desk support it: documented image, spare stock, repair path, and a named support team?
4. **Lifecycle.** What is the vendor's support end date for the hardware and the OS? Does it cover the planned refresh cycle?
5. **Security.** Does it meet the encryption, patching, identity, and endpoint rows above?
6. **Management.** Can it be enrolled, configured, and wiped by the existing management tool?
7. **Compatibility.** Does it run the applications the user needs? Test the real workload, not the spec sheet (for example, whether a local model or a large document runs acceptably on the proposed hardware).
8. **Data.** Which data classes will it hold or reach? Is local storage allowed for that class?
9. **Accessibility.** Does the user need assistive technology, and does the device work with it?
10. **Total cost of ownership.** Purchase price, licenses, support time, and refresh date, compared with the approved alternative. Cost is stated in the request and not approved here.
11. **Exit.** How is the data removed or the device wiped at end of life or on loss?

## Decision

| Outcome | Meaning |
|---|---|
| Approved | All items answered and the model conforms |
| Approved with conditions | A fixable gap, such as enrolling in management before first use |
| Exception | A gap that cannot be fixed now, with a compensating control, approver, and expiry date |
| Rejected | Cannot be supported, patched, or encrypted |

## Not covered

No device inventory, no real support desk, and no management tool back this standard. It is a policy and a checklist to be applied by the ARB, not a measured control.
