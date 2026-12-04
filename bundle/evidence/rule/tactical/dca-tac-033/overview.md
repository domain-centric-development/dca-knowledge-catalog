---
type: Reference
title: A specification over one aggregate lives in that aggregate's package — Overview
tags: [reference]
evidence_for: /rule/tactical/dca-tac-033.md
---

[Full node and context](/rule/tactical/dca-tac-033.md). This is an evidence excerpt; retain the parent selection and caveats.

# A specification over one aggregate lives in that aggregate's package

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Non-interface classes assignable to the specification role or named *Specification (the selection of DCA-ADV-017) that the layout places in a domain layer.

## Check

The specification is over the aggregate roots that appear in the parameter types of the methods it declares or in the type arguments of the types it extends or implements, at any generic depth. Over the roots of exactly one aggregate package of its own model package, it sits in that package or below it; over two or more, or over none, it is not checked. An empty selection passes.

## .NET reading

**Selection.** Non-interface types that the layout places in a domain layer and that are assignable to the configured specification role or whose simple name ends with Specification, the role's own type and a type named exactly Specification excluded, with their runtime type in the loaded assemblies.

**Check.** A specification is over the aggregate roots that appear - themselves, in arrays or as generic arguments at any depth - as the type of a parameter of a method it declares, or as a type argument of a generic base type or interface it extends or implements; only roots of its own model package, mapped to their aggregate package. Over one aggregate package, the specification sits in that package or below it; over two or more - a domain service - or over none, it is not checked. Generic combinators take no root and are never over anything. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Specifications - types that implement Specification or whose name ends with the specification suffix (Specification by default), as DCA-ADV-017 - at the model level of a domain crate or below it.

**Check.** The aggregates a specification is over are the roots that appear - through references and generic arguments - as the type of a parameter of a method of its impl blocks, or as a type argument of a trait it implements (impl Specification<Order>), mapped to their aggregate module. Over exactly one aggregate module: the specification is declared in that module or below it. Over two or more, or over none (a generic combinator such as and, or, not): not checked - a specification over two aggregates is a domain service, left to review. An empty selection passes.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-033",
        "A specification over one aggregate lives in that aggregate's package",
        "A specification is a rule about one aggregate's state; it belongs to that aggregate as"
            + " much as its invariants do. A specification over two aggregates takes both and is"
            + " a domain service",
        arch -> {
          ModelPackages cut = new ModelPackages(arch);
          DcaMarkers markers = arch.layout().markers();
          DescribedPredicate<JavaClass> isSpecification =
              AdvancedPatternRules.specifications(markers, arch.layout().specificationSuffix());
          List<String> violations = new ArrayList<>();
          for (JavaClass spec :
              classesMatching(
                  arch,
                  c -> isSpecification.test(c) && cut.modelPackageOfLayer(c).isPresent())) {
            java.util.Set<JavaClass> subjects = new java.util.LinkedHashSet<>();
            for (JavaMethod method : spec.getMethods()) {
              if (method.getModifiers().contains(JavaModifier.SYNTHETIC)
                  || method.getModifiers().contains(JavaModifier.BRIDGE)) {
                continue;
              }
              method
                  .getParameterTypes()
                  .forEach(t -> subjects.addAll(TypeInspection.involvedTypes(t)));
            }
            spec.getInterfaces().forEach(t -> subjects.addAll(TypeInspection.involvedTypes(t)));
            spec.getSuperclass()
                .ifPresent(t -> subjects.addAll(TypeInspection.involvedTypes(t)));
            placeWithTheOneAggregate(
                cut, markers, spec, subjects, "is a specification over", violations);
          }
          fail(
              "Every specification over one aggregate must live in that aggregate's package.",
              violations.stream().sorted().toList());
        })
    .experimental()
    .selecting(
        "Non-interface classes assignable to the specification role or named *Specification"
            + " (the selection of DCA-ADV-017) that the layout places in a domain layer.")
    .checking(
        "The specification is over the aggregate roots that appear in the parameter types of"
            + " the methods it declares or in the type arguments of the types it extends or"
            + " implements, at any generic depth. Over the roots of exactly one aggregate"
            + " package of its own model package, it sits in that package or below it; over"
            + " two or more, or over none, it is not checked. An empty selection passes.",
        "move the specification into the package of the aggregate it tests")
```

## Helpers
