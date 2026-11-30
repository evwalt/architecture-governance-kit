# vuln-triage-lab

Repo: [github.com/evwalt/vuln-triage-lab](https://github.com/evwalt/vuln-triage-lab). A Python CLI that scans two Debian container images, a `requirements.txt`, and a host's open ports, evaluates a configuration baseline, ranks findings P1 to P4, tracks them across scan runs in SQLite, and writes a leadership report.

Sources for every diagram on this page: `vtl/__main__.py`, `vtl/store.py`, `vtl/prioritize.py`, `vtl/triage.py`, `vtl/registry.py`, `vtl/portscan.py`, and `targets/inventory.toml`.

## Containers

```mermaid
C4Container
  title vuln-triage-lab containers
  Person(analyst, "Security analyst")
  System_Boundary(lab, "vuln-triage-lab") {
    Container(cli, "vtl CLI", "Python 3.13", "scan, triage, and report commands")
    ContainerDb(db, "Findings store", "SQLite", "runs, findings, baseline_results, exceptions, triage")
    Container(report, "Leadership report", "Markdown", "reports/report.md")
  }
  System_Ext(trivy, "Trivy", "Local binary: OS, library, and image config findings")
  System_Ext(nmap, "Nmap", "Local binary: -sT -sV on the lab port range")
  System_Ext(registry, "Docker Hub registry API", "Image manifests and layers")
  System_Ext(kev, "CISA KEV feed", "cisa.gov JSON catalog")
  System_Ext(anthropic, "Anthropic API", "Messages API with JSON schema output")
  Rel(analyst, cli, "Runs")
  Rel(cli, trivy, "Subprocess")
  Rel(cli, nmap, "Subprocess, XML output")
  Rel(cli, registry, "HTTPS, anonymous pull token")
  Rel(cli, kev, "HTTPS, cached in data/kev.json")
  Rel(cli, anthropic, "HTTPS, only when a key is set")
  Rel(cli, db, "Reads and writes")
  Rel(cli, report, "Writes")
```

## Components of the scan command

```mermaid
flowchart LR
  inv[/targets/inventory.toml/] --> scan[scan in __main__.py]
  scan --> trivy[trivy.py: run_trivy and parse]
  scan --> registry[registry.py: pull image layers]
  registry --> baseline[baseline.py: 8 rules mapped to NIST SP 800-53]
  scan --> ports[portscan.py: Nmap or connect-scan fallback]
  trivy --> prio[prioritize.py: KEV, exposure, fix availability]
  baseline --> prio
  ports --> prio
  prio --> store[store.py: record, close missing findings]
  store --> db[(SQLite)]
```

## Data flow and trust boundaries

Data classes follow the [reference architecture](reference-architecture.md#data-classification). The only flow that leaves the machine carrying the lab's own data is AI triage, and it sends finding fields only (asset name, CVE id, severity, package, version), never image contents or credentials.

```mermaid
flowchart LR
  subgraph TB1["Trust boundary: analyst workstation"]
    cli[vtl CLI]
    db[(SQLite findings store<br/>Internal)]
    rep[/report.md<br/>Internal/]
    lab[Lab host 127.0.0.1:8000-8100]
  end
  subgraph TB2["Trust boundary: public internet"]
    reg[Docker Hub<br/>Public images]
    kev[CISA KEV<br/>Public]
  end
  subgraph TB3["Trust boundary: third-party AI provider"]
    llm[Anthropic API]
  end
  reg -- "image layers (Public)" --> cli
  kev -- "KEV catalog (Public)" --> cli
  cli -- "connect scan" --> lab
  cli -- "findings (Internal)" --> db
  db -- "no-fix P1 to P3 finding fields (Internal)" --> llm
  llm -- "schema-constrained draft, validated by Pydantic" --> db
  db -- "metrics and lists (Internal)" --> rep
```

## Entity relationship diagram

From the `SCHEMA` string in `vtl/store.py`. `baseline_results` has no primary key; it is replaced per run.

```mermaid
erDiagram
  runs {
    INTEGER id PK
    TEXT label UK
    TEXT started_at
  }
  findings {
    TEXT key PK "asset|source|rule_id|package"
    TEXT asset
    TEXT source
    TEXT rule_id
    TEXT severity
    TEXT package
    TEXT installed
    TEXT fixed
    TEXT priority
    TEXT priority_reason
    INTEGER first_run FK
    INTEGER last_run FK
    INTEGER fixed_run FK "null while open"
  }
  baseline_results {
    INTEGER run FK
    TEXT asset
    TEXT rule
    TEXT control "NIST SP 800-53"
    TEXT status
    TEXT evidence
  }
  exceptions {
    TEXT key PK, FK
    TEXT reason
    TEXT compensating_control
    TEXT approver
    TEXT expires
  }
  triage {
    TEXT key PK, FK
    TEXT model
    TEXT payload "validated JSON"
  }
  runs ||--o{ findings : "first seen in"
  runs ||--o{ findings : "last seen in"
  runs |o--o{ findings : "fixed in"
  runs ||--o{ baseline_results : records
  findings ||--o| exceptions : "may have"
  findings ||--o| triage : "may have"
```

## Process flow: one remediation cycle

This is `scripts/demo.sh` as a process, with the decision points from `prioritize.py`.

```mermaid
flowchart TD
  start([Scan the before state]) --> norm[Normalize every scanner's output into Finding]
  norm --> kevq{In CISA KEV?}
  kevq -- yes --> p1[P1: fix now]
  kevq -- no --> portq{Unapproved cleartext port?}
  portq -- yes --> p1
  portq -- no --> critq{Critical on an exposed asset?}
  critq -- "yes, fix exists" --> p1
  critq -- "yes, no fix" --> p2[P2: compensating control]
  critq -- no --> highq{High or critical?}
  highq -- "fix exists" --> p2b[P2: this patch cycle]
  highq -- "no fix" --> p3[P3: AI triage draft, analyst decides]
  highq -- no --> p4[P4: routine patch cycle]
  p1 --> fix[Remediate: new base image, dependency pins, close port]
  p2b --> fix
  p3 --> exc{Analyst accepts risk?}
  exc -- yes --> excrow[Exception row: control, approver, expiry]
  exc -- no --> fix
  fix --> rescan[Rescan the after state]
  rescan --> close[Findings missing from the rescan get fixed_run set]
  close --> report([Write report: closed, new, P1 list, compliance])
```
