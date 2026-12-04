---
type: Decision
title: "Cutting the domain model: one package per aggregate"
tags: [decision, tactical, aggregate, package-structure]
review: draft
owner: DCA catalog maintainers
evidence: [/guide/package-structure.md, /guide/repository-vs-store.md, /guide/rules.md, /marker/tactical/aggregateroot.md, /marker/tactical/entity.md, /rule/tactical/dca-tac-028.md, /rule/tactical/dca-tac-029.md, /rule/tactical/dca-tac-030.md, /rule/tactical/dca-tac-031.md, /rule/tactical/dca-tac-032.md, /rule/tactical/dca-tac-033.md, /rule/tactical/dca-tac-034.md, /decision/reading-an-aggregate.md]
---

The domain model package of a context is always cut into one sub-package per aggregate. There is no size from which
the cut starts: a threshold is a judgement call that two developers or two agents make differently, and the cut costs
nothing in a small model.

## The discriminator — aggregate or concept module

Ask first whether a cluster of types is an aggregate. Four criteria, all must hold:

1. **Identity** — one identity for its whole life, independent of where it lies.
2. **Lifecycle by commands** — created, changed or ended by operations of the domain, each a method of the root.
3. **Invariants on change** — a rule spanning its parts must hold after every change.
4. **Its own transaction** — it can be changed alone, without another aggregate in the same transaction.

All four → an **aggregate package** `model/<aggregate>/` with the root, the root's entities, the values only it
uses, its factories, the domain events it raises, the specifications over it and its domain exceptions; its
repository is an output port in the application. One missing → the values go into the aggregate that uses them, into `model/`
when two or more aggregates use them, or — a cluster no aggregate owns — into a **concept module** `model/<concept>/`
named in the ubiquitous language.

A concept module is the exception, not the default. Three signs that one hides a missed aggregate:

- it holds state that is loaded, changed and written back as a whole — a store method that replaces a whole state is a
  repository's `save` without the aggregate;
- one concept is written through more than one port;
- the rule that must hold on a change sits in a use case, not in the model.

## Options

| | Flat `model/` | `model/` cut per aggregate |
|---|---|---|
| Finding an aggregate | by name, among every type of the context | one package: root, entities, its values, its exceptions |
| Shared values | invisible — everything sits side by side | visible — they sit in `model/`, above the aggregates |
| Cross-aggregate use | only field rules see it | a package dependency a rule reports |
| Small model | fewer folders | one more folder per aggregate |
| Determinism | when to split is a judgement call | one shape from the first aggregate on |

**One package per aggregate, not per concept cluster.** Some samples group several aggregates of one subject in one
package (a forum holding its discussions and posts). DCA does not: which aggregates form a cluster is a judgement,
"one root, one package" has one answer.

**Default: always cut.** The common published DDD reference implementations cut the same way — one package or folder
per aggregate, shared values in the common package above, no size threshold. Evans' modules are concepts of the
language; the aggregate is the default module and a concept module the exception for values that belong to none.

## Placement

| Type | Package |
|---|---|
| aggregate root | `model/<aggregate>/`, one root per package |
| entity | the package of the root that holds it |
| value only one aggregate uses | that aggregate's package |
| value or identity two or more aggregates use | `model/` — the lowest common package, never a `shared/` folder |
| domain exception two or more aggregates raise | `model/` itself |
| value every context uses | the shared kernel |
| factory of one aggregate | that aggregate's package; one building from several aggregates is a domain service |
| domain event | the package of the aggregate whose types construct it — no separate `event/` package |
| specification over one aggregate | that aggregate's package; one over two aggregates is a domain service |
| generic specification combinators (and, or, not) | building blocks, not the domain model |
| process manager | its tracker is an aggregate of its own, `model/<process>/`; a use case drives it |
| repository interface | an output port in the application — deliberately not in the aggregate package |
| domain service, read model | `service/`, `readmodel/` beside the model; a read model reads an aggregate through getters returning values |
| integration event | the context's `events/` (or `api/`) segment |

## Consequences

- One aggregate package never uses another: the other aggregate is referenced by its identity, and that identity
  lives in `model/`. This is the package-level complement of holding other aggregates by id only.
- `model/` points down into no sub-package; a "shared" type that needs one aggregate's type belongs to that aggregate.
- Domain services, read models, the application and the adapters span aggregates and may import any aggregate
  package.
- Java packages are lowercase singular (`model/order/`), .NET namespaces plural PascalCase (`Model.Orders`) so the
  type `Order` stays unqualified. In Rust and Python the domain crate or package root is the model level: an
  aggregate is a module at it (`order.rs` / `order.py`, a folder once it grows), shared items sit at the root.
- A concept module that grows large and brings its own language is a candidate for a context of its own.
- Whether a concept module is a missed aggregate is a review question; the rules below see packages and roles,
  not lifecycles.

## Anchors

- Rules (experimental): [Every aggregate root lives in a package of its own below the model package](/rule/tactical/dca-tac-028.md) · [An entity lives in the package of its aggregate root](/rule/tactical/dca-tac-029.md) · [A type in one aggregate package is not used by another aggregate package](/rule/tactical/dca-tac-030.md) · [The model package itself depends on no aggregate or concept sub-package](/rule/tactical/dca-tac-031.md) · [A domain event lives in the package of the aggregate that raises it](/rule/tactical/dca-tac-032.md) · [A specification over one aggregate lives in that aggregate's package](/rule/tactical/dca-tac-033.md) · [A factory of an aggregate lives in that aggregate's package](/rule/tactical/dca-tac-034.md)
- Markers: [AggregateRoot&lt;T, ID&gt;](/marker/tactical/aggregateroot.md) · [Entity&lt;T, ID&gt;](/marker/tactical/entity.md)
- Guide: [Package structure](/guide/package-structure.md) · [Repository vs. Store](/guide/repository-vs-store.md) · [Layer rules](/guide/rules.md)
- Related decisions: [Aggregate boundary](/decision/aggregate-boundary-size.md) · [Repository vs Store](/decision/repository-vs-store.md) · [Reading an aggregate](/decision/reading-an-aggregate.md)
- Templates: [Aggregate root](/template/aggregate-root.md) · [Entity](/template/entity.md)
