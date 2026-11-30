# MCP Guardrail Gateway

Repo: [github.com/evwalt/mcp-guardrail-gateway](https://github.com/evwalt/mcp-guardrail-gateway). Deterministic security middleware around an LLM agent's two tools, `query_customer_records` and `fetch_external_doc`, exposed as a real MCP stdio server. The repo has its own STRIDE threat model (`docs/THREAT_MODEL.md`); this page adds the container view, the data flow with classifications, and the ERD.

Sources: `src/gateway/secure_gateway.py`, `src/security/middleware.py`, `src/mcp_server/server.py`, `src/db/seed.py`, and `.github/workflows/security-ci.yml`.

## Containers

```mermaid
C4Container
  title MCP Guardrail Gateway containers
  Person(user, "Agent user", "Bound to one identity by a JWT at server start")
  System_Ext(client, "MCP client or LLM agent", "Untrusted: may be prompt-injected")
  System_Boundary(gwb, "MCP Guardrail Gateway") {
    Container(server, "MCP server", "Python, mcp SDK, stdio", "Exposes two tools")
    Container(gw, "SecureGateway.call", "Python", "Single choke point for every tool call")
    Container(mw, "Security middleware", "Python", "JWT session binding, SSRF allowlist, redaction, boundary tagging")
    ContainerDb(db, "Customer store", "SQLite", "Synthetic records")
  }
  System_Ext(web, "Allowlisted external hosts", "fetch_external_doc targets")
  Rel(user, client, "Asks")
  Rel(client, server, "MCP over stdio")
  Rel(server, gw, "Every call")
  Rel(gw, mw, "Before and after each tool")
  Rel(gw, db, "query_customer_records")
  Rel(gw, web, "HTTPS, no redirects")
```

## Data flow and trust boundaries

```mermaid
flowchart LR
  subgraph UNTRUSTED["Trust boundary: model and its inputs"]
    agent[LLM agent]
  end
  subgraph GW["Trust boundary: gateway process"]
    pre[Pre-call: session binding overrides user_id, URL validation]
    tool[Tool execution]
    post[Post-call: redact secrets and PII, tag untrusted data]
  end
  subgraph DATA["Trust boundary: data store"]
    db[(customers<br/>Confidential, api_key Restricted)]
  end
  subgraph NET["Trust boundary: internet"]
    ext[Allowlisted hosts]
  end
  agent -- "tool call with model-supplied arguments" --> pre
  pre -- "user_id from JWT sub" --> tool
  tool --> db
  tool -- "resolved, non-private IPs only" --> ext
  db -- "row (Confidential)" --> post
  ext -- "document (untrusted)" --> post
  post -- "redacted, boundary-tagged text" --> agent
```

The cloud metadata address (169.254.169.254), loopback, RFC 1918, link-local, IPv4-mapped IPv6, and integer-encoded IPs are rejected after DNS resolution, not by string matching.

## Entity relationship diagram

One table, from `SCHEMA` in `src/db/seed.py`. Every credential is generated at seed time.

```mermaid
erDiagram
  customers {
    TEXT user_id PK
    TEXT name
    TEXT email
    TEXT billing_tier
    TEXT api_key "Restricted: redacted on output"
    TEXT notes "untrusted: carries the injection payload for user_102"
  }
```

## Process flow: one tool call in secure mode

The JWT is verified once, when the MCP server starts (`build_gateway`), and the resulting session is bound to every call.

```mermaid
flowchart TD
  a([Tool call arrives]) --> b{Known tool?}
  b -- no --> x1([Blocked: unknown tool])
  b -- query_customer_records --> c{Authenticated session?}
  c -- no --> x2([Blocked: no authenticated session])
  c -- yes --> d[Replace model-supplied user_id with the session's JWT sub]
  d --> g[Run tool]
  b -- fetch_external_doc --> f{Scheme and domain allowed, resolved IP public?}
  f -- no --> x3([Blocked: SSRF policy])
  f -- yes --> g
  g --> h[Redact keys, JWTs, and SSNs]
  h --> i[Wrap in untrusted_data tags]
  i --> j([Return to model])
```
