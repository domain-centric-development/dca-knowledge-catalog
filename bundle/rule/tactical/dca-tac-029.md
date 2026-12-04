---
type: Rule
id: DCA-TAC-029
title: An entity lives in the package of its aggregate root
rule: "An entity has no life outside its aggregate: the root guards its invariants and the repository loads and saves it with the root. Its place in the code says the same - the aggregate package of the root that holds it. An entity elsewhere reads as shared, and an entity two aggregates hold is one aggregate too many."
constraint: An entity lives in the package of its aggregate root.
selects: Non-interface classes assignable to the entity role but not to the aggregate-root role that the layout places in a domain model.
checks: "The owning root of an entity is the aggregate root whose instance state holds it - through a field's type, arrays or generic arguments, directly or through other entities it holds. An entity held by roots of one aggregate package sits in that package or below it; an entity held by roots of two or more aggregate packages is reported; an entity no root holds sits in an aggregate package - a sub-package of the model package that holds an aggregate root. Roots that sit directly in the model package hold nothing for this rule. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-029"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# An entity lives in the package of its aggregate root

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Non-interface classes assignable to the entity role but not to the aggregate-root role that the layout places in a domain model.

## Check

The owning root of an entity is the aggregate root whose instance state holds it - through a field's type, arrays or generic arguments, directly or through other entities it holds. An entity held by roots of one aggregate package sits in that package or below it; an entity held by roots of two or more aggregate packages is reported; an entity no root holds sits in an aggregate package - a sub-package of the model package that holds an aggregate root. Roots that sit directly in the model package hold nothing for this rule. An empty selection passes.

## .NET reading

**Selection.** Non-interface types assignable to the entity role but not to the aggregate-root role that the layout places in a domain model.

**Check.** The owning root of an entity is the aggregate root whose instance state holds it - through a field's or property's type, arrays or generic arguments, directly or through other entities it holds. An entity held by roots of one aggregate package sits in that package or below it; an entity held by roots of two or more aggregate packages is reported; an entity no root holds sits in an aggregate package - a sub-package of the model package that holds an aggregate root. Roots that sit directly in the model package hold nothing for this rule. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement Entity but not AggregateRoot, declared at the model level of a domain crate or below it (the crate root by default, see DCA-TAC-028).

**Check.** The owning root of an entity is the root whose fields hold it - through a field's type and its generic arguments, directly or through other entities it holds. An entity held by roots of one aggregate module is declared in that module or below it; an entity held by roots of two or more aggregate modules is reported; an entity no root holds is declared in an aggregate module - a module directly below the model level that holds a root. Roots declared at the model level itself hold nothing for this rule. An empty selection passes.

## Implementation

The verbatim ArchUnit expression is in the evidence slice [Overview](/evidence/rule/tactical/dca-tac-029/overview.md); every helper it calls has a slice of its own, listed under *Evidence slices* below.

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)

## Evidence slices

- [Overview](/evidence/rule/tactical/dca-tac-029/overview.md)
- [`classesMatching`](/evidence/rule/tactical/dca-tac-029/classesmatching.md)
- [`isConcreteNonRootEntity`](/evidence/rule/tactical/dca-tac-029/isconcretenonrootentity.md)
- [`nonRootEntities`](/evidence/rule/tactical/dca-tac-029/nonrootentities.md)
- [`fail`](/evidence/rule/tactical/dca-tac-029/fail.md)
- [`TypeInspection.instanceFields`](/evidence/rule/tactical/dca-tac-029/typeinspection-instancefields.md)
- [`TypeInspection.involvedTypes`](/evidence/rule/tactical/dca-tac-029/typeinspection-involvedtypes.md)
- [`TypeInspection.collect`](/evidence/rule/tactical/dca-tac-029/typeinspection-collect.md)
- [`TypeInspection.typeArgumentBindings`](/evidence/rule/tactical/dca-tac-029/typeinspection-typeargumentbindings.md)
- [`TypeInspection.variableKey`](/evidence/rule/tactical/dca-tac-029/typeinspection-variablekey.md)
- [C# expression](/evidence/rule/tactical/dca-tac-029/c-expression.md)
