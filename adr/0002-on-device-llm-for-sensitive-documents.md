# ADR-0002: On-device language models for sensitive vendor documents

## Status

Accepted. Context: Deloitte, generic, no client names.

## Context

The same risk management tool as ADR-0001 read vendors' risk documentation, which was sensitive client data. Sending it to a cloud model would have moved sensitive documents across a new trust boundary and added per-call inference cost.

## Decision

Run the language models locally on the analyst's machine, so vendor documents never leave it.

## Alternatives considered

- **Cloud LLM API.** Stronger models and less local setup, but every document would leave the analyst's machine for a third party's environment, which is what the design set out to avoid.
- **Self-hosted model on a shared server.** Keeps data in-house, but adds a server to secure, run, and pay for, and still moves documents off the analyst's machine.

## Consequences

- No document crossed a network trust boundary for inference, and there were no cloud inference costs.
- Model size and speed were limited by the analyst's hardware, so the interface had to stay responsive while the model ran.
- The app ran on analysts' own machines and shipped on both Windows and macOS.

## Source

Confirmed from my own work (Deloitte, 2026-11-16 record): models ran on the user's machine, which avoided cloud inference costs and kept documents local.
