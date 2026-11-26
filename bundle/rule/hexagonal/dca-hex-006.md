---
type: Rule
id: DCA-HEX-006
title: Incoming port adapters must not depend directly on outgoing port adapters within the same context
rule: "Port adapters should communicate through application services, not directly (event consumers are the exception)."
constraint: Incoming port adapters must not depend directly on outgoing port adapters within the same context.
selects: "Classes in <module>.adapter.incoming.. of every module root, excluding those below the configured event-consumer sub-package (adapter.incoming.event by default)."
checks: "No dependency on a class in <module>.adapter.outgoing.. of any module root. The reverse direction (an outgoing adapter using an incoming one) and dependencies between two incoming or two outgoing adapters are not checked. An empty selection passes."
enforced_by: "HexagonalRules#DCA-HEX-006"
status: enforced
maturity: released
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# Incoming port adapters must not depend directly on outgoing port adapters within the same context

## Selection

Classes in <module>.adapter.incoming.. of every module root, excluding those below the configured event-consumer sub-package (adapter.incoming.event by default).

## Check

No dependency on a class in <module>.adapter.outgoing.. of any module root. The reverse direction (an outgoing adapter using an incoming one) and dependencies between two incoming or two outgoing adapters are not checked. An empty selection passes.

## .NET reading

**Selection.** Types in <module>.Adapter.Incoming of every module root, excluding those below the configured event-consumer segment (Adapter.Incoming.Event by default).

**Check.** No dependency on a type in <module>.Adapter.Outgoing of any module root. The reverse direction (an outgoing adapter using an incoming one) and dependencies between two incoming or two outgoing adapters are not checked. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Items in the incoming module of every adapters crate, the configured event-consumer submodule excluded. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No item names a path into the outgoing module of the same crate. The compiler cannot hold this: both modules are one crate. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-006",
        "Incoming port adapters must not depend directly on outgoing port adapters"
            + " within the same context",
        "Port adapters should communicate through application services, not directly (event"
            + " consumers are the exception)",
        arch ->
            noClasses()
                .that(arch.inIncomingAdapter())
                .and()
                .resideOutsideOfPackage(eventConsumerPattern())
                .should()
                .dependOnClassesThat(arch.inOutgoingAdapter())
                .allowEmptyShould(true))
    .selecting(
        "Classes in <module>.adapter.incoming.. of every module root, excluding those"
            + " below the configured event-consumer sub-package (adapter.incoming.event by"
            + " default).")
    .checking(
        "No dependency on a class in <module>.adapter.outgoing.. of any module root. The"
            + " reverse direction (an outgoing adapter using an incoming one) and dependencies"
            + " between two incoming or two outgoing adapters are not checked. An empty"
            + " selection passes.")
```

## Helpers

### `eventConsumerPattern`

```java
/**
   * Pattern of event consumers - the incoming adapters that react to other modules' integration
   * events; every segment comes from the layout.
   */
  private String eventConsumerPattern() {
    return layout.incomingEventAdapterPattern();
  }
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inIncomingAdapter()`, `inOutgoingAdapter()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-006",
        "Incoming port adapters must not depend directly on outgoing port adapters"
            + " within the same context",
        "Port adapters should communicate through application services, not directly (event"
            + " consumers are the exception)",
        arch => Types().That().FollowCustomPredicate(arch.InIncomingAdapter, "are in the incoming adapters")
            .And().DoNotResideInNamespaceMatching(EventConsumerPattern())
            .Should().NotDependOnAnyTypesThat().FollowCustomPredicate(arch.InOutgoingAdapter, "are in the outgoing adapters"))
    .Selecting(
        "Types in <module>.Adapter.Incoming of every module root, excluding those"
            + " below the configured event-consumer segment (Adapter.Incoming.Event by default).")
    .Checking(
        "No dependency on a type in <module>.Adapter.Outgoing of any module root. The"
            + " reverse direction (an outgoing adapter using an incoming one) and dependencies"
            + " between two incoming or two outgoing adapters are not checked. An empty"
            + " selection passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
