---
type: Rule
id: DCA-HEX-004
title: "Incoming Adapters must only use outbound ports (not infrastructure implementations)"
rule: "Incoming adapters should only use outbound ports declared as interfaces (port.out), not infrastructure implementation details."
constraint: "Incoming Adapters must only use outbound ports (not infrastructure implementations)."
selects: "Classes in <module>.adapter.incoming.. of every module root."
checks: "No dependency on a class in an infrastructure package: the global base.infrastructure or an isolated module's own <module>.infrastructure, the package itself or any sub-package with an exact segment boundary. The shared kernel's infrastructure package does not count as an infrastructure implementation. An empty selection passes."
enforced_by: "HexagonalRules#DCA-HEX-004"
status: enforced
maturity: released
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# Incoming Adapters must only use outbound ports (not infrastructure implementations)

## Selection

Classes in <module>.adapter.incoming.. of every module root.

## Check

No dependency on a class in an infrastructure package: the global base.infrastructure or an isolated module's own <module>.infrastructure, the package itself or any sub-package with an exact segment boundary. The shared kernel's infrastructure package does not count as an infrastructure implementation. An empty selection passes.

## .NET reading

**Selection.** Types in <module>.Adapter.Incoming of every module root.

**Check.** No dependency on a type in an infrastructure namespace: the global Root.Infrastructure or an isolated module's own <module>.Infrastructure, the namespace itself or any sub-namespace with an exact segment boundary. The shared kernel's infrastructure namespace does not count as an infrastructure implementation. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (workspace, graph-test, source-test).

**Selection.** The incoming module of every adapters crate. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No item names a path into a crate with layer = infrastructure or bootstrap. The graph test refuses the dependency where the whole adapters crate must not have it; the source test refuses the use in the incoming module where the outgoing module may. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-004",
        "Incoming Adapters must only use outbound ports (not infrastructure implementations)",
        "Incoming adapters should only use outbound ports declared as interfaces (port.out), not"
            + " infrastructure implementation details",
        arch ->
            noClasses()
                .that(arch.inIncomingAdapter())
                .should()
                .dependOnClassesThat(arch.infrastructureImplementation())
                .allowEmptyShould(true))
    .selecting("Classes in <module>.adapter.incoming.. of every module root.")
    .checking(
        "No dependency on a class in an infrastructure package: the global"
            + " base.infrastructure or an isolated module's own <module>.infrastructure, the"
            + " package itself or any sub-package with an exact segment boundary. The shared"
            + " kernel's infrastructure package does not count as an infrastructure"
            + " implementation. An empty selection passes.")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inIncomingAdapter()`, `infrastructureImplementation()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-004",
        "Incoming Adapters must only use outbound ports (not infrastructure implementations)",
        "Incoming adapters should only use outbound ports declared as interfaces (Ports.Out), not"
            + " infrastructure implementation details",
        arch => Types().That().FollowCustomPredicate(arch.InIncomingAdapter, "are in the incoming adapters")
            .Should().NotDependOnAnyTypesThat()
            .FollowCustomPredicate(arch.IsInfrastructureImplementation, "are infrastructure implementations"))
    .Selecting(
        "Types in <module>.Adapter.Incoming of every module root.")
    .Checking(
        "No dependency on a type in an infrastructure namespace: the global"
            + " Root.Infrastructure or an isolated module's own <module>.Infrastructure, the"
            + " namespace itself or any sub-namespace with an exact segment boundary. The shared"
            + " kernel's infrastructure namespace does not count as an infrastructure"
            + " implementation. An empty selection passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
