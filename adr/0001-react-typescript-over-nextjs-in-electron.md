# ADR-0001: Plain React and TypeScript over Next.js inside Electron

## Status

Accepted. Context: Deloitte, generic, no client names.

## Context

An internal third-party risk management tool analyzed vendor risk documents with AI on the analyst's own machine. Its interface was first prototyped as a Next.js web app. Moving it to an Electron desktop app meant choosing how the interface would run inside Electron. The team lead proposed running the existing Next.js app inside Electron through a wrapper library, which would reuse the prototype as it was.

## Decision

Build the desktop interface in plain React and TypeScript, and use Electron's Node.js APIs directly for file access and the local model, without a Next.js layer.

## Alternatives considered

- **Next.js inside Electron through a wrapper library.** Fastest reuse of the prototype, but it stacks a web server framework, its routing, and a wrapper on top of Electron's own process model. Each layer is another place for build, update, and security problems, and none of them was needed on a desktop with no server.
- **Keep it a web app.** Ruled out because the documents had to stay on the analyst's machine (see ADR-0002).

## Consequences

- Fewer abstractions between the interface and the operating system, so file handling and the local model were simpler to wire and debug.
- The team had to port the prototype's pages to plain React components, a one-time cost.
- The app shipped on both Windows and macOS.
- The decision took discussion: the proposal met pushback before the team adopted it.

## Source

Confirmed from my own work (Deloitte, 2026-11-23 record): I proposed this approach, argued it against the wrapper proposal, and the team adopted it. Shipped cross-platform (Windows and macOS).
