# Communication

Read when writing an architecture document or presenting a design.

## What each reader needs

| Reader | Give them | Leave out |
| --- | --- | --- |
| Executives | business value, one diagram, cost, risk, the decision needed | component names |
| Engineers | requirements, C4 context and containers, interactions, data, trade-offs, open questions | the sales pitch |
| Operations | runbooks, failure modes, monitoring, recovery | design history |
| Users | what changes in their work | internals |

## Architecture document skeleton

1. Executive summary
2. Context and requirements, with the ASR scenarios
3. Architecture overview: context and container diagrams
4. Detailed design: components, data, integration, security
5. Quality attributes: scenarios and how the design meets them
6. Implementation considerations
7. Risks and mitigations
8. Decisions: ADR index
9. Appendices

Keep it thin: link to ADRs, diagrams, and tests instead of copying them. Keep the source in the repository and review it with the code.

## Practice

- Settle boundaries, data ownership, and NFR tactics early; defer the rest until the need is real.
- Make the first milestone a thin slice through every layer, because it proves the integration assumptions.
- Put quality work in the backlog, or it will not happen.
- End every workshop with an artifact: a map, an ADR, or a decision list.
- For a consequential tool choice, score the options on function, team fit, integration, cost, and vendor health, with weights agreed before scoring.
