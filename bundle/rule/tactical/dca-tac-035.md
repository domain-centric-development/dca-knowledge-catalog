---
type: Rule
id: DCA-TAC-035
title: An aggregate root is taken or returned whole by its repository only
rule: "The repository is the one way an aggregate enters and leaves the store, so its invariants hold across one transaction boundary. A second port that takes or returns the root whole - another repository, a store, a gateway - is a second writer or reader of the same consistency boundary: the two drift apart and the aggregate is persisted twice. Other ports carry the root's id or the values they need."
constraint: An aggregate root is taken or returned whole by its repository only.
selects: "Every interface anywhere under scan assignable to the output-port role - repositories, stores, gateways and every other output port alike - with its methods, inherited ones included, the type arguments it gives its supertypes resolved; static methods are not selected."
checks: "For each concrete class assignable to the aggregate-root role, the output ports whose method parameter types or return types name it - the type itself, an array of it or a generic argument at any depth, so Optional and List count - are at most one, and that one is assignable to the repository role. The root's id, its values and read models are other types and pass in any port. The message names the root and every port that carries it. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-035"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# An aggregate root is taken or returned whole by its repository only

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Every interface anywhere under scan assignable to the output-port role - repositories, stores, gateways and every other output port alike - with its methods, inherited ones included, the type arguments it gives its supertypes resolved; static methods are not selected.

## Check

For each concrete class assignable to the aggregate-root role, the output ports whose method parameter types or return types name it - the type itself, an array of it or a generic argument at any depth, so Optional and List count - are at most one, and that one is assignable to the repository role. The root's id, its values and read models are other types and pass in any port. The message names the root and every port that carries it. An empty selection passes.

## .NET reading

**Selection.** Every interface in the loaded assemblies assignable to the output-port role - repositories, stores, gateways and every other output port alike - with its methods, the methods of the interfaces it extends included with their type arguments; property getters count as methods.

**Check.** For each concrete type assignable to the aggregate-root role, the output ports whose method parameter types or return types name it - the type itself, an array of it or a generic argument at any depth, so Task<T>, T? and IReadOnlyList<T> count - are at most one, and that one is assignable to the repository role. The root's id, its values and read models are other types and pass in any port. The message names the root and every port that carries it. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Every trait of the workspace that carries the output-port role - repositories, stores, gateways and every other output port alike - with the methods it declares and, for a repository, the aggregate it binds on Repository<T>. Supertrait methods other than that binding are not read.

**Check.** For each struct or enum that implements AggregateRoot, the output-port traits that name it - in a parameter or the return type of a method they declare, through references, Option, Result, Vec and other generic arguments, or as the type a repository binds - are at most one, and that one carries the repository role. The root's id, its values and read models are other types and pass in any port. The message names the root and every port that carries it. An empty selection passes.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-035",
        "An aggregate root is taken or returned whole by its repository only",
        "The repository is the one way an aggregate enters and leaves the store, so its"
            + " invariants hold across one transaction boundary. A second port that takes or"
            + " returns the root whole - another repository, a store, a gateway - is a second"
            + " writer or reader of the same consistency boundary: the two drift apart and the"
            + " aggregate is persisted twice. Other ports carry the root's id or the values"
            + " they need",
        arch -> {
          DcaMarkers markers = arch.layout().markers();
          DescribedPredicate<JavaClass> outputPort = markers.is("outputPort");
          DescribedPredicate<JavaClass> repository = markers.is("repository");
          java.util.Map<String, java.util.Set<String>> portsOf = new java.util.TreeMap<>();
          java.util.Set<String> repositories = new java.util.HashSet<>();
          arch.classes().stream()
              .filter(c -> c.isInterface() && outputPort.test(c))
              .forEach(
                  port -> {
                    if (repository.test(port)) {
                      repositories.add(port.getName());
                    }
                    HexagonalRules.involvedBySignature(port).values().stream()
                        .flatMap(java.util.Set::stream)
                        .filter(c -> !c.isInterface() && isConcreteAggregateRoot(c, markers))
                        .forEach(
                            root ->
                                portsOf
                                    .computeIfAbsent(
                                        root.getName(), k -> new java.util.TreeSet<>())
                                    .add(port.getName()));
                  });
          List<String> violations = new ArrayList<>();
          portsOf.forEach(
              (root, ports) -> {
                if (ports.size() > 1) {
                  violations.add(
                      root
                          + " is taken or returned by "
                          + ports.size()
                          + " output ports: "
                          + String.join(", ", ports));
                } else if (!repositories.contains(ports.iterator().next())) {
                  violations.add(
                      root
                          + " is taken or returned by "
                          + ports.iterator().next()
                          + ", which is no repository");
                }
              });
          fail(
              "An aggregate root must be taken or returned whole by its repository only.",
              violations);
        })
    .experimental()
    .selecting(
        "Every interface anywhere under scan assignable to the output-port role - repositories,"
            + " stores, gateways and every other output port alike - with its methods,"
            + " inherited ones included, the type arguments it gives its supertypes resolved;"
            + " static methods are not selected.")
    .checking(
        "For each concrete class assignable to the aggregate-root role, the output ports whose"
            + " method parameter types or return types name it - the type itself, an array of"
            + " it or a generic argument at any depth, so Optional and List count - are at"
            + " most one, and that one is assignable to the repository role. The root's id,"
            + " its values and read models are other types and pass in any port. The message"
            + " names the root and every port that carries it. An empty selection passes.",
        "keep the root in its repository; give the other port the root's id or the values it"
            + " needs")
