# Architectural patterns

A checklist of trade-offs, not a textbook. Read when choosing or challenging a pattern, so no cost goes unmentioned.

## Styles

| Style | Gains | Costs | Avoid when |
| --- | --- | --- | --- |
| Layered monolith | simple, atomic deploys, easy debugging | scales as one unit; changes ripple through layers | many teams need separate releases |
| Modular monolith (default for a new product) | the same simplicity, with boundaries ready for extraction | needs discipline to keep modules honest | parts already have very different scaling needs |
| Microservices | independent scaling and deploys, fault isolation | latency, eventual consistency, heavy operations | one small team, or an unclear domain |
| Event-driven | loose coupling, async throughput | hard debugging, ordering, duplicates | the caller needs the answer now |
| CQRS + event sourcing | full audit, time travel, tuned reads | real complexity, eventual consistency | no audit or temporal need |

## Data and scaling

| Choice | Gains | Costs |
| --- | --- | --- |
| Cache-aside | simple, good for heavy reads | stale data |
| Write-through | cache stays consistent | slower writes |
| Write-behind | fast writes | a window of data loss |
| Sharding | write scale | cross-shard queries, rebalancing |
| Session affinity | keeps stateful code working | uneven load; prefer stateless |

Every cache names its invalidation strategy.

## Resilience and integration

| Choice | Gains | Costs or condition |
| --- | --- | --- |
| Retry with backoff and jitter | survives transient faults | idempotent operations only; multiplies load without a cap |
| Circuit breaker | stops cascading failure | needs a defined fallback and tuned thresholds |
| Bulkhead | one flood cannot sink everything | idle capacity |
| API gateway | one place for routing, auth, limits | a shared point of failure; keep business logic out |
| Queue or publish-subscribe | decouples, absorbs spikes | delivery is usually at least once, so consumers must be idempotent |
| Saga, choreography | no coordinator | the flow is hard to see |
| Saga, orchestration | the flow is visible | the coordinator is a coupling point |
| Strangler fig | gradual, reversible migration | two systems run at once; plan the deletion |
| Anti-corruption layer | a legacy model stays out of the domain | mapping code to maintain |

## APIs and releases

| Choice | Best for | Costs |
| --- | --- | --- |
| REST | public APIs, CRUD, caching | over-fetching, chatty clients |
| GraphQL | many clients with different shapes | hard caching, N+1 queries |
| gRPC | internal calls, streaming | poor browser support, not human-readable |
| Blue-green | instant switch and rollback | double environments; schema changes must suit both |
| Canary | small blast radius | needs metrics good enough to judge |
| Feature flags | deploy without releasing | old flags pile up |

Never break a published contract without a new version.

## Before settling

Name the requirement the pattern serves, the quality it makes worse, and whether the team can operate it. Pick the simplest survivor and record it as an ADR.

Watch for one favorite pattern applied everywhere, building for imagined scale, and copying a design without its context.
