---
type: Rule
id: DCA-HEX-011
title: "Incoming Adapters must depend on input port interfaces, not on use case classes"
rule: "A driving adapter drives the application through its port. Injecting the concrete implementation instead couples the adapter to one realisation of the use case, defeats the Dependency Inversion Principle the port exists for, and makes the adapter untestable without the real use case and everything it depends on."
constraint: "Incoming Adapters must depend on input port interfaces, not on use case classes."
selects: "Classes in <module>.adapter.incoming.. of every module root, event consumers included."
checks: "No dependency on a use case implementation: a non-interface class assignable to InputPort, directly or through a *InputPort interface - abstract base classes included. Depending on the input port interfaces themselves is what the rule expects. An empty selection passes."
enforced_by: "HexagonalRules#DCA-HEX-011"
status: enforced
maturity: released
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# Incoming Adapters must depend on input port interfaces, not on use case classes

## Selection

Classes in <module>.adapter.incoming.. of every module root, event consumers included.

## Check

No dependency on a use case implementation: a non-interface class assignable to InputPort, directly or through a *InputPort interface - abstract base classes included. Depending on the input port interfaces themselves is what the rule expects. An empty selection passes.

## .NET reading

**Selection.** Classes in <module>.Adapter.Incoming of every module root, event consumers included.

**Check.** No dependency on a use case implementation: a class assignable to IInputPort, directly or through an I*InputPort interface - abstract base classes included. Depending on the input port interfaces themselves is what the rule expects. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Items in the incoming module of every adapters crate, event consumers included. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No item names a type that implements an input port; naming the input-port trait is what the rule expects. The use case type stays pub because bootstrap constructs it, so visibility cannot hold this. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-011",
        "Incoming Adapters must depend on input port interfaces, not on use case classes",
        "A driving adapter drives the application through its port. Injecting the concrete"
            + " implementation instead couples the adapter to one realisation of the use case,"
            + " defeats the Dependency Inversion Principle the port exists for, and makes the"
            + " adapter untestable without the real use case and everything it depends on",
        arch ->
            noClasses()
                .that(arch.inIncomingAdapter())
                .should()
                .dependOnClassesThat(useCaseImplementations(arch.layout().markers()))
                .allowEmptyShould(true))
    .selecting(
        "Classes in <module>.adapter.incoming.. of every module root, event consumers"
            + " included.")
    .checking(
        "No dependency on a use case implementation: a non-interface class assignable to"
            + " InputPort, directly or through a *InputPort interface - abstract base classes"
            + " included. Depending on the input port interfaces themselves is what the rule"
            + " expects. An empty selection passes.")
```

## Helpers

### `useCaseImplementations`

```java
/** A use case implementation: a class (never an interface) behind an {@link InputPort}. */
  private static DescribedPredicate<JavaClass> useCaseImplementations(DcaMarkers markers) {
    return new DescribedPredicate<>("are use case implementations rather than input ports") {
      @Override
      public boolean test(JavaClass javaClass) {
        return !javaClass.isInterface() && markers.is("inputPort").test(javaClass);
      }
    };
  }
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inIncomingAdapter()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-011",
        "Incoming Adapters must depend on input port interfaces, not on use case classes",
        "A driving adapter drives the application through its port. Injecting the concrete"
            + " implementation instead couples the adapter to one realisation of the use case,"
            + " defeats the Dependency Inversion Principle the port exists for, and makes the"
            + " adapter untestable without the real use case and everything it depends on",
        arch => SelectionArchRule.ForEach(
            "classes in incoming adapters should not depend on a use case class",
            () => arch.Classes.Where(arch.InIncomingAdapter),
            c => c.Dependencies
                .Select(d => d.Target)
                .Where(t => IsUseCaseImplementation(arch, t))
                .Select(t => $"{c.FullName} depends on the use case class {t.FullName}")
                .OrderBy(v => v, StringComparer.Ordinal)))
    .Selecting(
        "Classes in <module>.Adapter.Incoming of every module root, event consumers"
            + " included.")
    .Checking(
        "No dependency on a use case implementation: a class assignable to"
            + " IInputPort, directly or through an I*InputPort interface - abstract base classes"
            + " included. Depending on the input port interfaces themselves is what the rule"
            + " expects. An empty selection passes.",
        "inject the I<UseCaseName>InputPort interface instead of the <UseCaseName> class")
```

## Related mentions (heuristic)

- [InputPort](/marker/port-in/inputport.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
