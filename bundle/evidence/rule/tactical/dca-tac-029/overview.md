---
type: Reference
title: An entity lives in the package of its aggregate root — Overview
tags: [reference]
evidence_for: /rule/tactical/dca-tac-029.md
---

[Full node and context](/rule/tactical/dca-tac-029.md). This is an evidence excerpt; retain the parent selection and caveats.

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

```java
DcaRule.check(
        "DCA-TAC-029",
        "An entity lives in the package of its aggregate root",
        "An entity has no life outside its aggregate: the root guards its invariants and the"
            + " repository loads and saves it with the root. Its place in the code says the"
            + " same - the aggregate package of the root that holds it. An entity elsewhere"
            + " reads as shared, and an entity two aggregates hold is one aggregate too many",
        arch -> {
          ModelPackages cut = new ModelPackages(arch);
          DcaMarkers markers = arch.layout().markers();
          java.util.Map<JavaClass, java.util.Set<String>> holders = new java.util.HashMap<>();
          for (JavaClass root :
              classesMatching(arch, c -> ModelPackages.isAggregateRoot(c, markers))) {
            Optional<String> rootPackage = cut.subPackage(root);
            if (rootPackage.isEmpty() || cut.inModelPackageItself(root)) {
              continue;
            }
            java.util.Deque<JavaClass> open = new java.util.ArrayDeque<>(List.of(root));
            java.util.Set<JavaClass> seen = new java.util.HashSet<>();
            while (!open.isEmpty()) {
              JavaClass holder = open.pop();
              if (!seen.add(holder)) {
                continue;
              }
              for (JavaField field : TypeInspection.instanceFields(holder)) {
                for (JavaClass involved : TypeInspection.involvedTypes(field, holder)) {
                  if (isConcreteNonRootEntity(involved, markers) && !involved.isInterface()) {
                    holders
                        .computeIfAbsent(involved, k -> new java.util.TreeSet<>())
                        .add(rootPackage.get());
                    open.push(involved);
                  }
                }
              }
            }
          }
          List<String> violations = new ArrayList<>();
          for (JavaClass entity : nonRootEntities(arch)) {
            if (entity.isInterface() || cut.modelPackage(entity).isEmpty()) {
              continue;
            }
            java.util.Set<String> owners = holders.getOrDefault(entity, java.util.Set.of());
            Optional<String> own = cut.subPackage(entity);
            if (owners.size() > 1) {
              violations.add(
                  entity.getName()
                      + " is held by the aggregates of several packages: "
                      + String.join(", ", owners));
            } else if (owners.size() == 1) {
              String owner = owners.iterator().next();
              if (!own.map(owner::equals).orElse(false)) {
                violations.add(
                    entity.getName()
                        + " is held by the aggregate root in "
                        + owner
                        + " but sits in "
                        + entity.getPackageName());
              }
            } else if (cut.aggregatePackage(entity).isEmpty()) {
              violations.add(
                  entity.getName()
                      + " is held by no aggregate root and sits in "
                      + entity.getPackageName()
                      + ", which holds no aggregate root");
            }
          }
          fail(
              "Every entity must live in the aggregate package of the root that holds it.",
              violations.stream().sorted().toList());
        })
    .experimental()
    .selecting(
        "Non-interface classes assignable to the entity role but not to the aggregate-root"
            + " role that the layout places in a domain model.")
    .checking(
        "The owning root of an entity is the aggregate root whose instance state holds it -"
            + " through a field's type, arrays or generic arguments, directly or through"
            + " other entities it holds. An entity held by roots of one aggregate package"
            + " sits in that package or below it; an entity held by roots of two or more"
            + " aggregate packages is reported; an entity no root holds sits in an aggregate"
            + " package - a sub-package of the model package that holds an aggregate root."
            + " Roots that sit directly in the model package hold nothing for this rule. An"
            + " empty selection passes.",
        "move the entity into the package of the aggregate root that holds it; an entity two"
            + " aggregates need is a sign of a missing aggregate or of a value")
```

## Helpers
