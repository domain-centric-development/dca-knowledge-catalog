---
type: Rule
id: DCA-TAC-032
title: A domain event lives in the package of the aggregate that raises it
rule: "The aggregate whose state change the event records owns it; the event sits beside the root that raises it, so the aggregate package shows what the aggregate does and what it announces. An event raised by two aggregates is two facts under one name."
constraint: A domain event lives in the package of the aggregate that raises it.
selects: "Concrete classes assignable to the domain-event role that the layout places in a domain layer, wherever in that layer they sit."
checks: "An aggregate package raises an event when one of its classes - nested classes included - calls a constructor of the event or a static method of the event that returns it; calls inside the event itself do not count, and only aggregate packages of the event's own model package count. Raised by one aggregate package, the event sits in it or below it; raised by two or more, it is reported; raised by none - built only by a domain service, say - it is not checked. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-032"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# A domain event lives in the package of the aggregate that raises it

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Concrete classes assignable to the domain-event role that the layout places in a domain layer, wherever in that layer they sit.

## Check

An aggregate package raises an event when one of its classes - nested classes included - calls a constructor of the event or a static method of the event that returns it; calls inside the event itself do not count, and only aggregate packages of the event's own model package count. Raised by one aggregate package, the event sits in it or below it; raised by two or more, it is reported; raised by none - built only by a domain service, say - it is not checked. An empty selection passes.

## .NET reading

**Selection.** Concrete types assignable to the domain-event role that the layout places in a domain layer, with their runtime type in the loaded assemblies.

**Check.** An event is raised by an aggregate package when a type there - its nested types, closures and state machines included - constructs it: a newobj of one of its constructors in the IL, or a call of a static method of the event that returns it. Constructions inside the event type itself do not count, and only aggregate packages of the event's own model package count. Raised by one aggregate package, the event sits in that package or below it; raised by two or more, it is reported; raised by none - only a domain service builds it, say - it is not checked and left to review. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement DomainEvent at the model level of a domain crate or below it (see DCA-TAC-028). The raisers are the items of the aggregate modules of the same crate: an item raises an event it constructs - a struct literal, a unit or tuple struct or a tuple-variant constructor (Event(..), Event::Variant(..), Event::Variant), or a call of an associated function of the event (Event::f(..)), read through resolved paths, the arguments of the std macros the suite reads included. Constructions in the event's own declaration and impl blocks do not count.

**Check.** An event raised by the items of exactly one aggregate module is declared in that module or below it; an event raised by the items of two or more aggregate modules is reported ("raised by the aggregates of several packages"); an event no aggregate module raises - only a domain service builds it, say - is not checked and left to review. Not seen: an event built through a generic parameter, a function outside the workspace or a macro the suite does not read. An empty selection passes.

## Implementation

The verbatim ArchUnit expression is in the evidence slice [Overview](/evidence/rule/tactical/dca-tac-032/overview.md); every helper it calls has a slice of its own, listed under *Evidence slices* below.

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)

## Evidence slices

- [Overview](/evidence/rule/tactical/dca-tac-032/overview.md)
- [`classesMatching`](/evidence/rule/tactical/dca-tac-032/classesmatching.md)
- [`fail`](/evidence/rule/tactical/dca-tac-032/fail.md)
- [C# expression](/evidence/rule/tactical/dca-tac-032/c-expression.md)
- [C# helper IntraClassCalls](/evidence/rule/tactical/dca-tac-032/c-helper-intraclasscalls.md)
