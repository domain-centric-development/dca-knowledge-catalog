---
type: Rule
id: DCA-TAC-028
title: Every aggregate root lives in a package of its own below the model package
rule: "The model package is cut along the consistency boundaries: one sub-package per aggregate holds its root, its entities, the values only it uses, its factories, its domain events, the specifications over it and its domain exceptions. A reader finds an aggregate by its package, and what belongs to two aggregates shows itself by sitting above them. Two roots in one package, or a root loose in the model package, blur the boundary the transaction keeps."
constraint: Every aggregate root lives in a package of its own below the model package.
selects: "Concrete classes assignable to the aggregate-root role that the layout places in a domain model - the configured model sub-package of a domain layer, at any depth. A root outside the domain model is not selected."
checks: "No selected root sits directly in its model package, and no two roots share the sub-package directly below the model package - their aggregate package. A root deeper inside its aggregate package belongs to that package. Roots of different contexts never share a model package. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-028"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# Every aggregate root lives in a package of its own below the model package

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Concrete classes assignable to the aggregate-root role that the layout places in a domain model - the configured model sub-package of a domain layer, at any depth. A root outside the domain model is not selected.

## Check

No selected root sits directly in its model package, and no two roots share the sub-package directly below the model package - their aggregate package. A root deeper inside its aggregate package belongs to that package. Roots of different contexts never share a model package. An empty selection passes.

## .NET reading

**Selection.** Concrete types assignable to the aggregate-root role that the layout places in a domain model - the configured model segment of a domain layer, at any depth. A root outside the domain model is not selected.

**Check.** No selected root sits directly in its model package, and no two roots share the sub-package directly below the model package - their aggregate package. A root deeper inside its aggregate package belongs to that package. Roots of different contexts never share a model package. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement AggregateRoot at the model level of a domain crate or below it. The model level is the crate root by default - an aggregate is a module at the crate root, a file or a folder, and what several aggregates share sits in lib.rs - or the module [workspace.metadata.dca] model-module names (model-module = "model": crate::model). Modules directly below the model level that outside-model-modules names (none by default) - domain services, read models, gateways - and everything below them are not part of the model and not selected.

**Check.** No selected root is declared at the model level itself, and no two roots share the module directly below the model level - their aggregate module (crate::<aggregate>, a file, a folder or an inline mod). A root deeper inside its aggregate module belongs to it. Each domain crate has its own model level. An empty selection passes.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-028",
        "Every aggregate root lives in a package of its own below the model package",
        "The model package is cut along the consistency boundaries: one sub-package per"
            + " aggregate holds its root, its entities, the values only it uses, its factories, its"
            + " domain events, the specifications over it and its domain exceptions. A reader finds an aggregate by its package, and what belongs to two"
            + " aggregates shows itself by sitting above them. Two roots in one package, or a"
            + " root loose in the model package, blur the boundary the transaction keeps",
        arch -> {
          ModelPackages cut = new ModelPackages(arch);
          DcaMarkers markers = arch.layout().markers();
          List<String> violations = new ArrayList<>();
          java.util.Map<String, List<String>> rootsByPackage = new java.util.TreeMap<>();
          for (JavaClass root :
              classesMatching(arch, c -> ModelPackages.isAggregateRoot(c, markers))) {
            if (cut.inModelPackageItself(root)) {
              violations.add(
                  root.getName()
                      + " sits directly in the model package "
                      + root.getPackageName());
            } else {
              cut.subPackage(root)
                  .ifPresent(
                      p ->
                          rootsByPackage
                              .computeIfAbsent(p, k -> new ArrayList<>())
                              .add(root.getName()));
            }
          }
          rootsByPackage.forEach(
              (pkg, roots) -> {
                if (roots.size() > 1) {
                  violations.add(
                      "the aggregate package "
                          + pkg
                          + " holds several aggregate roots: "
                          + roots.stream().sorted().collect(Collectors.joining(", ")));
                }
              });
          fail(
              "Every aggregate root must live in a package of its own below the model package.",
              violations.stream().sorted().toList());
        })
    .experimental()
    .selecting(
        "Concrete classes assignable to the aggregate-root role that the layout places in a"
            + " domain model - the configured model sub-package of a domain layer, at any"
            + " depth. A root outside the domain model is not selected.")
    .checking(
        "No selected root sits directly in its model package, and no two roots share the"
            + " sub-package directly below the model package - their aggregate package. A"
            + " root deeper inside its aggregate package belongs to that package. Roots of"
            + " different contexts never share a model package. An empty selection passes.",
        "move each aggregate root with its entities, the values only it uses, its factories,"
            + " its domain events, the specifications over it and its domain exceptions into a package of its own below the model package, named after the"
            + " aggregate")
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

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-028",
    "Every aggregate root lives in a package of its own below the model package",
    "The model package is cut along the consistency boundaries: one sub-package per aggregate holds its root,"
    + " its entities, the values only it uses, its factories, its domain events, the specifications over it and"
    + " its domain exceptions. A reader finds an aggregate by its"
    + " package, and what belongs to two aggregates shows itself by sitting above them. Two roots in one"
    + " package, or a root loose in the model package, blur the boundary the transaction keeps",
    arch =>
    {
        var cut = CutOf(arch);
        var violations = new List<string>();
        var rootsByPackage = new SortedDictionary<string, List<string>>(StringComparer.Ordinal);
        foreach (var root in arch.Types.Where(t => IsCutAggregateRoot(arch, t)))
        {
            if (cut.InModelPackageItself(root))
            {
                violations.Add($"{root.FullName} sits directly in the model package {root.Namespace?.FullName}");
            }
            else if (cut.SubPackage(root) is { } sub)
            {
                if (!rootsByPackage.TryGetValue(sub, out var roots))
                {
                    rootsByPackage[sub] = roots = new List<string>();
                }

                roots.Add(root.FullName);
            }
        }

        foreach (var (package, roots) in rootsByPackage.Where(e => e.Value.Count > 1))
        {
            violations.Add($"the aggregate package {package} holds several aggregate roots: "
                + string.Join(", ", roots.OrderBy(r => r, StringComparer.Ordinal)));
        }

        DcaRule.Fail(
            "Every aggregate root must live in a package of its own below the model package.",
            violations.OrderBy(v => v, StringComparer.Ordinal).ToList(),
            "move each aggregate root with its entities, the values only it uses, its factories, its domain events,"
            + " the specifications over it and its domain exceptions into a package of its own below the model package, named after the aggregate");
    })
    .Experimental()
    .Selecting(
        "Concrete types assignable to the aggregate-root role that the layout places in a domain model - the"
        + " configured model segment of a domain layer, at any depth. A root outside the domain model is not"
        + " selected.")
    .Checking(
        "No selected root sits directly in its model package, and no two roots share the sub-package directly"
        + " below the model package - their aggregate package. A root deeper inside its aggregate package"
        + " belongs to that package. Roots of different contexts never share a model package. An empty"
        + " selection passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
