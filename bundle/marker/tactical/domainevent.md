---
type: Marker
title: DomainEvent
category: tactical
kind: interface
signature: public interface DomainEvent
package: dev.domaincentric.dca.buildingblocks.ddd.tactical
methods: ["UUID eventId()", "Instant occurredOn()"]
resource: dca-java/dca-building-blocks/src/main/java/dev/domaincentric/dca/buildingblocks/ddd/tactical/DomainEvent.java
tags: [tactical, marker]
---

Interface for Domain Events.

Domain Events represent something that happened in the domain that domain experts care about.
They are internal to a bounded context: no published contract and no version number. Once an
outbox or event publication registry stores them for a transactional listener, the next
deployment reads what the previous one wrote, so a change follows what a database migration needs
— tolerant reading, renames in two steps.

**Characteristics:**

- Immutable (final classes or records)
- Named in the past tense (e.g., ContractSigned, ShipmentDispatched, PriceChanged)
- Include timestamp, unique ID, and event-specific data
- Carries no container stereotype and no listener annotation - it is data, not a bean
- Part of the Ubiquitous Language
- Internal to a bounded context — no contract, but readable across one deployment

**Use Cases:**

- Triggering side effects in other aggregates or contexts
- Enabling eventual consistency between bounded contexts
- Audit trail and event sourcing
- Decoupling bounded contexts

**Required Methods:**

- `eventId()` - Unique identifier for this event instance
- `occurredOn()` - When the event occurred

For events that cross bounded context boundaries, see `IntegrationEvent` which adds
versioning for backward compatibility.

**Example:**

```java
public record ProductCreated(
    UUID eventId,
    ProductId productId,
    Instant occurredOn) implements DomainEvent {

  public static ProductCreated now(ProductId productId) {
    return new ProductCreated(UUID.randomUUID(), productId, Instant.now());
  }
}
```

**References:**

- Eric Evans' Domain-Driven Design (2003)
- Vaughn Vernon's Implementing Domain-Driven Design (2013), Chapter 8: "Domain Events"

## Governed by

- [Domain Events must implement DomainEvent and have immutable shape](/rule/advanced/dca-adv-001.md)

## Related mentions in guides (heuristic)

- [Core Rule Categories](/guide/archunit-governance/core-rule-categories.md)
- [Key Differences](/guide/clean-architecture-comparison/key-differences.md)
- [Event storming by agents, blind](/guide/finding-contexts/event-storming-by-agents-blind.md)
- [Reacting to an event](/guide/integration-patterns/reacting-to-an-event.md)
- [DOMAIN LAYER RULES](/guide/rules/domain-layer-rules.md)
- [Event-Driven Architecture in Spring Modulith](/guide/spring-modulith/event-driven-architecture-in-spring-modulith.md)
