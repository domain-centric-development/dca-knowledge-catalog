---
type: Reference
title: Event-Driven Architecture in Spring Modulith — Event Architecture Comparison
tags: [reference]
evidence_for: "/guide/spring-modulith/event-driven-architecture-in-spring-modulith.md#event-architecture-comparison"
---

[Full node and context](/guide/spring-modulith/event-driven-architecture-in-spring-modulith.md#event-architecture-comparison). This is an evidence excerpt; retain the parent selection and caveats.

### Event Architecture Comparison

| Aspect | Domain Event | Integration Event |
|--------|--------------|-------------------|
| **Scope** | Within module | Across modules |
| **Package** | `internal/domain/model/<aggregate>/` | `events/` (published) |
| **Marker** | Optional `DomainEvent` | `@Externalized("<target>")` ⭐ |
| **Serialization** | Not required | Required |
| **Versioning** | Not required | Required |
| **Delivery** | Sync (in-tx) *or* async (registry-backed) | Async through the registry; externalized to a broker when another deployment consumes it |
| **Persistence** | Only when delivered async (registry) | Yes (Event Publication Registry) |
| **Retry** | Resubmission supported for registry-backed listeners | Configure bounded retries, backoff and manual replay |
| **Visibility** | Private to module | Public to all modules |

> **Delivery mode is orthogonal to event type.** Persistence and retry come from
> **asynchronous, registry-backed delivery** — not from an event being "integration".
> A domain event handled by a synchronous listener runs in the publishing transaction and
> needs neither. A domain event handled by an **async** `@ApplicationModuleListener` is
> persisted in the registry and redelivered at-least-once — the same durable, in-process
> transactional-outbox guarantee, still **without leaving the module**. What makes an event an
> integration event is that it crosses the module boundary as a published contract — the consumer
> sits in another module. That holds for in-process delivery through the registry just as for a
> broker; externalization is a deployment choice, not the definition.
