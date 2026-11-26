---
type: Rule
id: DCA-HEX-012
title: Incoming Adapters must not depend on domain services
rule: "An incoming adapter translates external input, calls an input port and formats its result. Injecting or invoking a domain service bypasses the application boundary; the use case owns that collaboration and puts its outcome into the result. Outgoing adapters are outside this rule - repositories and other driven adapters may construct or reconstitute domain objects while implementing output ports."
constraint: Incoming Adapters must not depend on domain services.
selects: "Classes in <module>.adapter.incoming.. of every module root, event consumers included. Outgoing adapters are not selected."
checks: "No dependency on a class assignable to DomainService - the building-block marker interface, any sub-interface of it and every class implementing one. A domain class without the marker is not a domain service by this rule. Injecting it, calling it or naming it in a signature all count as a dependency. An empty selection passes."
enforced_by: "HexagonalRules#DCA-HEX-012"
status: enforced
maturity: released
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# Incoming Adapters must not depend on domain services

## Selection

Classes in <module>.adapter.incoming.. of every module root, event consumers included. Outgoing adapters are not selected.

## Check

No dependency on a class assignable to DomainService - the building-block marker interface, any sub-interface of it and every class implementing one. A domain class without the marker is not a domain service by this rule. Injecting it, calling it or naming it in a signature all count as a dependency. An empty selection passes.

## .NET reading

**Selection.** Classes in <module>.Adapter.Incoming of every module root, event consumers included. Outgoing adapters are not selected.

**Check.** No dependency on a type assignable to IDomainService - the building-block marker interface, any sub-interface of it and every class implementing one. A domain class without the marker is not a domain service by this rule. Injecting it, calling it or naming it in a signature all count as a dependency; constructor parameters are read from the runtime type as well, so a service injected into an adapter whose members are all async is still found. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Items in the incoming module of every adapters crate. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No item names a type that carries the domain-service role. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-012",
        "Incoming Adapters must not depend on domain services",
        "An incoming adapter translates external input, calls an input port and formats its result."
            + " Injecting or invoking a domain service bypasses the application boundary; the use"
            + " case owns that collaboration and puts its outcome into the result. Outgoing adapters"
            + " are outside this rule - repositories and other driven adapters may construct or"
            + " reconstitute domain objects while implementing output ports",
        arch ->
            noClasses()
                .that(arch.inIncomingAdapter())
                .should()
                .dependOnClassesThat(arch.layout().markers().is("domainService"))
                .allowEmptyShould(true))
    .selecting(
        "Classes in <module>.adapter.incoming.. of every module root, event consumers"
            + " included. Outgoing adapters are not selected.")
    .checking(
        "No dependency on a class assignable to DomainService - the building-block marker"
            + " interface, any sub-interface of it and every class implementing one. A domain"
            + " class without the marker is not a domain service by this rule. Injecting it,"
            + " calling it or naming it in a signature all count as a dependency. An empty"
            + " selection passes.",
        "move the collaboration into the use case and carry its outcome in the result;"
            + " DCA-ADV-021 holds the same for every caller outside the application")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inIncomingAdapter()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-012",
        "Incoming Adapters must not depend on domain services",
        "An incoming adapter translates external input, calls an input port and formats its result."
            + " Injecting or invoking a domain service bypasses the application boundary; the use case owns"
            + " that collaboration and puts its outcome into the result. Outgoing adapters are outside this"
            + " rule - repositories and other driven adapters may construct or reconstitute domain objects"
            + " while implementing output ports",
        arch => SelectionArchRule.ForEach(
            "classes in incoming adapters should not depend on a domain service",
            () => arch.Classes.Where(arch.InIncomingAdapter),
            adapter =>
            {
                var services = adapter.Dependencies
                    .Select(d => d.Target)
                    .Where(t => !t.IsGenericParameter && IsRole(arch, t, nameof(DcaMarkers.DomainService)))
                    .Select(t => t.FullName);
                var runtime = arch.RuntimeType(adapter);
                if (runtime is not null)
                {
                    services = services.Concat(runtime
                        .GetConstructors(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                        .SelectMany(c => c.GetParameters())
                        .Select(p => p.ParameterType)
                        .Where(t => arch.Layout.Markers.Is(nameof(DcaMarkers.DomainService), t))
                        .Select(t => t.FullName!));
                }

                return services.Distinct()
                    .Select(s => $"{adapter.FullName} depends on the domain service {s}")
                    .OrderBy(v => v, StringComparer.Ordinal);
            }))
    .Selecting(
        "Classes in <module>.Adapter.Incoming of every module root, event consumers"
            + " included. Outgoing adapters are not selected.")
    .Checking(
        "No dependency on a type assignable to IDomainService - the building-block marker"
            + " interface, any sub-interface of it and every class implementing one. A domain"
            + " class without the marker is not a domain service by this rule. Injecting it,"
            + " calling it or naming it in a signature all count as a dependency; constructor"
            + " parameters are read from the runtime type as well, so a service injected into an"
            + " adapter whose members are all async is still found. An empty selection passes.",
        "move the collaboration into the use case and carry its outcome in the result; DCA-ADV-021 holds"
            + " the same for every caller outside the application")
```

## Related mentions (heuristic)

- [DomainService](/marker/tactical/domainservice.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
