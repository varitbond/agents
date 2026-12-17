# Clean architecture

Read when deciding the inside of a service, or reviewing one that claims this style (also called hexagonal or onion).

**The rule:** dependencies point inward. Entities know nothing outside themselves, use cases know entities, adapters know use cases, and frameworks stay at the edge. The core defines the interface; the adapter implements it.

| Use it for | Skip it for |
| --- | --- |
| complex, long-lived business rules | simple CRUD |
| several teams sharing one core | prototypes |
| use cases that must be tested without a database or HTTP | hot paths where mapping cost is measured and matters |

**Gains:** testable rules, and a replaceable database or framework. **Costs:** more files, mapping at each boundary, and a slower start.

| Pitfall | Correction |
| --- | --- |
| Entities are data bags and rules leak into services | put the behavior on the entity |
| ORM or driver types appear in use cases | the core defines the interface, the adapter implements it |
| One interface per trivial service | abstract only at a real substitution or test seam |
| Business rules in controllers | parse, call a use case, format the response |
| Domain entities used as API payloads | map to a DTO at the boundary |
| Circular dependencies | break them with an interface or a domain event |

This style governs the inside of a service. Monolith, microservices, and event-driven govern how services deploy and talk, so choose the two separately.
