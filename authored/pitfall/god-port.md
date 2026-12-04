---
type: Pitfall
title: "God port: one port for several purposes"
tags: [pitfall, hexagonal, use-case, port]
review: draft
owner: DCA catalog maintainers
evidence: [/rule/hexagonal/dca-hex-022.md, /marker/port-in/usecase.md, /rule/naming/dca-nam-003.md, /rule/naming/dca-nam-001.md, /marker/port-in/inputport.md, /marker/port-out/outputport.md, /guide/quick-reference/port-placement.md, /guide/rules.md, /guide/elements.md]
---

A port carries one purpose: an input port one use case, an output port one aggregate's persistence or one external capability. A god port carries several.

**Symptom.** On the input side, a single wide interface — `OrderService` with `placeOrder`, `cancelOrder`, `addItem`, `applyDiscount`, `reorder`, … — that every controller depends on. The interface grows with every feature, and every consumer is coupled to methods it never calls. This is the Interface Segregation Principle violated at the application boundary.

On the output side, one interface keeps growing a method per use case — `OrderStore` with `save`, `findById`, `findOverdueForReminder`, `exportForAccounting`, `countByRegion` — and each use case calls a few of them and never the rest.

**The test on the output side: the concepts in the signatures.** Group the port's methods by the domain types their parameters and return types name — aggregates, entities, values, identities, domain events, unwrapped from `Optional`, lists, `Task` or results. Two methods that share a type belong to one group. If the methods fall into groups that share no domain type — `findCustomer(CustomerId)` and `saveCustomer(Customer)` beside `priceOf(Sku): Price` — the port serves unrelated concepts and is two ports. A repository whose `save`, `findById`, `findAll` and `findByCustomer` all name its aggregate is one group, however many finders it has. A method whose signature names no domain type cannot be judged by this test. A method count is never the criterion, and neither are the use cases that call a method: with one use case per task, every finder has its own caller, so caller groups measure the use cases, not the port. On the input side one input port per use case is the shape. A port that mirrors one implementation's methods (a header interface) stays with the review.

## Why it is wrong

- Consumers depend on the whole surface. A controller that only cancels orders still compiles against `placeOrder`, `applyDiscount`, and everything else — recompiled and re-reasoned about whenever any unrelated method changes.
- Use cases lose their boundaries. The input port is meant to be *one entry point for one use case*; a god port collapses many independent operations into one blob, so transaction scope, authorization, and input/output models blur together.
- It maps poorly onto the marker contract. [UseCase&lt;INPUT, OUTPUT&gt;](/marker/port-in/usecase.md) models a single `execute(input)` — one command/query in, one result out. A fat interface with a dozen unrelated methods can't honour that shape.
- Testing and mocking bloat: every test double must stub the entire interface.

## What forbids it

On the output side the type test is a rule: [An output port that serves unrelated concepts is two ports](/rule/hexagonal/dca-hex-022.md) (experimental) links each output port's methods by the domain types their signatures share and reports a port whose methods form more than one group, naming each group's methods and the types that hold it. A port with one method and a method naming no domain type pass. What it cannot see stays with the review: whether the one group is one purpose, and whether the port mirrors an implementation.

On the input side no rule counts methods, so a god port is a **design smell the naming rules make visible** rather than a mechanically blocked construct. It is forbidden by the intent of:

- [InputPort interfaces must end with 'InputPort'](/rule/naming/dca-nam-003.md) — each use case gets its *own* named `*InputPort`, not a shared service interface.
- [Application layer InputPort implementations must end with 'UseCase'](/rule/naming/dca-nam-001.md) — one `*UseCase` implements one `*InputPort`, reinforcing one-operation-per-port.

## Do instead

**Split along the concept groups.** Each group becomes a port named for its concept in the application's language, implemented by the same or another adapter; a use case depends only on the ports whose concepts it needs.

On the input side: one input port per use case, each extending `UseCase<Command|Query, Result>` with a single `execute`. A controller depends only on the ports for the operations it actually triggers.

`PlaceOrderInputPort`, `CancelOrderInputPort`, `AddItemInputPort` — each with its own `*UseCase` implementation, command/query, and result.

- [Recipe: add a use case](/recipe/add-a-use-case.md) · [Template: use case](/template/use-case.md)

## Anchors

- Markers: [InputPort](/marker/port-in/inputport.md) · [OutputPort](/marker/port-out/outputport.md) · [UseCase&lt;INPUT, OUTPUT&gt;](/marker/port-in/usecase.md)
- Guide: [Port placement](/guide/quick-reference/port-placement.md) · [Layer rules](/guide/rules.md) · [Layer elements](/guide/elements.md)
