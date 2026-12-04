---
type: Section
title: Cutting the domain model
chapter: Java Package Structure
source: guide
resource: dca-guide/architecture/package-structure.md
tags: [guide, section]
---

`domain/model/` is always cut into one sub-package per aggregate. Not from a size on: a threshold is a judgement call
two developers — or two agents — make differently, and the cut costs nothing in a small model. A model with one
aggregate has one sub-package.

```text
{context}/domain/
├── model/                     values and exceptions two or more aggregates use — the lowest common package, never a shared/ folder
│   ├── {Term}Id.java          an identity another aggregate refers to
│   ├── {aggregate}/           AGGREGATE PACKAGE: everything that serves one aggregate
│   │   ├── {Aggregate}.java               the root
│   │   ├── {Entity}.java                  its entities
│   │   ├── {Value}.java                   the values only it uses
│   │   ├── {Aggregate}Factory.java        its factory
│   │   ├── {Aggregate}{Happened}.java     the domain events it raises
│   │   ├── {Rule}Specification.java       specifications over it
│   │   └── {Aggregate}...Exception.java   its domain exceptions
│   ├── {process}/             a process manager's tracker — an aggregate when it passes the test (the usual case)
│   ├── {other-aggregate}/     one package per aggregate root
│   └── {concept}/             CONCEPT MODULE: a cluster of values no aggregate owns, named in the ubiquitous language
├── service/                   domain services — span aggregates by definition
└── readmodel/                 read models
```

There is no separate domain `event/` package: an event is a fact about one aggregate's change and sits beside the
root that raises it. What crosses the context's boundary is an integration event in the context's `events/` (or
`api/`) segment, not here.

**One package per aggregate, never one per concept cluster.** Some published samples group several aggregates that
belong to one subject in one package — a forum package holding the forum, its discussions and their posts, each an
aggregate. DCA does not: which aggregates form a "cluster" is a judgement two developers, or two agents, make
differently, while "one root, one package" has one answer. The aggregates of one subject sit side by side under
`model/` and refer to each other by identity.

### Aggregate or concept module — the test comes first

The cut starts with the question that decides between a repository and a store: **is the cluster an aggregate?**
Four criteria, all must hold:

1. **Identity** — it keeps one identity for its whole life, independent of where it lies.
2. **Lifecycle by commands** — it is created, changed or ended by operations of the domain, each a method of the root.
3. **Invariants on change** — a rule spanning its parts must hold after every change.
4. **Its own transaction** — it can be changed alone, without another aggregate in the same transaction.

A cluster that passes is an **aggregate package**: a root, a repository, its entities and the values only it uses. A
**concept module** is only for values that fail the test — a calculation's inputs and outputs, a vocabulary, a
format. Three signs that a concept module hides a missed aggregate:

- it holds state that is loaded, changed and written back as a whole — a store method that replaces a whole state is a
  repository's `save` without the aggregate;
- one concept is written through more than one port;
- the rule that must hold on a change sits in a use case instead of the model.

In a context with a lot of process state most clusters look like value modules at first; asked the four questions,
several turn out to be aggregates. Ask before you name a concept module.

### Where a type goes

| Type | Package |
|---|---|
| aggregate root | its own `model/<aggregate>/` — never two roots in one package, never a root directly in `model/` |
| entity | the package of the aggregate root that holds it |
| value only one aggregate uses | that aggregate's package |
| value or identity two or more aggregates use | `model/` itself |
| value cluster no aggregate owns (failed the test above) | `model/<concept>/`, named in the ubiquitous language |
| value every context uses | the shared kernel — rare and coordinated |
| domain exception | the package of the aggregate whose rule it names |
| domain exception two or more aggregates raise | `model/` itself, like a shared value; its base type comes from the building blocks |
| factory of one aggregate | that aggregate's package; a factory that builds from several aggregates is a domain service |
| domain event | the package of the aggregate that raises it — the aggregate whose types construct it |
| specification over one aggregate | that aggregate's package; one over two aggregates takes both and is a domain service |
| generic specification combinators (and, or, not, allOf, anyOf) | building blocks, not domain — no package of the model |
| process manager | its tracker is an aggregate of its own, `model/<process>/`, when it passes the aggregate test — identity (the process id), a lifecycle of steps, an invariant such as no step twice or no completion before the last step; a mere log of steps queried later is a store; the executive is a use case that drives it from events ([A process that spans several transactions](/guide/integration-patterns/a-process-that-spans-several-transactions.md)) |
| repository interface | an output port in `application/shared/` — not in the aggregate package |
| domain service, read model | `service/`, `readmodel/` — beside the model, they span aggregates |
| integration event | the context's `events/` (or `api/`) segment — the published contract |

