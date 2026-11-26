---
type: Rule
id: DCA-TAC-004
title: Entities must have an ID field
rule: "An Entity is defined by its identity, which is a value object implementing the Id marker."
constraint: Entities must have an ID field.
selects: "Non-interface, non-abstract classes anywhere under scan assignable to Entity - aggregate roots included, since AggregateRoot extends Entity."
checks: "At least one field - inherited ones included - has a raw type assignable to the Id marker. A String or UUID identity does not count, and the field's name plays no role."
enforced_by: "TacticalPatternRules#DCA-TAC-004"
status: enforced
maturity: released
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# Entities must have an ID field

## Selection

Non-interface, non-abstract classes anywhere under scan assignable to Entity - aggregate roots included, since AggregateRoot extends Entity.

## Check

At least one field - inherited ones included - has a raw type assignable to the Id marker. A String or UUID identity does not count, and the field's name plays no role.

## .NET reading

**Selection.** Non-interface, non-abstract types below the root namespace assignable to IEntity - aggregate roots included, since IAggregateRoot extends IEntity.

**Check.** At least one field or property - inherited ones included, private fields of base classes seen through reflection - has a type assignable to the IId marker. A string or Guid identity does not count, and the member's name plays no role.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (trait-bound, source-test).

**Selection.** Types that implement Entity, aggregate roots included.

**Check.** The trait's associated type Id is bound to the Id marker, so the compiler holds the typed identity. The source test checks that a field of exactly that type exists - the type the impl Entity binds to Id, compared resolved, references stripped; a collection of ids (Vec<PartId>) is no id - so the id is state, not computed. An enum entity holds it in every variant, directly or in the workspace struct the variant wraps. When the binding cannot be read, any field whose type names a type that implements Id counts.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-004",
        "Entities must have an ID field",
        "An Entity is defined by its identity, which is a value object implementing the Id marker",
        arch -> {
          List<String> violations = new ArrayList<>();
          for (JavaClass entity :
              concreteClassesAssignableTo(arch, arch.layout().markers().is("entity"))) {
            if (entity.getModifiers().contains(JavaModifier.ABSTRACT)) {
              continue;
            }
            boolean hasIdField =
                entity.getAllFields().stream()
                    .anyMatch(f -> arch.layout().markers().is("id").test(f.getRawType()));
            if (!hasIdField) {
              violations.add(
                  entity.getName()
                      + " has no field whose type implements "
                      + simpleName(arch.layout().markers().id()));
            }
          }
          fail(
              "Entities must have an identity field typed as an Id value object (DDD pattern).",
              violations);
        })
    .selecting(
        "Non-interface, non-abstract classes anywhere under scan assignable to Entity - "
            + "aggregate roots included, since AggregateRoot extends Entity.")
    .checking(
        "At least one field - inherited ones included - has a raw type assignable to "
            + "the Id marker. A String or UUID identity does not count, and the field's name "
            + "plays no role.")
```

## Helpers

### `concreteClassesAssignableTo`

```java
private static List<JavaClass> concreteClassesAssignableTo(
    DcaArchitecture arch, DescribedPredicate<JavaClass> role) {
  return classesMatching(arch, c -> role.test(c) && !c.isInterface());
}
```

### `simpleName`

```java
/** The simple name of a configured marker, for a message a reader has to recognise. */
  private static String simpleName(String fqn) {
    return fqn.substring(fqn.lastIndexOf('.') + 1);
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

### `classesMatching`

```java
private static List<JavaClass> classesMatching(
    DcaArchitecture arch, Predicate<JavaClass> filter) {
  return arch.classes().stream().filter(filter).collect(Collectors.toList());
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-004",
    "Entities must have an ID field",
    "An Entity is defined by its identity, which is a value object implementing the IId marker",
    arch =>
    {
        var violations = new List<string>();
        foreach (var entity in ConcreteTypesAssignableTo(arch, nameof(DcaMarkers.Entity)))
        {
            if (entity is Class { IsAbstract: true })
            {
                continue;
            }

            var hasIdMember = DataMembers(arch, entity).Any(m => IsRole(arch, m.Type, nameof(DcaMarkers.Id)))
                || RuntimeDataMemberTypes(arch, entity).Any(t => arch.Layout.Markers.Is(nameof(DcaMarkers.Id), t));
            if (!hasIdMember)
            {
                violations.Add($"{entity.FullName} has no field or property whose type implements {nameof(IId)}");
            }
        }

        DcaRule.Fail("Entities must have an identity field typed as an IId value object (DDD pattern).", violations);
    })
    .Selecting(
        "Non-interface, non-abstract types below the root namespace assignable to "
        + "IEntity - aggregate roots included, since IAggregateRoot extends IEntity.")
    .Checking(
        "At least one field or property - inherited ones included, private fields of "
        + "base classes seen through reflection - has a type assignable to the IId "
        + "marker. A string or Guid identity does not count, and the member's name "
        + "plays no role.")
```

## Related mentions (heuristic)

- [AggregateRoot<T, ID>](/marker/tactical/aggregateroot.md)
- [Entity<T, ID>](/marker/tactical/entity.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
