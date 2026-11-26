---
type: Rule
id: DCA-HEX-013
title: Outgoing Adapters must not depend on input ports
rule: "An outgoing adapter is driven: the application calls it through an output port. One that calls an input port drives the application instead - it is an incoming adapter filed on the wrong side, and the call it makes runs a second use case from inside the first one's outgoing edge."
constraint: Outgoing Adapters must not depend on input ports.
selects: "Classes in <module>.adapter.outgoing.. of every module root."
checks: "No dependency on a type assignable to InputPort - the input port interfaces and the use case classes implementing them, of any module. Calling another module's published api is not a dependency on an input port, even where that api delegates to one - only direct dependencies are read. An empty selection passes."
enforced_by: "HexagonalRules#DCA-HEX-013"
status: enforced
maturity: released
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# Outgoing Adapters must not depend on input ports

## Selection

Classes in <module>.adapter.outgoing.. of every module root.

## Check

No dependency on a type assignable to InputPort - the input port interfaces and the use case classes implementing them, of any module. Calling another module's published api is not a dependency on an input port, even where that api delegates to one - only direct dependencies are read. An empty selection passes.

## .NET reading

**Selection.** Classes in <module>.Adapter.Outgoing of every module root.

**Check.** No dependency on a type assignable to IInputPort - the input port interfaces and the use case classes implementing them, of any module. Calling another module's published api is not a dependency on an input port, even where that api delegates to one - only direct dependencies are read; constructor parameters are read from the runtime type as well, so a port injected into an adapter whose members are all async is still found. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Items in the outgoing module of every adapters crate. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No item names a trait that carries the input-port role or a type that implements one. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-013",
        "Outgoing Adapters must not depend on input ports",
        "An outgoing adapter is driven: the application calls it through an output port. One that"
            + " calls an input port drives the application instead - it is an incoming adapter"
            + " filed on the wrong side, and the call it makes runs a second use case from inside"
            + " the first one's outgoing edge",
        arch ->
            noClasses()
                .that(arch.inOutgoingAdapter())
                .should()
                .dependOnClassesThat(arch.layout().markers().is("inputPort"))
                .allowEmptyShould(true))
    .selecting("Classes in <module>.adapter.outgoing.. of every module root.")
    .checking(
        "No dependency on a type assignable to InputPort - the input port interfaces and the use"
            + " case classes implementing them, of any module. Calling another module's published"
            + " api is not a dependency on an input port, even where that api delegates to one"
            + " - only direct dependencies are read. An empty selection passes.",
        "move the class to the incoming adapter package, or let the use case reach the"
            + " capability through an output port")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inOutgoingAdapter()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-013",
        "Outgoing Adapters must not depend on input ports",
        "An outgoing adapter is driven: the application calls it through an output port. One that"
            + " calls an input port drives the application instead - it is an incoming adapter"
            + " filed on the wrong side, and the call it makes runs a second use case from inside"
            + " the first one's outgoing edge",
        arch => SelectionArchRule.ForEach(
            "classes in outgoing adapters should not depend on an input port",
            () => arch.Classes.Where(arch.InOutgoingAdapter),
            adapter =>
            {
                var ports = adapter.Dependencies
                    .Select(d => d.Target)
                    .Where(t => !t.IsGenericParameter && IsRole(arch, t, nameof(DcaMarkers.InputPort)))
                    .Select(t => t.FullName);
                var runtime = arch.RuntimeType(adapter);
                if (runtime is not null)
                {
                    ports = ports.Concat(runtime
                        .GetConstructors(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                        .SelectMany(c => c.GetParameters())
                        .Select(p => p.ParameterType)
                        .Where(t => arch.Layout.Markers.Is(nameof(DcaMarkers.InputPort), t))
                        .Select(t => t.FullName!));
                }

                return ports.Distinct()
                    .Select(p => $"{adapter.FullName} depends on the input port {p}")
                    .OrderBy(v => v, StringComparer.Ordinal);
            }))
    .Selecting("Classes in <module>.Adapter.Outgoing of every module root.")
    .Checking(
        "No dependency on a type assignable to IInputPort - the input port interfaces and the use"
            + " case classes implementing them, of any module. Calling another module's published"
            + " api is not a dependency on an input port, even where that api delegates to one"
            + " - only direct dependencies are read; constructor parameters are read from the"
            + " runtime type as well, so a port injected into an adapter whose members are all"
            + " async is still found. An empty selection passes.",
        "move the class to the incoming adapter namespace, or let the use case reach the"
            + " capability through an output port")
```

## Related mentions (heuristic)

- [InputPort](/marker/port-in/inputport.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
