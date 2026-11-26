---
type: Rule
id: DCA-HEX-010
title: Output ports must not reside in the domain layer
rule: "output ports (Repository, Store, OutputPort) are an application-layer concern and must live in application/shared/, not domain/."
constraint: Output ports must not reside in the domain layer.
selects: Interfaces anywhere on the classpath under scan that are assignable to OutputPort - the building-block port interfaces themselves included.
checks: "None resides in <module>.domain.. of any module root. Classes implementing an output port are not selected; where an interface outside the domain has to live is not checked here. An empty selection passes."
enforced_by: "HexagonalRules#DCA-HEX-010"
status: enforced
maturity: released
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# Output ports must not reside in the domain layer

## Selection

Interfaces anywhere on the classpath under scan that are assignable to OutputPort - the building-block port interfaces themselves included.

## Check

None resides in <module>.domain.. of any module root. Classes implementing an output port are not selected; where an interface outside the domain has to live is not checked here. An empty selection passes.

## .NET reading

**Selection.** Interfaces anywhere in the loaded assemblies that are assignable to IOutputPort - the building-block port interfaces themselves included.

**Check.** None resides in <module>.Domain of any module root. Classes implementing an output port are not selected; where an interface outside the domain has to live is not checked here. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Traits in every crate that carry the output-port role. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** None sits in a domain crate. A domain crate sees the building blocks and could declare one; the compiler does not refuse it.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-010",
        "Output ports must not reside in the domain layer",
        "output ports (Repository, Store, OutputPort) are an application-layer concern and must live"
            + " in application/shared/, not domain/",
        arch ->
            noClasses()
                .that(arch.layout().markers().is("outputPort"))
                .and()
                .areInterfaces()
                .should(LayerConditions.be(arch.inDomain()))
                .allowEmptyShould(true))
    .selecting(
        "Interfaces anywhere on the classpath under scan that are assignable to"
            + " OutputPort - the building-block port interfaces themselves included.")
    .checking(
        "None resides in <module>.domain.. of any module root. Classes implementing an"
            + " output port are not selected; where an interface outside the domain has to live"
            + " is not checked here. An empty selection passes.")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inDomain()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-010",
        "Output ports must not reside in the domain layer",
        "output ports (IRepository, IStore, IOutputPort) are an application-layer concern and must live"
            + " in Application/Shared/, not Domain/",
        arch => Interfaces().That().FollowCustomPredicate(i => arch.Layout.Markers.Is(nameof(DcaMarkers.OutputPort), i), "are output ports")
            .Should().FollowCustomCondition(
                i => new ConditionResult(i, !arch.InDomain(i), "is in the domain layer"), "not be in the domain layer"))
    .Selecting(
        "Interfaces anywhere in the loaded assemblies that are assignable to"
            + " IOutputPort - the building-block port interfaces themselves included.")
    .Checking(
        "None resides in <module>.Domain of any module root. Classes implementing an"
            + " output port are not selected; where an interface outside the domain has to live"
            + " is not checked here. An empty selection passes.")
```

## Related mentions (heuristic)

- [OutputPort](/marker/port-out/outputport.md)
- [Repository<T, ID>](/marker/port-out/repository.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
