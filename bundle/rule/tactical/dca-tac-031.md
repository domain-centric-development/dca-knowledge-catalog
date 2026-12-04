---
type: Rule
id: DCA-TAC-031
title: The model package itself depends on no aggregate or concept sub-package
rule: The model package holds what several aggregates share; the sub-packages build on it. A shared type that reaches down into one aggregate or concept module is not shared - it belongs to that package - and the dependency runs in a circle through the model.
constraint: The model package itself depends on no aggregate or concept sub-package.
selects: Classes that sit directly in the model package of a domain layer - not in a sub-package of it.
checks: "No selected class depends - by any dependency the class file records, arrays by their component type - on a class in a sub-package of its own model package, whether that sub-package holds an aggregate root or not. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-031"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# The model package itself depends on no aggregate or concept sub-package

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Classes that sit directly in the model package of a domain layer - not in a sub-package of it.

## Check

No selected class depends - by any dependency the class file records, arrays by their component type - on a class in a sub-package of its own model package, whether that sub-package holds an aggregate root or not. An empty selection passes.

## .NET reading

**Selection.** Types that sit directly in the model package of a domain layer - not in a sub-package of it.

**Check.** No selected type depends - by any dependency the assembly records - on a type in a sub-package of its own model package, whether that sub-package holds an aggregate root or not. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** The model level of every domain crate itself - the crate root (lib.rs) by default, or the module model-module names - not the modules below it.

**Check.** The module names - by a private use, inside function bodies included, or a path in its items - no item of a module below it, whether that module holds a root or not; modules outside-model-modules names are not part of the model and pass. Its mod declarations and its re-exports (pub mod, pub use, pub(crate) use) pass: in Rust the crate root declares its modules and re-exports what callers need. An empty selection passes.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-031",
        "The model package itself depends on no aggregate or concept sub-package",
        "The model package holds what several aggregates share; the sub-packages build on it."
            + " A shared type that reaches down into one aggregate or concept module is not"
            + " shared - it belongs to that package - and the dependency runs in a circle"
            + " through the model",
        arch -> {
          ModelPackages cut = new ModelPackages(arch);
          java.util.Set<String> violations = new java.util.TreeSet<>();
          for (JavaClass type : classesMatching(arch, cut::inModelPackageItself)) {
            type.getDirectDependenciesFromSelf()
                .forEach(
                    dependency -> {
                      JavaClass target = dependency.getTargetClass().getBaseComponentType();
                      cut.subPackage(target)
                          .filter(
                              sub ->
                                  cut.modelPackage(type)
                                      .map(m -> sub.startsWith(m + "."))
                                      .orElse(false))
                          .ifPresent(
                              sub ->
                                  violations.add(
                                      type.getName()
                                          + " uses "
                                          + target.getName()
                                          + " of the sub-package "
                                          + sub));
                    });
          }
          fail(
              "The model package must not depend on its sub-packages; move the type into the"
                  + " sub-package it serves or the shared type up into the model package.",
              List.copyOf(violations));
        })
    .experimental()
    .selecting(
        "Classes that sit directly in the model package of a domain layer - not in a"
            + " sub-package of it.")
    .checking(
        "No selected class depends - by any dependency the class file records, arrays by"
            + " their component type - on a class in a sub-package of its own model package,"
            + " whether that sub-package holds an aggregate root or not. An empty selection"
            + " passes.",
        "move the type into the sub-package it serves, or move the type it uses up into the"
            + " model package")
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
    "DCA-TAC-031",
    "The model package itself depends on no aggregate or concept sub-package",
    "The model package holds what several aggregates share; the sub-packages build on it. A shared type that"
    + " reaches down into one aggregate or concept module is not shared - it belongs to that package - and the"
    + " dependency runs in a circle through the model",
    arch =>
    {
        var cut = CutOf(arch);
        var violations = new SortedSet<string>(StringComparer.Ordinal);
        foreach (var type in arch.Types.Where(t => !t.IsGenericParameter && cut.InModelPackageItself(t)))
        {
            var model = cut.ModelPackage(type)!;
            foreach (var target in type.Dependencies.Select(d => d.Target).Distinct())
            {
                if (cut.SubPackage(target) is { } sub && sub.StartsWith(model + ".", StringComparison.Ordinal))
                {
                    violations.Add($"{type.FullName} uses {target.FullName} of the sub-package {sub}");
                }
            }
        }

        DcaRule.Fail(
            "The model package must not depend on its sub-packages; move the type into the sub-package it serves"
            + " or the shared type up into the model package.",
            violations.ToList(),
            "move the type into the sub-package it serves, or move the type it uses up into the model package");
    })
    .Experimental()
    .Selecting(
        "Types that sit directly in the model package of a domain layer - not in a sub-package of it.")
    .Checking(
        "No selected type depends - by any dependency the assembly records - on a type in a sub-package of its"
        + " own model package, whether that sub-package holds an aggregate root or not. An empty selection"
        + " passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
