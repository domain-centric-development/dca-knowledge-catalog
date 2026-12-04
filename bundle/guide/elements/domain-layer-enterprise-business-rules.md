---
type: Section
title: "Domain Layer (Enterprise Business Rules)"
chapter: Elements
source: guide
resource: dca-guide/architecture/elements.md
tags: [guide, section]
---

### Tactical Building Blocks
- **Entity** - Object with identity and lifecycle
- **Value Object** - Immutable object without identity
- **Aggregate** - Transactional consistency boundary
- **Aggregate Root** - Entry point entity for aggregate access
- **Owned** - An aggregate root that belongs to someone: its repository looks it up by its id and the owner's id
  (see *Owned aggregates* in the rules)
- **Domain Service** - Stateless operation on domain objects
- **Domain Event** - Immutable record of domain occurrence (internal to bounded context)
- **Specification** - Encapsulated business rule; a type whose state is values, combined by the building blocks (`and`, `or`, `not`, `allOf`, `anyOf`) into a tree an outgoing adapter translates into a query
- **Factory** - Complex object creation logic
- **Domain Exception** - A broken business rule, named in the ubiquitous language

### Strategic Building Blocks
- **Bounded Context** - Explicit boundary for unified model
- **Ubiquitous Language** - Shared vocabulary in code and conversation
- **Subdomain** - Logical domain partition (Core, Supporting, Generic)

## Related mentions (heuristic)

- [Factory](/marker/tactical/factory.md)
- [Specification<T>](/marker/tactical/specification.md)
