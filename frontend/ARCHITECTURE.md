# Twiggy Genie — Architecture

## System Overview

```mermaid
flowchart TD
    A[External MCP Assistant] --> C[MCP Server]
    B[Genie React Frontend] --> D[Streaming Chat API]
    D --> E[Genie Agent]
    E --> F[Groq LLM]
    E --> C
    C --> G[Commerce Services]
    G --> H[Deterministic Guardrails]
    H --> I[(Database)]
    G --> J[Order Simulator]
```

## Request Flow

1. Authenticate the user.
2. Interpret the natural-language request.
3. Discover compatible dishes through MCP.
4. Validate cart modifications.
5. Generate an order preview.
6. Wait for explicit confirmation.
7. Place and track the simulated order.

## Security Boundaries

- Per-user cart and order isolation.
- Bearer authentication.
- Server-side dietary and allergen validation.
- Budget validation.
- Temporary confirmation IDs.
- Additional confirmation for expensive orders.

## Agent Design

Genie combines language-model reasoning with deterministic
Python decision logic.

The LLM interprets user intent, while Python can rank
compatible dishes and control order confirmation.

## Streaming

The backend streams NDJSON events, including tool start,
tool completion and final responses.

## Reliability

Bounded exponential backoff with jitter handles temporary
provider rate limits without unlimited retries.

## Design Tradeoffs

SQLite and Groq were selected to keep the demonstration
lightweight and affordable.

Future improvements include persistent cloud database
hosting, stronger intent classification and expanded
automated safety testing.