One aggregate package does not use another: the other aggregate is referenced by its identity, and an identity two
aggregates need lives in `model/`. `model/` itself points down into no sub-package — a "shared" type that needs one
aggregate's type belongs to that aggregate. Domain services, read models, the application and the adapters span
aggregates and may use any of them. A read model reads an aggregate through getters that return values.

**The repository stays in the application.** Most reference implementations put the repository interface into the
aggregate's package. DCA keeps it an output port in `application/shared/`: loading and saving is what the application
asks of the outside world, and the domain model stays free of every question about storage. This is a deliberate
difference, not an oversight.

**Why.** The package shows the consistency boundary the transaction keeps: a reader finds an aggregate, its entities
and its rules in one place, and a type that two aggregates share shows itself by sitting above them. The reference
implementations DDD practitioners publish cut the same way — one package or folder per aggregate, shared values in the
common package above. Evans' modules are concepts of the language; an aggregate is the default module, a concept
module the exception for values that belong to none. A concept module that grows large and brings its own language is
a candidate for a context of its own.

### In each language

| | Java | .NET | Rust | Python |
|---|---|---|---|---|
| model level | `order/domain/model/` | `Order/Domain/Model/` (namespace `….Order.Domain.Model`) | the domain crate root (`lib.rs`) | the domain package (`order/domain/__init__.py`) |
| aggregate | `order/domain/model/order/` | `Order/Domain/Model/Orders/` | a module at the crate root: `order.rs`, a folder `order/` once it grows | a module at the domain package: `order.py`, a package `order/` once it grows |
| shared identity | `order/domain/model/OrderId.java` | `Order/Domain/Model/OrderId.cs` | at the crate root, or a concept module re-exported from it | in `__init__.py` or a concept module beside the aggregates |

Java, Rust and Python name the aggregate package in the singular (`model/order`); .NET takes the plural. Java and
Python packages are lowercase, .NET namespaces PascalCase, Rust modules snake_case. In .NET a namespace with the same
name as a type in it (`Model.Order.Order`) forces every caller outside it to qualify the type; the aggregate namespace
takes the plural (`Model.Orders`), for every aggregate alike.

In Rust and Python the domain crate or package already is the model: a separate `model` module would only add a
level. An aggregate is a module at its root — a file while it is small, a folder when its events, specifications or
factory join it; the switch changes no caller. Modules beside the aggregates that are not part of the cut (domain
services, read models) are named in the rule suite's configuration (Rust `outside-model-modules`). A project that does
keep a `model` module names it (Rust `model-module`, Python `[tool.dca] model`).

### Rules

Seven experimental rules hold the cut, by the roles and the configured model level: `DCA-TAC-028` (every root in a
package of its own below the model package), `DCA-TAC-029` (an entity in the package of the root that holds it),
`DCA-TAC-030` (no use between aggregate packages), `DCA-TAC-031` (the model package depends on no sub-package),
`DCA-TAC-032` (a domain event in the package of the aggregate whose types construct it), `DCA-TAC-033` (a
specification over one aggregate in its package) and `DCA-TAC-034` (a factory of one aggregate in its package).
Whether a concept module is a missed aggregate is a review question; no rule sees it.

## Related mentions (heuristic)

- [Factory](/marker/tactical/factory.md)
- [Specification<T>](/marker/tactical/specification.md)