```

## Helpers

### `isConcreteAggregateRoot`

```java
private static boolean isConcreteAggregateRoot(JavaClass type, DcaMarkers markers) {
  return markers.is("aggregateRoot").test(type);
}
```

### `fail`

```java
private static void fail(String message, List<String> violations) {
  if (!violations.isEmpty()) {
    throw new DcaRuleViolation(message, violations);
  }
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-035",
    "An aggregate root is taken or returned whole by its repository only",
    "The repository is the one way an aggregate enters and leaves the store, so its invariants hold across one"
    + " transaction boundary. A second port that takes or returns the root whole - another repository, a store,"
    + " a gateway - is a second writer or reader of the same consistency boundary: the two drift apart and the"
    + " aggregate is persisted twice. Other ports carry the root's id or the values they need",
    arch =>
    {
        var markers = arch.Layout.Markers;
        var portsOf = new SortedDictionary<string, SortedSet<string>>(StringComparer.Ordinal);
        var repositories = new HashSet<string>(StringComparer.Ordinal);
        foreach (var port in arch.RuntimeTypes()
            .Where(t => t.IsInterface && markers.Is(nameof(DcaMarkers.OutputPort), t)))
        {
            var portName = $"{port.Namespace}.{port.Name.Split('`')[0]}";
            if (markers.Is(nameof(DcaMarkers.Repository), port))
            {
                repositories.Add(portName);
            }

            foreach (var root in HexagonalRules.InvolvedBySignature(port).Values.SelectMany(t => t)
                .Where(t => !t.IsInterface && !t.IsAbstract && !t.IsGenericParameter
                    && markers.Is(nameof(DcaMarkers.AggregateRoot), t)))
            {
                var rootName = $"{root.Namespace}.{root.Name}";
                if (!portsOf.TryGetValue(rootName, out var ports))
                {
                    portsOf[rootName] = ports = new SortedSet<string>(StringComparer.Ordinal);
                }

                ports.Add(portName);
            }
        }

        var violations = new List<string>();
        foreach (var (root, ports) in portsOf)
        {
            if (ports.Count > 1)
            {
                violations.Add($"{root} is taken or returned by {ports.Count} output ports: {string.Join(", ", ports)}");
            }
            else if (!repositories.Contains(ports.First()))
            {
                violations.Add($"{root} is taken or returned by {ports.First()}, which is no repository");
            }
        }

        DcaRule.Fail(
            "An aggregate root must be taken or returned whole by its repository only.",
            violations,
            "keep the root in its repository; give the other port the root's id or the values it needs");
    })
    .Experimental()
    .Selecting(
        "Every interface in the loaded assemblies assignable to the output-port role - repositories, stores,"
        + " gateways and every other output port alike - with its methods, the methods of the interfaces it"
        + " extends included with their type arguments; property getters count as methods.")
    .Checking(
        "For each concrete type assignable to the aggregate-root role, the output ports whose method parameter"
        + " types or return types name it - the type itself, an array of it or a generic argument at any depth,"
        + " so Task<T>, T? and IReadOnlyList<T> count - are at most one, and that one is assignable to the"
        + " repository role. The root's id, its values and read models are other types and pass in any port."
        + " The message names the root and every port that carries it. An empty selection passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
