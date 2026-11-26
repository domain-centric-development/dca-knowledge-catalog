---
type: Rule
id: DCA-ONI-004
title: Domain layer must stay synchronous
rule: "Asynchrony is an I/O concern of ports and adapters; a synchronous domain model stays testable, deterministic and free of sync-over-async hazards."
constraint: Domain layer must stay synchronous.
selects: Types the layout places in the domain layer of every module root.
checks: "No dependency on one of the configured asynchronous types, on a type nested in one or on a generic form of one - in a signature, a field, an annotation or a method body. The default names the platform's standard asynchronous types; other awaitables, asynchronous sequences and a library's own reactive types are not checked unless the layout setting for asynchronous types names them. The application and adapter layers are not selected. An empty list checks nothing; an empty selection passes."
enforced_by: "OnionRules#DCA-ONI-004"
status: enforced
maturity: experimental
rule_set: onion
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/OnionRules.java
tags: [onion, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/OnionRules.cs
---

# Domain layer must stay synchronous

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Types the layout places in the domain layer of every module root.

## Check

No dependency on one of the configured asynchronous types, on a type nested in one or on a generic form of one - in a signature, a field, an annotation or a method body. The default names the platform's standard asynchronous types; other awaitables, asynchronous sequences and a library's own reactive types are not checked unless the layout setting for asynchronous types names them. The application and adapter layers are not selected. An empty list checks nothing; an empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a test, reformulated for Rust (workspace, source-test).

**Selection.** Every module of every domain crate. Exempt from the async part: the traits that carry the DomainGateway or the DomainService role, with their methods, and the impl blocks of types that implement DomainService. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** Outside the exempt items no function is async, returns or takes a type named Future, BoxFuture or ScopedBoxFuture (a parameter's type, impl Future included, or a bound of the function's generics), no field holds one (Pin<Box<dyn Future>>), and no expression awaits or builds an async block; nowhere in the domain crate does a path name a crate [workspace.metadata.dca] async-runtime-crates lists (tokio, async-std, futures and smol by default). This diverges from Java and .NET, whose domain is synchronous throughout: in Rust a domain gateway answers asynchronously, so the gateways and the domain services that await them are async, std's Future and nothing more; aggregates, entities, values, events, failures, factories and specifications stay synchronous. DCA-RS-004 holds the signatures alone. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-ONI-004",
        "Domain layer must stay synchronous",
        "Asynchrony is an I/O concern of ports and adapters; a synchronous domain model stays"
            + " testable, deterministic and free of sync-over-async hazards",
        arch -> {
          List<String> asynchronous = arch.layout().asynchronousTypes();
          DescribedPredicate<JavaClass> asynchronousType =
              DescribedPredicate.describe(
                  "a configured asynchronous type",
                  c -> isOrIsNestedIn(c.getBaseComponentType().getName(), asynchronous));
          return noClasses()
              .that(arch.inDomain())
              .should()
              .dependOnClassesThat(asynchronousType)
              .allowEmptyShould(true);
        })
    .experimental()
    .selecting("Types the layout places in the domain layer of every module root.")
    .checking(
        "No dependency on one of the configured asynchronous types, on a type nested in one or"
            + " on a generic form of one - in a signature, a field, an annotation or a method"
            + " body. The default names the platform's standard asynchronous types; other"
            + " awaitables, asynchronous sequences and a library's own reactive types are not"
            + " checked unless the layout setting for asynchronous types names them. The"
            + " application and adapter layers are not selected. An empty list checks nothing;"
            + " an empty selection passes.")
```

## Helpers

### `isOrIsNestedIn`

```java
/** The type itself, a generic form of it or a type nested in it. */
  private static boolean isOrIsNestedIn(String name, List<String> types) {
    for (String type : types) {
      if (name.equals(type) || name.startsWith(type + "$")) {
        return true;
      }
    }
    return false;
  }
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inDomain()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).

## .NET reading

### C# expression

```csharp
DcaRule.Of(
        "DCA-ONI-004",
        "Domain layer must stay synchronous",
        "Asynchrony is an I/O concern of ports and adapters; a synchronous domain model stays"
            + " testable, deterministic and free of sync-over-async hazards",
        arch => SelectionArchRule.ForEach(
            "types in the domain layer should not depend on an asynchronous type",
            () => arch.Types.Where(arch.InDomain),
            type =>
            {
                var asynchronous = type.Dependencies
                    .Select(d => d.Target.FullName)
                    .Where(name => IsOrIsNestedIn(name, arch.Layout.AsynchronousTypes))
                    .Distinct()
                    .OrderBy(n => n, StringComparer.Ordinal)
                    .ToList();
                return asynchronous.Count > 0
                    ? [$"{type.FullName} depends on {string.Join(", ", asynchronous)}"]
                    : (IEnumerable<string>)[];
            }))
    .Experimental()
    .Selecting("Types the layout places in the domain layer of every module root.")
    .Checking(
        "No dependency on one of the configured asynchronous types, on a type nested in one or"
            + " on a generic form of one - in a signature, a field, an annotation or a method"
            + " body. The default names the platform's standard asynchronous types; other"
            + " awaitables, asynchronous sequences and a library's own reactive types are not"
            + " checked unless the layout setting for asynchronous types names them. The"
            + " application and adapter layers are not selected. An empty list checks nothing;"
            + " an empty selection passes.",
        "Move the awaiting code into a use case or adapter and pass plain values into the domain.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
