---
name: solution-architecture
description: "Design and document solution architectures: distill architecturally significant requirements, pin quality attributes as measurable SEI scenarios, choose patterns by context and tradeoff, record decisions as ADRs, model in C4 views, and size/govern the delivery. Use when designing or reviewing a system's architecture, writing ADRs/HLDs/proposals, choosing between architectural patterns, or defining non-functional requirements."
metadata:
  invocation: dual
  auto_scope: lite
---

# Solution Architecture

Architecture is the set of trade-offs you can defend. Requirements → architecture → technology, never in reverse; every significant choice names what it neglected; every quality claim carries a measure. There is no perfect architecture, only one fit to its context.

**When to load:** designing a system or a structure-changing evolution, writing ADRs / HLDs / SADs / proposals, choosing patterns, or defining NFRs. Not for code-level design — [swe](../swe/SKILL.md); measured hot paths — [refactor](../refactor/SKILL.md); proving the build — [verify](../verify/SKILL.md).

## Invocation — lite on trigger, full on request

**Two paths.** On its own trigger this skill runs in lite scope: the smallest safe subset of its work — no behavior-changing action, no scope wider than the trigger implies, no check that mutates the repo or reaches outside it, no options question. Invoked by name it runs at full scope, after confirming its options.

| Option | Values | Lite (auto) | Full (manual) |
| --- | --- | --- | --- |
| Deliverable | an answer in chat · an ADR · a full design (HLD, proposal) | an answer in chat | the deliverable the request names |
| Depth | trade-offs of the options at hand · requirements as SEI scenarios, ADRs, and C4 context and container views | the options at hand: gains, costs, and the rejected option and why | the full set, to the termination bar |
| Sizing | none · estimate ranges, work packages, stakeholders, governance | none | when the request asks for sizing or a proposal |
| Files | none · written where the project keeps design docs | none | written where the project keeps design docs |

- Auto path — the skill fires on its trigger: run the lite column, silently. Never ask, never widen scope, never take a full-scope value.
- Manual path — the user invoked this skill by name: ask once before doing anything, one message listing each option's values with the full-scope value marked recommended. Skip any option the request or the repo already answers.
- After the answer, restate the chosen options in one line and run the full path.

## 1. Frame: requirements before shapes

1. Separate **ASRs** from ordinary requirements — high business impact, cross-cutting, quality-attribute-focused.
2. Pin every NFR as an SEI scenario; "fast" and "scalable" are not requirements:

   > When a user submits a search under normal load, the search system shall return results within 2 s for 95% of requests at 1,000 concurrent users.

3. Prioritize (MoSCoW / value-vs-effort) and keep the traceability chain: business goal → requirement → decision → test.

## 2. Design: context picks the pattern

Start with the simplest style that meets the ASRs and evolve on evidence. Defaults by context:

| Context | Default architecture |
|---|---|
| Small team (<10), simple domain | Modular monolith, layered |
| Complex domain, long-lived | Clean/hexagonal + DDD bounded contexts |
| Multiple teams, independent scaling | Microservices + API gateway |
| Integration-heavy, async at scale | Event-driven (queue/bus, sagas) |
| Audit, temporal queries | Event sourcing (+ CQRS) |
| Prototype / MVP | Monolith on a familiar stack |

Every recommendation states what it gains, what it costs, and which option was rejected and why. Check [patterns](references/patterns.md) for costs before settling.

For complex domains, the code-level discipline is dependency-inward (clean/hexagonal); quality attributes carry tactics and predictable conflicts (e.g. security ↔ performance, availability ↔ consistency).

## 3. Decide: one ADR per significant choice

Write an ADR when options were weighed and the choice binds future work; skip it for standards-covered or throwaway calls. The value is the neglected alternative:

> In context X, facing requirement Y, we decided Z, neglecting A and B, to achieve C, accepting D.

Keep records immutable — supersede, never rewrite. Offer one only when all three hold: the choice is hard to reverse, it would surprise a reader without context, and real alternatives existed.

## 4. Model for the audience

Diagrams are communication, not decoration. Zoom with C4: system context for executives and sponsors, containers for the delivery team, components for implementers; sequence diagrams for interactions; BPMN for process. One notation per diagram, current or deleted. To render one of these views as an explorable, self-contained system map, hand it to [system-diagramming](../system-diagramming/SKILL.md).

## 5. Size and govern the delivery

- **Estimate in ranges**: E = (O + 4M + P)/6, σ = (P − O)/6 — give E ± 2σ, never a point. Name the bias you are correcting (optimism, anchoring, scope creep); decompose an HLD into estimable **WPs**.
- **Map stakeholders** on power × interest; manage closely only the top quadrant.
- **Govern with guardrails**: federated model, tiered standards, exceptions with expiry; prescribe only process the organization can operate.

**Termination:** an architecture deliverable is done when every ASR has a measurable scenario, every significant decision has an ADR naming rejected alternatives, the C4 context + container diagrams render at their audience's zoom level, and each scenario that can be automated is encoded as a fitness function or test — an architecture review yielding no executable check is a narrative, not a design.

## References

Load the one that answers the question at hand.

- [Requirements analysis](references/requirements.md) — ASRs, SEI scenarios, elicitation, prioritization, traceability.
- [Patterns](references/patterns.md) — gains, costs, and when to avoid: styles, data, resilience, integration, APIs, releases.
- [Clean architecture](references/clean-architecture.md) — the dependency rule, when to use or skip it, pitfalls.
- [Quality attributes](references/quality-attributes.md) — measures, proofs, conflicts, fitness functions.
- [Decisions](references/decisions.md) — ADR trigger, MADR template, Y-statement, practices.
- [Glossary format](references/context-format.md) — `CONTEXT.md`, the project's agreed terms; read when a term is ambiguous or conflicts with the code, and write each term down when it settles.
- [Modeling](references/modeling.md) — C4 zoom ladder, other notations, drawing practice.
- [Communication](references/communication.md) — what each reader needs, architecture document skeleton.
- [Delivery contexts](references/delivery-contexts.md) — HLD skeleton, estimation, pricing, recovery, cloud choices.
- [Governance](references/governance.md) — standards, review by risk, exceptions, technology retirement.
