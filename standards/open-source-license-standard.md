# Open source license standard (STD-26)

This is the technology standard behind catalog entry STD-26. It sets which software licenses a system may depend on, how each dependency's license is found, and what happens when a license is unknown. The inventory is produced by `scripts/licenses.py` and kept in [governance/license-inventory.csv](../governance/license-inventory.csv).

Applies to every direct and transitive dependency of the three application systems, at runtime and in development and test. aws-platform-baseline is Terraform and has no package dependencies in scope.

## License classes

| Class | Examples | Runtime dependency | Development or test only |
|---|---|---|---|
| Permissive | MIT, MIT-0, BSD-2-Clause, BSD-3-Clause, Apache-2.0, ISC, PSF-2.0, 0BSD, Unlicense, Zlib | Approved | Approved |
| Weak copyleft | LGPL-2.1, LGPL-3.0, MPL-2.0, EPL-2.0, CDDL-1.0 | Approved as a separate library; if the system is distributed, the library's notices and source go with it, and any change to the library's own files is published under its license | Approved |
| Strong copyleft | GPL-2.0, GPL-3.0, AGPL-3.0 | Not allowed | Approved for tools that do not ship with the system |
| Unknown | No license metadata, an unrecognized license file, or proprietary terms | Allowed only with a recorded review | Allowed only with a recorded review |

An expression with `OR` takes the most permissive class offered (`MIT OR Apache-2.0` is permissive). An expression with `AND` takes the most restrictive.

## Requirements

| ID | Requirement |
|---|---|
| LIC-1 | Every dependency, direct and transitive, is listed with its version, scope (runtime or development and test), license, class, and where the license was read. |
| LIC-2 | The license is read from package metadata, not assumed: `License-Expression`, then `License`, then the trove classifiers for Python, and the `.nuspec` license expression, file, or URL for NuGet. |
| LIC-3 | No runtime dependency is strong copyleft. |
| LIC-4 | Every unknown license has a recorded review: what the terms are and the condition on use (for example, internal deployment only). The review lives next to the inventory script so that the check and the decision change together. |
| LIC-5 | The inventory is regenerated when dependencies change, and the check fails on a violation of LIC-3 or LIC-4. |

## Review gate

A failure of LIC-3 blocks the change. Replace the dependency, or bring an exception to the ARB with legal sign-off. A failure of LIC-4 blocks until someone reviews the license and records the decision. A reviewed proprietary license that grants no distribution right limits the system to internal deployment, and that limit is carried into any ARB review of a proposal to distribute it.

## Options considered

- **Block weak copyleft at runtime.** Rejected. MPL-2.0 and LGPL obligations cover the library's own files (their source and notices when distributed), not the code of the system that uses it, and `certifi` (MPL-2.0) sits under most Python HTTP clients. Blocking it would force a fork for no reduction in obligation.
- **Use a commercial software composition analysis tool.** Deferred. The three systems have about 140 dependencies, and a script that reads package metadata covers them. A tool becomes worth it when the portfolio grows or needs policy enforcement in every pull request.

## Where it shows up

The run on 2026-12-16 inventoried 144 packages across the three systems: 139 permissive, 2 weak copyleft (`certifi` at runtime and `hypothesis` in test, both in mcp-guardrail-gateway), no strong copyleft, and 3 unknown, all reviewed. Two of the unknowns are Microsoft native components pulled in by `Microsoft.Data.SqlClient` in licensing-workflow-api, which limit that API to internal deployment. Distributing it would first need a review of each component's redistribution terms.
