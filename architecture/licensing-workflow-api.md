# Licensing Workflow API

Repo: [github.com/evwalt/licensing-workflow-api](https://github.com/evwalt/licensing-workflow-api). An ASP.NET Core Web API for a license or permit application workflow. Applicants create and submit applications, reviewers move them to a decision, and every status change is recorded with who made it and why.

The Azure resources below are defined in `infra/main.bicep` and compile in CI. They have not been deployed to a live subscription, so the production diagram is the target state, not a running system.

Sources: `src/LicensingWorkflow.Api/Domain/*.cs`, `Data/AppDbContext.cs`, `Data/SqlServer/*.sql`, `Program.cs`, `infra/main.bicep`, and `.github/workflows/*.yml`.

## Containers (target state in Azure)

```mermaid
C4Container
  title Licensing Workflow API containers (Bicep target state, not deployed)
  Person(applicant, "Applicant", "roles claim: applicant")
  Person(reviewer, "Reviewer", "roles claim: reviewer")
  System_Ext(idp, "OIDC provider", "Microsoft Entra ID, Auth0, Keycloak, or Okta")
  System_Boundary(az, "Azure resource group") {
    Container(apim, "API Management", "Consumption tier", "Subscription keys, rate limit per minute")
    Container(app, "Web API", "ASP.NET Core, .NET 10, App Service Linux", "HTTPS only, TLS 1.2, /health, managed identity")
    ContainerDb(sql, "Licensing database", "Azure SQL, serverless", "Entra-only auth, usp_RecordTransition, vw_DecisionTimes")
    Container(kv, "Key Vault", "Azure Key Vault", "Connection string as a Key Vault reference")
  }
  Rel(applicant, apim, "HTTPS, bearer token")
  Rel(reviewer, apim, "HTTPS, bearer token")
  Rel(apim, app, "Forwards")
  Rel(app, idp, "Reads discovery document and signing keys")
  Rel(app, kv, "Managed identity, Key Vault Secrets User")
  Rel(app, sql, "Managed identity, T-SQL")
```

## Data flow and trust boundaries

```mermaid
flowchart LR
  subgraph U["Trust boundary: internet"]
    client[Applicant or reviewer client]
  end
  subgraph IDP["Trust boundary: identity provider"]
    idp[OIDC provider]
  end
  subgraph AZ["Trust boundary: Azure subscription"]
    apim[API Management<br/>rate limit]
    api[Web API<br/>JwtBearer validation]
    kv[(Key Vault<br/>Restricted)]
    sql[(Azure SQL<br/>Confidential)]
  end
  idp -- "access token (Restricted)" --> client
  client -- "token + application data (Confidential)" --> apim
  apim --> api
  api -- "signing keys (Public)" --- idp
  kv -- "connection string via managed identity" --> api
  api -- "applications, status changes (Confidential)" --> sql
  sql -- "records filtered by owner" --> api
```

As written, the Bicep leaves the App Service's default hostname (`*.azurewebsites.net`) reachable from the internet, so a client can skip API Management and its rate limit. The deploy workflow's smoke test calls that hostname directly. [ARB-2026-002](../governance/reviews/ARB-2026-002-lwa-azure-deployment.md) records this as a condition.

Two controls sit on the data path. JwtBearer validates issuer, audience, lifetime, and signature on every request. Record-level authorization runs in the query, so an applicant's request for another applicant's record returns 404 instead of 403 and never confirms the record exists.

## Entity relationship diagram

From `Domain/LicenseApplication.cs` and `Data/AppDbContext.cs`. Enums are stored as strings, and `Applications` is indexed on `ApplicantId` and `Status`.

```mermaid
erDiagram
  Applications {
    int Id PK
    nvarchar200 ApplicantId "OIDC sub, indexed"
    nvarchar200 ApplicantName
    nvarchar100 LicenseType
    nvarchar20 Status "indexed"
    datetimeoffset CreatedAt
    datetimeoffset SubmittedAt "nullable"
    datetimeoffset DecidedAt "nullable"
    nvarchar ReviewerId "nullable"
  }
  StatusChanges {
    int Id PK
    int LicenseApplicationId FK
    nvarchar20 From
    nvarchar20 To
    nvarchar200 ChangedBy "OIDC sub"
    nvarchar1000 Note "nullable"
    datetimeoffset ChangedAt
  }
  Applications ||--o{ StatusChanges : "History"
```

## Process flow: application status

The single table of allowed transitions in `Domain/StatusTransitions.cs`. Any other change returns 409, and the right change by the wrong role returns 403.

```mermaid
stateDiagram-v2
  [*] --> Draft: applicant creates
  Draft --> Submitted: applicant
  Draft --> Withdrawn: applicant
  Submitted --> Withdrawn: applicant
  Submitted --> UnderReview: reviewer
  UnderReview --> Approved: reviewer
  UnderReview --> Denied: reviewer
  Approved --> [*]
  Denied --> [*]
  Withdrawn --> [*]
```

## Process flow: concurrent reviewers

`dbo.usp_RecordTransition` updates the record only while it is still in the status the request read, and writes the audit row in the same transaction.

```mermaid
sequenceDiagram
  participant R1 as Reviewer 1
  participant R2 as Reviewer 2
  participant API as Web API
  participant DB as SQL Server
  R1->>API: POST transitions (UnderReview to Approved)
  R2->>API: POST transitions (UnderReview to Denied)
  API->>DB: usp_RecordTransition(from UnderReview)
  DB-->>API: Applied = 1, audit row written
  API-->>R1: 200
  API->>DB: usp_RecordTransition(from UnderReview)
  DB-->>API: Applied = 0, rolled back
  API-->>R2: 409 Conflict
```

## Process flow: change to production

From `.github/workflows/ci.yml` and `deploy.yml`.

```mermaid
flowchart LR
  pr[Pull request or push to main] --> t1[CI: tests on SQLite]
  pr --> t2[CI: tests on SQL Server 2022 container]
  pr --> b[CI: Bicep compiles]
  t1 & t2 & b --> merge[Merge]
  merge --> dispatch[Manual Deploy workflow]
  dispatch --> dt[Tests]
  dt --> gate{production environment approval}
  gate -- approved --> pub[dotnet publish, GitHub OIDC login, deploy]
  pub --> smoke[Smoke test /health]
```

The approval gate exists only if required reviewers are configured on the `production` environment in GitHub settings. The workflow file says so in a comment; nothing in the repo enforces it. [ARB-2026-002](../governance/reviews/ARB-2026-002-lwa-azure-deployment.md) makes it a condition.
