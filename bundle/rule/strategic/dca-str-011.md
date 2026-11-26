---
type: Rule
id: DCA-STR-011
title: At least one bounded context is declared
rule: "Without a declared context the context-map and isolation rules select nothing and report success over an empty model; a project without production code has no model to be empty, so it passes."
constraint: At least one bounded context is declared.
selects: "The declared bounded contexts of the imported classes — every package whose package-info carries @BoundedContext, at any depth below the base package. No individual class is reported."
checks: "At least one such package exists. The rule says nothing about how many contexts there should be, about their boundaries, or about modules that own a layer without declaring a context — those are governed structurally and are not a substitute for the declaration. A project that holds no production code yet passes: there is nothing to declare a context for. A project holds none while every class imported below the base package is a program entry point - a top-level class that extends and implements nothing, declares no field and no nested type, takes no constructor parameter and whose only declared method is public static void main(String[]), annotations allowed. Once one production class is imported, the rule fails until a context is declared, so a base package or a layout that misses the declarations still fails."
enforced_by: "StrategicPatternRules#DCA-STR-011"
status: enforced
maturity: released
rule_set: strategic
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/StrategicPatternRules.java
tags: [strategic, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/StrategicPatternRules.cs
---

# At least one bounded context is declared

## Selection

The declared bounded contexts of the imported classes — every package whose package-info carries @BoundedContext, at any depth below the base package. No individual class is reported.

## Check

At least one such package exists. The rule says nothing about how many contexts there should be, about their boundaries, or about modules that own a layer without declaring a context — those are governed structurally and are not a substitute for the declaration. A project that holds no production code yet passes: there is nothing to declare a context for. A project holds none while every class imported below the base package is a program entry point - a top-level class that extends and implements nothing, declares no field and no nested type, takes no constructor parameter and whose only declared method is public static void main(String[]), annotations allowed. Once one production class is imported, the rule fails until a context is declared, so a base package or a layout that misses the declarations still fails.

## .NET reading

**Selection.** The declared bounded contexts of the imported types — every namespace carrying a [BoundedContext] marker class, at any depth below the root namespace. No individual type is reported.

**Check.** At least one such namespace exists. The rule says nothing about how many contexts there should be, about their boundaries, or about modules that own a layer without declaring a context — those are governed structurally and are not a substitute for the declaration. A project that holds no production code yet passes: there is nothing to declare a context for. A project holds none while every type below the root namespace is a program entry point - the Program the compiler writes for top-level statements, or a top-level class that derives from nothing, declares no field, property or nested type and no constructor parameter and whose only method is a static Main, attributes allowed. Once one production type is imported, the rule fails until a context is declared, so a root namespace or a layout that misses the declarations still fails.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (graph-test).

**Selection.** The workspace members.

**Check.** At least one crate carries a context in [package.metadata.dca]. A workspace that holds no production code yet passes: no crate has an item outside #[cfg(test)] in the module tree of its library or binary target, a program entry point aside - test-only crates, a library root that holds nothing but comments and test modules, and a binary crate (no library target) whose root declares no module and whose only item is fn main, are no production code. Once one such item exists, the rule fails until a context is declared, so a workspace whose crates miss the declaration still fails.

## Implementation

```java
DcaRule.check(
        "DCA-STR-011",
        "At least one bounded context is declared",
        "Without a declared context the context-map and isolation rules select nothing and"
            + " report success over an empty model; a project without production code has no"
            + " model to be empty, so it passes",
        arch -> {
          if (arch.boundedContexts().isEmpty() && arch.holdsProductionCode()) {
            throw new DcaRuleViolation(
                "No package below the base package '"
                    + arch.layout().basePackage()
                    + "' declares @BoundedContext, so every rule that selects over the"
                    + " discovered contexts passes without having looked at anything.",
                List.of(
                    "Declare the context: a package-info.java carrying @BoundedContext in the"
                        + " root package of each context — a single-context application"
                        + " annotates its base package.",
                    "In a multi-module build, check that the module running the architecture"
                        + " test depends on every module that holds a context.",
                    "A code base that deliberately declares no context switches this rule off"
                        + " with a recorded reason; the structural isolation rules keep"
                        + " governing the modules."));
          }
        })
    .selecting(
        "The declared bounded contexts of the imported classes — every package whose"
            + " package-info carries @BoundedContext, at any depth below the base package. No"
            + " individual class is reported.")
    .checking(
        "At least one such package exists. The rule says nothing about how many contexts there"
            + " should be, about their boundaries, or about modules that own a layer without"
            + " declaring a context — those are governed structurally and are not a substitute"
            + " for the declaration. A project that holds no production code yet passes: there is"
            + " nothing to declare a context for. A project holds none while every class imported"
            + " below the base package is a program entry point - a top-level class that extends"
            + " and implements nothing, declares no field and no nested type, takes no constructor"
            + " parameter and whose only declared method is public static void main(String[]),"
            + " annotations allowed. Once one production class is imported, the rule fails until"
            + " a context is"
            + " declared, so a base package or a layout that misses the declarations still"
            + " fails.")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `boundedContexts()`, `holdsProductionCode()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
        "DCA-STR-011",
        "At least one bounded context is declared",
        "Without a declared context the context-map and isolation rules select nothing and report success"
            + " over an empty model; a project without production code has no model to be empty, so it passes",
        arch =>
        {
            if (arch.BoundedContexts.Count > 0 || !arch.HoldsProductionCode)
            {
                return;
            }

            throw DcaRuleViolationException.Of(
                $"No namespace below the root namespace '{arch.Layout.RootNamespace}' declares "
                    + "[BoundedContext], so every rule that selects over the discovered contexts passes "
                    + "without having looked at anything.",
                new[]
                {
                    "Declare the context: a marker class carrying [BoundedContext] directly in the root "
                        + "namespace of each context — a single-context application annotates its root namespace.",
                    "In a multi-project build, check that the test project references every project that holds "
                        + "a context and passes its assembly to Load.",
                    "A code base that deliberately declares no context switches this rule off with a recorded "
                        + "reason; the structural isolation rules keep governing the modules.",
                });
        })
    .Selecting(
        "The declared bounded contexts of the imported types — every namespace carrying a [BoundedContext]"
            + " marker class, at any depth below the root namespace. No individual type is reported.")
    .Checking(
        "At least one such namespace exists. The rule says nothing about how many contexts there should be,"
            + " about their boundaries, or about modules that own a layer without declaring a context — those"
            + " are governed structurally and are not a substitute for the declaration. A project that holds no"
            + " production code yet passes: there is nothing to declare a context for. A project holds none while"
            + " every type below the root namespace is a program entry point - the Program the compiler writes for"
            + " top-level statements, or a top-level class that derives from nothing, declares no field, property"
            + " or nested type and no constructor parameter and whose only method is a static Main, attributes"
            + " allowed. Once one production type is imported, the rule fails until a context is"
            + " declared, so a root namespace or a layout that misses the declarations still fails.")
```

## Related mentions (heuristic)

- [@BoundedContext](/marker/strategic/boundedcontext.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
