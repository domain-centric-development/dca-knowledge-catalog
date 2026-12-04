---
type: Rule
id: DCA-TAC-030
title: A type in one aggregate package is not used by another aggregate package
rule: "What one aggregate owns, another does not touch: the other aggregate is referenced by an identity, and an identity or a value two aggregates need belongs to both - it lives in the model package above them, the lowest common package. Domain services, read models, the application and the adapters span aggregates and may use any of them."
constraint: A type in one aggregate package is not used by another aggregate package.
selects: "Classes in an aggregate package: a sub-package directly below the model package of a domain layer, at any depth, that holds a concrete class assignable to the aggregate-root role."
checks: "No selected class depends - by field, method signature, call, constructor, inheritance, annotation or any other dependency the class file records - on a class of another aggregate package of the same model package; arrays count by their component type. Dependencies on the model package itself, on concept modules (sub-packages without an aggregate root) and on everything outside the model package pass. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-030"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# A type in one aggregate package is not used by another aggregate package

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Classes in an aggregate package: a sub-package directly below the model package of a domain layer, at any depth, that holds a concrete class assignable to the aggregate-root role.

## Check

No selected class depends - by field, method signature, call, constructor, inheritance, annotation or any other dependency the class file records - on a class of another aggregate package of the same model package; arrays count by their component type. Dependencies on the model package itself, on concept modules (sub-packages without an aggregate root) and on everything outside the model package pass. An empty selection passes.

## .NET reading

**Selection.** Types in an aggregate package: a sub-package directly below the model package of a domain layer, at any depth, that holds a concrete type assignable to the aggregate-root role.

**Check.** No selected type depends - by field, member signature, call, constructor, inheritance, attribute or any other dependency the assembly records - on a type of another aggregate package of the same model package. Dependencies on the model package itself, on concept modules (sub-packages without an aggregate root) and on everything outside the model package pass. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Modules in an aggregate module - a module directly below the model level of a domain crate (the crate root by default), at any depth, that declares a type implementing AggregateRoot.

**Check.** No selected module names - by a use, inside function bodies included, or a path in its items - an item of another aggregate module of the same model level. A re-export (a use that is not private) passes on a name and is not read. Names of the model level itself, of concept modules (modules below it without a root), of modules outside-model-modules names and of everything outside the model level pass. An empty selection passes.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-030",
        "A type in one aggregate package is not used by another aggregate package",
        "What one aggregate owns, another does not touch: the other aggregate is referenced"
            + " by an identity, and an identity or a value two aggregates need belongs to both"
            + " - it lives in the model package above them, the lowest common package. Domain"
            + " services, read models, the application and the adapters span"
            + " aggregates and may use any of them",
        arch -> {
          ModelPackages cut = new ModelPackages(arch);
          java.util.Set<String> violations = new java.util.TreeSet<>();
          for (JavaClass type :
              classesMatching(arch, c -> cut.aggregatePackage(c).isPresent())) {
            String from = cut.aggregatePackage(type).orElseThrow();
            type.getDirectDependenciesFromSelf().stream()
                .forEach(
                    dependency -> {
                      JavaClass target = dependency.getTargetClass().getBaseComponentType();
                      cut.aggregatePackage(target)
                          .filter(to -> !to.equals(from))
                          .ifPresent(
                              to ->
                                  violations.add(
                                      type.getName()
                                          + " in "
                                          + from
                                          + " uses "
                                          + target.getName()
                                          + " of the aggregate package "
                                          + to));
                    });
          }
          fail(
              "An aggregate package must not use a type of another aggregate package; move a"
                  + " type two aggregates need into the model package.",
              List.copyOf(violations));
        })
    .experimental()
    .selecting(
        "Classes in an aggregate package: a sub-package directly below the model package of a"
            + " domain layer, at any depth, that holds a concrete class assignable to the"
            + " aggregate-root role.")
    .checking(
        "No selected class depends - by field, method signature, call, constructor,"
            + " inheritance, annotation or any other dependency the class file records - on a"
            + " class of another aggregate package of the same model package; arrays count by"
            + " their component type. Dependencies on the model package itself, on concept"
            + " modules (sub-packages without an aggregate root) and on everything outside the"
            + " model package pass. An empty selection passes.",
        "move the type both aggregates need - an identity, a value - into the model package,"
            + " and reference the other aggregate by its identity only")
```

## Helpers

### `classesMatching`

```java
private static List<JavaClass> classesMatching(
    DcaArchitecture arch, Predicate<JavaClass> filter) {
  return arch.classes().stream().filter(filter).collect(Collectors.toList());
}
```

### `fail`

```java
private static void fail(String message, List<String> violations) {
  if (!violations.isEmpty()) {
    throw new DcaRuleViolation(message, violations);
  }
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-030",
    "A type in one aggregate package is not used by another aggregate package",
    "What one aggregate owns, another does not touch: the other aggregate is referenced by an identity, and an"
    + " identity or a value two aggregates need belongs to both - it lives in the model package above them,"
    + " the lowest common package. Domain services, read models, the application and the adapters span"
    + " aggregates and may use any of them",
    arch =>
    {
        var cut = CutOf(arch);
        var violations = new SortedSet<string>(StringComparer.Ordinal);
        foreach (var type in arch.Types.Where(t => !t.IsGenericParameter))
        {
            if (cut.AggregatePackage(type) is not { } from)
            {
                continue;
            }

            foreach (var target in type.Dependencies.Select(d => d.Target).Distinct())
            {
                if (cut.AggregatePackage(target) is { } to && to != from)
                {
                    violations.Add($"{type.FullName} in {from} uses {target.FullName} of the aggregate package {to}");
                }
            }
        }

        DcaRule.Fail(
            "An aggregate package must not use a type of another aggregate package; move a type two aggregates"
            + " need into the model package.",
            violations.ToList(),
            "move the type both aggregates need - an identity, a value - into the model package, and reference"
            + " the other aggregate by its identity only");
    })
    .Experimental()
    .Selecting(
        "Types in an aggregate package: a sub-package directly below the model package of a domain layer, at"
        + " any depth, that holds a concrete type assignable to the aggregate-root role.")
    .Checking(
        "No selected type depends - by field, member signature, call, constructor, inheritance, attribute or"
        + " any other dependency the assembly records - on a type of another aggregate package of the same"
        + " model package. Dependencies on the model package itself, on concept modules (sub-packages without"
        + " an aggregate root) and on everything outside the model package pass. An empty selection passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
