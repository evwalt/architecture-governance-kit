# ADR-0006: Enforce agent tool controls in code at one choke point

## Status

Accepted. Context: mcp-guardrail-gateway.

## Context

An LLM agent calls two tools: one reads customer records, one fetches external documents. An instruction in the system prompt such as "only access the current user's data" is a request to a probabilistic model. Indirect prompt injection in data the agent reads can talk the model out of it.

## Decision

Route every tool call through `SecureGateway.call` and enforce four controls in ordinary Python around the tool: session binding that overrides any model-supplied `user_id` with the JWT subject, an SSRF policy that checks resolved IPs against private, loopback, and link-local ranges, redaction of secrets and PII from output, and tagging of untrusted output before it re-enters the model's context.

## Alternatives considered

- **Prompt-only guardrails.** No code, but they fail as soon as the model is steered.
- **Controls inside each tool.** Works, but every new tool must remember all four controls; one choke point makes them the default.

## Consequences

- The red-team suite shows each of the four attack vectors succeeding without the gateway and blocked with it, so the controls are tested against real exploits.
- Tools cannot be called except through the gateway, which adds a little latency to every call.
- The MCP server binds one identity at startup, so a multi-user deployment would need per-session tokens.

## Source

`mcp-guardrail-gateway`: `src/gateway/secure_gateway.py`, `src/security/middleware.py`, `tests/red_team/test_exploits.py`, and `docs/THREAT_MODEL.md`.
