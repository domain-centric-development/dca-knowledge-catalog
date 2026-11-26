---
type: Rule
id: DCA-STR-012
title: At least one module owns a DCA layer
rule: "Without a discovered module root every rule that selects over the layers matches nothing and reports success over an empty model; a project without production code has no model to be empty, so it passes."
constraint: At least one module owns a DCA layer.
selects: "The packages of the imported classes, as a whole - no individual class is reported. A module root is any package that has a subpackage named after one of the configured layer segments, at any depth below the base package."
checks: "At least one module root was discovered. The rule says nothing about how many modules there should be or how they are cut; it only establishes that the layer-selecting rules have something to look at. It is the third guard of the same kind as an empty import and an undeclared bounded context. A project that holds no production code yet passes: there is no module to own a layer. A project holds none while every class imported below the base package is a program entry point - a top-level class that extends and implements nothing, declares no field and no nested type, takes no constructor parameter and whose only declared method is public static void main(String[]), annotations allowed. Once one production class is imported, the rule fails until a module root is discovered, so a layout that misses the existing code still fails."
enforced_by: "StrategicPatternRules#DCA-STR-012"
status: enforced
maturity: released
rule_set: strategic
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/StrategicPatternRules.java
tags: [strategic, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/StrategicPatternRules.cs
---

# At least one module owns a DCA layer

## Selection

The packages of the imported classes, as a whole - no individual class is reported. A module root is any package that has a subpackage named after one of the configured layer segments, at any depth below the base package.

## Check

At least one module root was discovered. The rule says nothing about how many modules there should be or how they are cut; it only establishes that the layer-selecting rules have something to look at. It is the third guard of the same kind as an empty import and an undeclared bounded context. A project that holds no production code yet passes: there is no module to own a layer. A project holds none while every class imported below the base package is a program entry point - a top-level class that extends and implements nothing, declares no field and no nested type, takes no constructor parameter and whose only declared method is public static void main(String[]), annotations allowed. Once one production class is imported, the rule fails until a module root is discovered, so a layout that misses the existing code still fails.

## .NET reading

**Selection.** The namespaces of the imported types, as a whole - no individual type is reported. A module root is any namespace that has a child namespace named after one of the configured layer segments, at any depth below the root namespace.

**Check.** At least one module root was discovered. The rule says nothing about how many modules there should be or how they are cut; it only establishes that the layer-selecting rules have something to look at. It is the third guard of the same kind as an empty import and an undeclared bounded context. A project that holds no production code yet passes: there is no module to own a layer. A project holds none while every type below the root namespace is a program entry point - the Program the compiler writes for top-level statements, or a top-level class that derives from nothing, declares no field, property or nested type and no constructor parameter and whose only method is a static Main, attributes allowed. Once one production type is imported, the rule fails until a module root is discovered, so a layout that misses the existing code still fails.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (graph-test).

**Selection.** The workspace members.

**Check.** At least one crate carries one of the layers in [package.metadata.dca]. A workspace that holds no production code yet passes: no crate has an item outside #[cfg(test)] in the module tree of its library or binary target, a program entry point aside - test-only crates, a library root that holds nothing but comments and test modules, and a binary crate (no library target) whose root declares no module and whose only item is fn main, are no production code. Once one such item exists, the rule fails until a layer is declared, so a workspace whose crates miss the declaration still fails.

## Implementation

```java
DcaRule.check(
        "DCA-STR-012",
        "At least one module owns a DCA layer",
        "Without a discovered module root every rule that selects over the layers matches"
            + " nothing and reports success over an empty model; a project without production"
            + " code has no model to be empty, so it passes",
        arch -> {
          if (!arch.moduleRoots().isEmpty() || !arch.holdsProductionCode()) {
            return;
          }
          List<String> segments = new ArrayList<>(arch.layerSegments());
          Collections.sort(segments);
          List<String> observed =
              arch.classes().stream()
                  .map(JavaClass::getPackageName)
                  .distinct()
                  .sorted()
                  .limit(10)
                  .toList();
          throw new DcaRuleViolation(
              "No package below the base package '"
                  + arch.layout().basePackage()
                  + "' carries one of the configured layer segments "
                  + segments
                  + ", so no module root was discovered and every rule that selects over the"
                  + " layers - the whole use-case set among them - passes without having"
                  + " looked at anything. Packages seen"
                  + (observed.size() < 10 ? "" : " (first ten)")
                  + ": "
                  + observed
                  + ".",
              List.of(
                  "Name the segments this code base uses on the layout:"
                      + " withDomainSubpackage(...), withApplicationSubpackage(...) and"
                      + " withAdapterSubpackage(...).",
                  "Check that the base package passed to DcaLayout.forBasePackage is the one"
                      + " the modules live under, and that the import covers them.",
                  "A code base that deliberately has no layered module switches this rule off"
                      + " with a recorded reason."));
        })
    .selecting(
        "The packages of the imported classes, as a whole - no individual class is reported."
            + " A module root is any package that has a subpackage named after one of the"
            + " configured layer segments, at any depth below the base package.")
    .checking(
        "At least one module root was discovered. The rule says nothing about how many"
            + " modules there should be or how they are cut; it only establishes that the"
            + " layer-selecting rules have something to look at. It is the third guard of the"
            + " same kind as an empty import and an undeclared bounded context. A project that"
            + " holds no production code yet passes: there is no module to own a layer. A project"
            + " holds none while every class imported below the base package is a program entry"
            + " point - a top-level class that extends and implements nothing, declares no field"
            + " and no nested type, takes no constructor parameter and whose only declared method"
            + " is public static void main(String[]), annotations allowed. Once one production"
            + " class is imported, the"
            + " rule fails until a module root is discovered, so a layout that misses the"
            + " existing code still fails.")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `holdsProductionCode()`, `layerSegments()`, `layout()`, `moduleRoots()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
        "DCA-STR-012",
        "At least one module owns a DCA layer",
        "Without a discovered module root every rule that selects over the layers matches nothing and"
            + " reports success over an empty model; a project without production code has no model to be"
            + " empty, so it passes",
        arch =>
        {
            if (arch.ModuleRoots().Count > 0 || !arch.HoldsProductionCode)
            {
                return;
            }

            var segments = arch.LayerSegments().OrderBy(x => x, StringComparer.Ordinal).ToList();
            var observed = arch.Types
                .Where(t => t.Namespace is not null)
                .Select(t => t.Namespace!.FullName)
                .Distinct(StringComparer.Ordinal)
                .OrderBy(x => x, StringComparer.Ordinal)
                .Take(10)
                .ToList();

            throw DcaRuleViolationException.Of(
                $"No namespace below the root namespace '{arch.Layout.RootNamespace}' carries one of the "
                    + $"configured layer segments [{string.Join(", ", segments)}], so no module root was "
                    + "discovered and every rule that selects over the layers - the whole use-case set among "
                    + "them - passes without having looked at anything. Namespaces seen"
                    + (observed.Count < 10 ? "" : " (first ten)")
                    + $": [{string.Join(", ", observed)}].",
                new[]
                {
                    "Name the segments this code base uses on the layout: WithDomainSegment(...), "
                        + "WithApplicationSegment(...) and WithAdapterSegment(...).",
                    "Check that the root namespace passed to DcaLayout.ForRootNamespace is the one the modules "
                        + "live under, and that every assembly holding them is passed to Load.",
                    "A code base that deliberately has no layered module switches this rule off with a recorded "
                        + "reason.",
                });
        })
    .Selecting(
        "The namespaces of the imported types, as a whole - no individual type is reported. A module root is"
            + " any namespace that has a child namespace named after one of the configured layer segments, at"
            + " any depth below the root namespace.")
    .Checking(
        "At least one module root was discovered. The rule says nothing about how many modules there should be"
            + " or how they are cut; it only establishes that the layer-selecting rules have something to look"
            + " at. It is the third guard of the same kind as an empty import and an undeclared bounded"
            + " context. A project that holds no production code yet passes: there is no module to own a layer."
            + " A project holds none while every type below the root namespace is a program entry point - the"
            + " Program the compiler writes for top-level statements, or a top-level class that derives from"
            + " nothing, declares no field, property or nested type and no constructor parameter and whose only"
            + " method is a static Main, attributes allowed. Once one production type is imported,"
            + " the rule fails until a module root is discovered, so a layout that misses the existing code"
            + " still fails.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
