---
type: Rule
id: DCA-HEX-008
title: "Classes named *Repository must reside in the outgoing adapter package (name-based discovery of unmarked repositories)"
rule: "Repository implementations are secondary adapters (outgoing ports)."
constraint: "Classes named *Repository must reside in the outgoing adapter package (name-based discovery of unmarked repositories)."
selects: Non-interface classes anywhere on the classpath under scan whose simple name ends with Repository - implementations and abstract base classes alike. The Repository port interfaces themselves are not selected.
checks: "Each resides in <module>.adapter.outgoing.. of some module root. Whether the class implements a Repository port is not checked - only the name is. An empty selection passes."
enforced_by: "HexagonalRules#DCA-HEX-008"
status: enforced
maturity: released
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# Classes named *Repository must reside in the outgoing adapter package (name-based discovery of unmarked repositories)

## Selection

Non-interface classes anywhere on the classpath under scan whose simple name ends with Repository - implementations and abstract base classes alike. The Repository port interfaces themselves are not selected.

## Check

Each resides in <module>.adapter.outgoing.. of some module root. Whether the class implements a Repository port is not checked - only the name is. An empty selection passes.

## .NET reading

**Selection.** Classes anywhere in the loaded assemblies whose name ends with Repository - implementations and abstract base classes alike. The IRepository port interfaces themselves are not selected.

**Check.** Each resides in <module>.Adapter.Outgoing of some module root. Whether the class implements an IRepository port is not checked - only the name is. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Structs and enums in every crate whose name ends with Repository. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** Each sits in the outgoing module of an adapters crate.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-008",
        "Classes named *Repository must reside in the outgoing adapter package (name-based discovery of unmarked repositories)",
        "Repository implementations are secondary adapters (outgoing ports)",
        arch ->
            classes()
                .that()
                .haveSimpleNameEndingWith("Repository")
                .and()
                .areNotInterfaces()
                .should(LayerConditions.be(arch.inOutgoingAdapter()))
                .allowEmptyShould(true))
    .selecting(
        "Non-interface classes anywhere on the classpath under scan whose simple name"
            + " ends with Repository - implementations and abstract base classes alike. The"
            + " Repository port interfaces themselves are not selected.")
    .checking(
        "Each resides in <module>.adapter.outgoing.. of some module root. Whether the"
            + " class implements a Repository port is not checked - only the name is. An empty"
            + " selection passes.")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inOutgoingAdapter()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-008",
        "Classes named *Repository must reside in the outgoing adapter namespace (name-based discovery of unmarked repositories)",
        "Repository implementations are secondary adapters (outgoing ports)",
        arch => Classes().That().HaveNameEndingWith("Repository")
            .Should().FollowCustomCondition(LayerConditions.PlacedIn(arch.InOutgoingAdapter, "the outgoing adapters"), "be in the outgoing adapters"))
    .Selecting(
        "Classes anywhere in the loaded assemblies whose name ends with Repository -"
            + " implementations and abstract base classes alike. The IRepository port interfaces"
            + " themselves are not selected.")
    .Checking(
        "Each resides in <module>.Adapter.Outgoing of some module root. Whether the"
            + " class implements an IRepository port is not checked - only the name is. An empty"
            + " selection passes.")
```

## Related mentions (heuristic)

- [Repository<T, ID>](/marker/port-out/repository.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
