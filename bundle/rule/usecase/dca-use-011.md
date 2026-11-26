---
type: Rule
id: DCA-USE-011
title: DTOs must not be used in the Application Layer
rule: "Application layer should use Command/Query/Response models, not presentation DTOs (Clean Architecture)."
constraint: DTOs must not be used in the Application Layer.
selects: "Classes in <module>.application.. of every module root."
checks: "No dependency on a class whose simple name ends with Dto. Command, Query and Result models are not DTOs by this rule's definition - only the Dto suffix is checked."
enforced_by: "UseCaseRules#DCA-USE-011"
status: enforced
maturity: released
rule_set: usecase
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/UseCaseRules.java
tags: [usecase, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/UseCaseRules.cs
---

# DTOs must not be used in the Application Layer

## Selection

Classes in <module>.application.. of every module root.

## Check

No dependency on a class whose simple name ends with Dto. Command, Query and Result models are not DTOs by this rule's definition - only the Dto suffix is checked.

## .NET reading

**Selection.** Types in <module>.Application of every module root.

**Check.** No dependency on a type whose name ends with Dto. Command, Query and Result models are not DTOs by this rule's definition - only the Dto suffix is checked.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (workspace, source-test).

**Selection.** Items in every application crate. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No item declares or names a type whose name ends with Dto. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-USE-011",
        "DTOs must not be used in the Application Layer",
        "Application layer should use Command/Query/Response models, not presentation DTOs (Clean"
            + " Architecture)",
        arch ->
            noClasses()
                .that(arch.inApplication())
                .should()
                .dependOnClassesThat()
                .haveSimpleNameEndingWith("Dto")
                .allowEmptyShould(true))
    .selecting("Classes in <module>.application.. of every module root.")
    .checking(
        "No dependency on a class whose simple name ends with Dto. Command, Query and Result models are not DTOs by this rule's definition - only the Dto suffix is checked.")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inApplication()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-USE-011",
        "DTOs must not be used in the Application Layer",
        "Application layer should use Command/Query/Response models, not presentation DTOs (Clean Architecture)",
        arch =>
            Types()
                .That()
                .FollowCustomPredicate(arch.InApplication, "are in the application layer")
                .Should()
                .NotDependOnAnyTypesThat()
                .HaveNameEndingWith("Dto"))
    .Selecting(
        "Types in <module>.Application of every module root.")
    .Checking(
        "No dependency on a type whose name ends with Dto. Command, Query and Result"
            + " models are not DTOs by this rule's definition - only the Dto suffix is checked.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
