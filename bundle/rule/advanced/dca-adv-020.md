---
type: Rule
id: DCA-ADV-020
title: Domain service operations take an aggregate or an entity
rule: A domain service works on the model itself; an operation that only takes extracted values moves the decision out of the domain and into its caller.
constraint: Domain service operations take an aggregate or an entity.
selects: "Public methods declared on non-interface classes carrying the domain-service role, except the methods every object has (equals, hashCode, toString) and compiler generated ones."
checks: "At least one parameter of the method carries the aggregate-root or the entity role. Value objects and foreign facts may be passed alongside but do not satisfy the check on their own: a calculation that needs no aggregate is behaviour of the value object or the aggregate, not a domain service. An empty selection passes."
enforced_by: "AdvancedPatternRules#DCA-ADV-020"
status: enforced
maturity: released
rule_set: advanced
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/AdvancedPatternRules.java
tags: [advanced, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/AdvancedPatternRules.cs
---

# Domain service operations take an aggregate or an entity

## Selection

Public methods declared on non-interface classes carrying the domain-service role, except the methods every object has (equals, hashCode, toString) and compiler generated ones.

## Check

At least one parameter of the method carries the aggregate-root or the entity role. Value objects and foreign facts may be passed alongside but do not satisfy the check on their own: a calculation that needs no aggregate is behaviour of the value object or the aggregate, not a domain service. An empty selection passes.

## .NET reading

**Selection.** Public methods declared on non-interface types carrying the domain-service role, except the methods every object has (Equals, GetHashCode, ToString) and compiler generated ones.

**Check.** At least one parameter of the method carries the aggregate-root or the entity role. Value objects and foreign facts may be passed alongside but do not satisfy the check on their own: a calculation that needs no aggregate is behaviour of the value object or the aggregate, not a domain service. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** pub methods with a receiver of types that implement DomainService. A type's methods are, as Java reads a class's: its inherent methods and the methods of its impls of workspace traits; impls of std, core, external and building-block traits are not read.

**Check.** At least one parameter is, by value or by reference, a type that implements AggregateRoot or Entity.

## Implementation

```java
DcaRule.check(
        "DCA-ADV-020",
        "Domain service operations take an aggregate or an entity",
        "A domain service works on the model itself; an operation that only takes extracted"
            + " values moves the decision out of the domain and into its caller",
        arch -> {
          CollectedViolations collected =
              CollectedViolations.withHeader(
                  "A domain service operation takes at least one aggregate or entity");
          var aggregateRoot = arch.layout().markers().is("aggregateRoot");
          var entity = arch.layout().markers().is("entity");
          for (JavaClass type :
              arch.classes()
                  .that(
                      DescribedPredicate.describe(
                          "domain services",
                          candidate ->
                              arch.layout().markers().is("domainService").test(candidate)
                                  && !candidate.isInterface()))) {
            for (JavaMethod method : type.getMethods()) {
              if (!method.getModifiers().contains(JavaModifier.PUBLIC)
                  || method.getModifiers().contains(JavaModifier.SYNTHETIC)
                  || method.getModifiers().contains(JavaModifier.BRIDGE)
                  || OBJECT_METHODS.contains(method.getName())) {
                continue;
              }
              boolean takesModelObject =
                  method.getRawParameterTypes().stream()
                      .anyMatch(
                          parameter -> aggregateRoot.test(parameter) || entity.test(parameter));
              collected.require(
                  takesModelObject,
                  type.getName()
                      + "."
                      + method.getName()
                      + " takes no aggregate and no entity");
            }
          }
          collected.throwIfAny();
        })
    .selecting(
        "Public methods declared on non-interface classes carrying the domain-service role,"
            + " except the methods every object has (equals, hashCode, toString) and compiler"
            + " generated ones.")
    .checking(
        "At least one parameter of the method carries the aggregate-root or the entity role."
            + " Value objects and foreign facts may be passed alongside but do not satisfy the"
            + " check on their own: a calculation that needs no aggregate is behaviour of the"
            + " value object or the aggregate, not a domain service. An empty selection passes.",
        "pass the aggregate itself, or move the operation onto the value object it computes on")
```

## Helpers

### `CollectedViolations.check`

```java
/** Evaluates every rule, then throws all their violations at once. */
  static void check(List<ArchRule> rules, JavaClasses classes) {
    CollectedViolations collected = withoutHeader();
    rules.forEach(rule -> collected.addAll(rule, classes));
    collected.throwIfAny();
  }
```

### `CollectedViolations.withHeader`

```java
/** A collector whose report starts with the given statement of what the rule demands. */
  static CollectedViolations withHeader(String header) {
    return new CollectedViolations(header);
  }
```

### `CollectedViolations.require`

```java
/** Records the violation unless the condition holds. */
  void require(boolean condition, String violation) {
    if (!condition) {
      add(violation);
    }
  }
```

### `CollectedViolations.throwIfAny`

```java
/**
   * Throws the collected violations as one {@link DcaRuleViolation}; nothing when there are none.
   */
  void throwIfAny() {
    if (!violations.isEmpty()) {
      throw new DcaRuleViolation(header, violations);
    }
  }
```

### `CollectedViolations.withoutHeader`

```java
/** A collector whose report is the bare list of violations. */
  static CollectedViolations withoutHeader() {
    return new CollectedViolations("");
  }
```

### `CollectedViolations.addAll`

```java
/**
   * Evaluates one ArchUnit rule and records each of its violation details, suffixed with the
   * explanation of what the rule was checking — the detail alone ({@code Class A depends on B})
   * does not say why that dependency is wrong.
   */
  void addAll(ArchRule rule, JavaClasses classes, String explanation) {
    for (String detail : rule.evaluate(classes).getFailureReport().getDetails()) {
      add(explanation.isEmpty() ? detail : detail + " - " + explanation);
    }
  }

/** Evaluates one ArchUnit rule and records its violation details as they are. */
  void addAll(ArchRule rule, JavaClasses classes) {
    addAll(rule, classes, "");
  }
```

### `CollectedViolations.add`

```java
/** Records one violation. */
  void add(String violation) {
    violations.add(Objects.requireNonNull(violation, "violation"));
  }
```

### `CollectedViolations.isEmpty`

```java
boolean isEmpty() {
  return violations.isEmpty();
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
    "DCA-ADV-020",
    "Domain service operations take an aggregate or an entity",
    "A domain service works on the model itself; an operation that only takes extracted values "
        + "moves the decision out of the domain and into its caller",
    arch =>
    {
        var violations = new List<string>();
        foreach (var service in arch.Types.Where(t =>
            t is not Interface && arch.Layout.Markers.Is(nameof(DcaMarkers.DomainService), t)))
        {
            foreach (var method in service.GetMethodMembers()
                .Where(m => m.MethodForm == MethodForm.Normal && m.Visibility == Visibility.Public))
            {
                if (ObjectMethods.Contains(SimpleName(method)))
                {
                    continue;
                }

                var takesModelObject = method.Parameters.Any(parameter =>
                    arch.Layout.Markers.Is(nameof(DcaMarkers.AggregateRoot), parameter)
                    || arch.Layout.Markers.Is(nameof(DcaMarkers.Entity), parameter));
                if (!takesModelObject)
                {
                    violations.Add($"{service.FullName}.{SimpleName(method)} takes no aggregate and no entity");
                }
            }
        }

        DcaRule.Fail("A domain service operation takes at least one aggregate or entity", violations,
            "pass the aggregate itself, or move the operation onto the value object it computes on");
    })
    .Selecting(
        "Public methods declared on non-interface types carrying the domain-service role, except the "
        + "methods every object has (Equals, GetHashCode, ToString) and compiler generated ones.")
    .Checking(
        "At least one parameter of the method carries the aggregate-root or the entity role. Value "
        + "objects and foreign facts may be passed alongside but do not satisfy the check on their "
        + "own: a calculation that needs no aggregate is behaviour of the value object or the "
        + "aggregate, not a domain service. An empty selection passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
