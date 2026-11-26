---
type: Rule
id: DCA-USE-010
title: DTOs must not be used in the Domain Layer
rule: "Domain layer should not depend on DTOs (presentation concerns) - Dependency Inversion Principle."
constraint: DTOs must not be used in the Domain Layer.
selects: "Classes in <module>.domain.. of every module root."
checks: No dependency on a class whose simple name ends with Dto.
enforced_by: "UseCaseRules#DCA-USE-010"
status: enforced
maturity: released
rule_set: usecase
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/UseCaseRules.java
tags: [usecase, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/UseCaseRules.cs
---

# DTOs must not be used in the Domain Layer

## Selection

Classes in <module>.domain.. of every module root.

## Check

No dependency on a class whose simple name ends with Dto.

## .NET reading

**Selection.** Types in <module>.Domain of every module root.

**Check.** No dependency on a type whose name ends with Dto.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (workspace, source-test).

**Selection.** Items in every domain crate. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No item declares or names a type whose name ends with Dto. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-USE-010",
        "DTOs must not be used in the Domain Layer",
        "Domain layer should not depend on DTOs (presentation concerns) - Dependency Inversion"
            + " Principle",
        arch ->
            noClasses()
                .that(arch.inDomain())
                .should()
                .dependOnClassesThat()
                .haveSimpleNameEndingWith("Dto")
                .allowEmptyShould(true))
    .selecting("Classes in <module>.domain.. of every module root.")
    .checking("No dependency on a class whose simple name ends with Dto.")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inDomain()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-USE-010",
        "DTOs must not be used in the Domain Layer",
        "Domain layer should not depend on DTOs (presentation concerns) - Dependency Inversion Principle",
        arch =>
            Types()
                .That()
                .FollowCustomPredicate(arch.InDomain, "are in the domain layer")
                .Should()
                .NotDependOnAnyTypesThat()
                .HaveNameEndingWith("Dto"))
    .Selecting(
        "Types in <module>.Domain of every module root.")
    .Checking(
        "No dependency on a type whose name ends with Dto.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
