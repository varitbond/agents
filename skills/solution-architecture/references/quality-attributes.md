# Quality attributes

Read when setting NFRs, checking what a design gives up, or planning how to prove it. Write each one as a scenario ([requirements](requirements.md)).

| Attribute | Measure | Prove with |
| --- | --- | --- |
| Performance | p95 and p99 latency, throughput, utilization | load, stress, spike, and endurance tests |
| Availability, reliability | uptime %, MTTR, RTO, RPO | failure injection, failover test, recovery drill |
| Security | control coverage, detection time | SAST, DAST, dependency scan, penetration test |
| Scalability | load ceiling, cost per unit of load | load test at the projected peak |
| Maintainability | change lead time, coupling | architecture-conformance tests, static analysis |
| Usability | task completion, error rate | user test, accessibility audit |

## Conflicts

| Pair | What happens |
| --- | --- |
| Security and performance | encryption and auth checks add latency |
| Consistency and availability | a network partition forces a choice |
| Performance and maintainability | clever optimization obscures code |
| Availability and cost | each extra nine multiplies infrastructure and operations |
| Security and usability | MFA and strict policy add friction; SSO eases both |

State which side of each relevant pair the design favors, and why.

## Fitness functions

Encode what you can in CI: a p95 limit, dependency-direction tests, policy checks on infrastructure code. An attribute with no executable check is a hope.

Do not leave NFRs until production, and do not set one target for everything: a prototype does not need five nines.
