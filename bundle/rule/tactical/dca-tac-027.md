---
type: Rule
id: DCA-TAC-027
title: "Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter"
rule: "A domain gateway only reads: it supplies a fact the model does not hold or a computation bound to a technology. A model method that needs it takes it as a parameter, so the dependency stands in the signature and the caller - a domain service or the use case - decides which implementation answers. A gateway held in a field makes the model stateful towards the outside and survives into every later call; a gateway looked up from a registry or built in place is a hidden dependency no signature shows. The service-locator form - a static registry the model asks for its services - is the one this rule rejects."
constraint: "Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter."
selects: "Non-interface classes anywhere under scan assignable to the aggregate-root, entity, value, factory or specification role, abstract ones included; a class that is itself assignable to the domain-gateway role is not selected."
checks: "A type assignable to the domain-gateway role (by default DomainGateway of the building blocks) appears in none of these places: a field the class declares, static ones included, through its type, arrays or generic arguments; the return type of a method the class declares, generic arguments included; a method the class calls on another type whose raw return type is a gateway - a registry or locator lookup; a field of another type the class reads whose raw type is a gateway; a constructor of a gateway implementation the class calls. A gateway taken as a constructor or method parameter and the calls made on it pass - a constructor that keeps it in a field is reported for the field. Inherited fields are reported on the class that declares them. A domain service and the application may use the gateway freely. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-027"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Non-interface classes anywhere under scan assignable to the aggregate-root, entity, value, factory or specification role, abstract ones included; a class that is itself assignable to the domain-gateway role is not selected.

## Check

A type assignable to the domain-gateway role (by default DomainGateway of the building blocks) appears in none of these places: a field the class declares, static ones included, through its type, arrays or generic arguments; the return type of a method the class declares, generic arguments included; a method the class calls on another type whose raw return type is a gateway - a registry or locator lookup; a field of another type the class reads whose raw type is a gateway; a constructor of a gateway implementation the class calls. A gateway taken as a constructor or method parameter and the calls made on it pass - a constructor that keeps it in a field is reported for the field. Inherited fields are reported on the class that declares them. A domain service and the application may use the gateway freely. An empty selection passes.

## .NET reading

**Selection.** Non-interface types below the root namespace - classes, records and structs, abstract ones included - assignable to the aggregate-root, entity, value, factory or specification role, with their runtime type in the loaded assemblies; a type that is itself assignable to the domain-gateway role is not selected.

**Check.** A type assignable to the domain-gateway role (by default IDomainGateway of the building blocks) appears in none of these places: a field or property the type declares, static ones included, through its type, arrays or generic arguments; the return type of a method the type declares, generic arguments included; a method or property getter the type calls on another type whose return type is a gateway - a registry or locator lookup; a field of another type the type reads whose type is a gateway; a constructor of a gateway implementation the type calls. The compiler-generated types nested in it - a lambda's closure, an async method's state machine - count as the type. A gateway taken as a constructor or method parameter and the calls made on it pass - a constructor that keeps it in a field or property is reported for the member. Inherited members are reported on the type that declares them. A domain service and the application may use the gateway freely. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement AggregateRoot, Entity, Value or Factory, and specifications (types that implement Specification or whose name ends with Specification); a type that itself implements DomainGateway is not selected. Read: their fields, through generic arguments and the type's bounds, the return types of their methods, and the paths their method bodies use as values - expression paths, called functions, struct literals - a name the body binds (a parameter, a let, a closure or match binding) shadowing an item of the same name.

**Check.** A type that names a trait carrying the DomainGateway role, or a type that implements one, appears in none of these places: a field; the return type of a method; a function or an associated function the body calls whose declared return type names a gateway - a registry or locator - an associated function of a trait included, called through the trait's path, <T as Trait>::f or a generic parameter bounded by the trait; a field the body reads from another value (ctx.rates, self.context.rates) whose type is known - a parameter or a local with its type written out, or a field of self - when that value's struct holds a gateway in the field; a static or a const the body reads whose type names a gateway; an implementation the body constructs (a struct literal, a unit or tuple struct, an associated function of the implementation). A gateway taken as a method parameter and the calls made on it pass. A domain service and the application may use the gateway freely. The model is synchronous (DCA-ONI-004): it can call only a gateway whose methods are synchronous - a hasher, a converter; an asynchronous gateway is awaited by a domain service, which hands the model the answer. Not seen: a method called on a value that returns a gateway, a field read from a value whose type is not written out (an unannotated local, a return value, a closure parameter) or from a generic parameter, a trait function whose return type names the gateway only through an associated type, and a gateway hidden behind a type alias.

## Implementation

The verbatim ArchUnit expression is in the evidence slice [Overview](/evidence/rule/tactical/dca-tac-027/overview.md); every helper it calls has a slice of its own, listed under *Evidence slices* below.

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).

## Related mentions (heuristic)

- [DomainGateway](/marker/tactical/domaingateway.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)

## Evidence slices

- [Overview](/evidence/rule/tactical/dca-tac-027/overview.md)
- [`classesMatching`](/evidence/rule/tactical/dca-tac-027/classesmatching.md)
- [`fieldDescription`](/evidence/rule/tactical/dca-tac-027/fielddescription.md)
- [`fail`](/evidence/rule/tactical/dca-tac-027/fail.md)
- [`TypeInspection.involvedTypes`](/evidence/rule/tactical/dca-tac-027/typeinspection-involvedtypes.md)
- [`TypeInspection.collect`](/evidence/rule/tactical/dca-tac-027/typeinspection-collect.md)
- [`TypeInspection.typeArgumentBindings`](/evidence/rule/tactical/dca-tac-027/typeinspection-typeargumentbindings.md)
- [`TypeInspection.variableKey`](/evidence/rule/tactical/dca-tac-027/typeinspection-variablekey.md)
- [C# expression](/evidence/rule/tactical/dca-tac-027/c-expression.md)
- [C# helper IntraClassCalls](/evidence/rule/tactical/dca-tac-027/c-helper-intraclasscalls.md)
