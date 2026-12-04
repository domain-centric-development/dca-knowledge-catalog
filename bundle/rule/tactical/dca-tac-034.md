---
type: Rule
id: DCA-TAC-034
title: A factory of an aggregate lives in that aggregate's package
rule: A factory builds one aggregate whole and valid; it knows the aggregate's inside and changes with it. A factory that builds from several aggregates is a domain service.
constraint: A factory of an aggregate lives in that aggregate's package.
selects: Non-interface classes assignable to the factory role that the layout places in a domain layer.
checks: "The factory builds the aggregate roots that appear in the return types of the methods it declares - the type itself or a generic argument at any depth. Building the roots of exactly one aggregate package of its own model package, it sits in that package or below it; building two or more, or none, it is not checked. An empty selection passes."
enforced_by: "TacticalPatternRules#DCA-TAC-034"
status: enforced
maturity: experimental
rule_set: tactical
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/TacticalPatternRules.java
tags: [tactical, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/TacticalPatternRules.cs
---

# A factory of an aggregate lives in that aggregate's package

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Non-interface classes assignable to the factory role that the layout places in a domain layer.

## Check

The factory builds the aggregate roots that appear in the return types of the methods it declares - the type itself or a generic argument at any depth. Building the roots of exactly one aggregate package of its own model package, it sits in that package or below it; building two or more, or none, it is not checked. An empty selection passes.

## .NET reading

**Selection.** Non-interface types assignable to the factory role that the layout places in a domain layer, with their runtime type in the loaded assemblies.

**Check.** A factory is of the aggregate roots that appear in the return type of a method it declares - the type itself or any of its generic arguments, at any depth, so Task<T> and T? count; only roots of its own model package, mapped to their aggregate package. Of one aggregate package, the factory sits in that package or below it; of two or more - a domain service - or of none, it is not checked. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement Factory, as DCA-ADV-014, at the model level of a domain crate or below it.

**Check.** The aggregates a factory builds are the roots that appear in the return type of a method of its impl blocks - the type itself or any generic argument at any depth (Option<Order>, Result<Order, E>, impl Future<Output = Order>), mapped to their aggregate module. Building exactly one aggregate module's roots: the factory is declared in that module or below it. Two or more, or none: not checked - a factory that builds from several aggregates is a domain service, left to review. An empty selection passes.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-034",
        "A factory of an aggregate lives in that aggregate's package",
        "A factory builds one aggregate whole and valid; it knows the aggregate's inside and"
            + " changes with it. A factory that builds from several aggregates is a domain"
            + " service",
        arch -> {
          ModelPackages cut = new ModelPackages(arch);
          DcaMarkers markers = arch.layout().markers();
          List<String> violations = new ArrayList<>();
          for (JavaClass factory :
              classesMatching(
                  arch,
                  c ->
                      markers.is("factory").test(c)
                          && !c.isInterface()
                          && cut.modelPackageOfLayer(c).isPresent())) {
            java.util.Set<JavaClass> built = new java.util.LinkedHashSet<>();
            for (JavaMethod method : factory.getMethods()) {
              if (method.getModifiers().contains(JavaModifier.SYNTHETIC)
                  || method.getModifiers().contains(JavaModifier.BRIDGE)) {
                continue;
              }
              built.addAll(TypeInspection.involvedTypes(method.getReturnType()));
            }
            placeWithTheOneAggregate(cut, markers, factory, built, "builds", violations);
          }
          fail(
              "Every factory of an aggregate must live in that aggregate's package.",
              violations.stream().sorted().toList());
        })
    .experimental()
    .selecting(
        "Non-interface classes assignable to the factory role that the layout places in a"
            + " domain layer.")
    .checking(
        "The factory builds the aggregate roots that appear in the return types of the methods"
            + " it declares - the type itself or a generic argument at any depth. Building the"
            + " roots of exactly one aggregate package of its own model package, it sits in"
            + " that package or below it; building two or more, or none, it is not checked. An"
            + " empty selection passes.",
        "move the factory into the package of the aggregate it builds")
```

## Helpers

### `classesMatching`

```java
private static List<JavaClass> classesMatching(
    DcaArchitecture arch, Predicate<JavaClass> filter) {
  return arch.classes().stream().filter(filter).collect(Collectors.toList());
}
```

### `placeWithTheOneAggregate`

```java
private static void placeWithTheOneAggregate(
    ModelPackages cut,
    DcaMarkers markers,
    JavaClass type,
    java.util.Collection<JavaClass> subjects,
    String verb,
    List<String> violations) {
  String model = cut.modelPackageOfLayer(type).orElseThrow();
  java.util.Set<String> packages = aggregatePackagesOf(cut, model, subjects, markers);
  if (packages.size() == 1) {
    String owner = packages.iterator().next();
    if (!ModelPackages.sitsIn(type, owner)) {
      violations.add(
          type.getName()
              + " "
              + verb
              + " the aggregate in "
              + owner
              + " but sits in "
              + type.getPackageName());
    }
  }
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

### `TypeInspection.involvedTypes`

```java
/**
   * Every raw class a type involves: the erasure, array component types and, recursively, all
   * generic type arguments and wildcard bounds. Type variables contribute their bounds. In
   * encounter order, without duplicates.
   */
  static List<JavaClass> involvedTypes(JavaType type) {
    Set<JavaClass> involved = new LinkedHashSet<>();
    collect(type, Map.of(), involved, new HashSet<>());
    return new ArrayList<>(involved);
  }

/**
   * Every raw class a field involves as seen from {@code viewedFrom}, which declares or inherits
   * the field: a type variable of the field's owner is replaced by the type argument the subclass
   * chain binds it to, through any number of levels and inside containers. An unbound variable
   * contributes its bounds.
   */
  static List<JavaClass> involvedTypes(JavaField field, JavaClass viewedFrom) {
    Set<JavaClass> involved = new LinkedHashSet<>();
    collect(field.getType(), typeArgumentBindings(viewedFrom), involved, new HashSet<>());
    return new ArrayList<>(involved);
  }
```

### `aggregatePackagesOf`

```java
/**
   * The aggregate packages of the model package {@code model} whose aggregate roots appear among
   * {@code types}.
   */
  private static java.util.Set<String> aggregatePackagesOf(
      ModelPackages cut, String model, java.util.Collection<JavaClass> types, DcaMarkers markers) {
    java.util.Set<String> packages = new java.util.TreeSet<>();
    for (JavaClass t : types) {
      if (ModelPackages.isAggregateRoot(t, markers)) {
        cut.aggregatePackage(t).filter(p -> p.startsWith(model + ".")).ifPresent(packages::add);
      }
    }
    return packages;
  }
```

### `TypeInspection.collect`

```java
private static void collect(
    JavaType type,
    Map<String, JavaType> bindings,
    Set<JavaClass> involved,
    Set<String> resolving) {
  if (type instanceof JavaTypeVariable<?> variable) {
    String key = variableKey(variable);
    JavaType bound = bindings.get(key);
    if (bound != null && resolving.add(key)) {
      collect(bound, bindings, involved, resolving);
      resolving.remove(key);
    } else {
      involved.addAll(type.getAllInvolvedRawTypes());
    }
  } else if (type instanceof JavaParameterizedType parameterized) {
    involved.add(parameterized.toErasure());
    for (JavaType argument : parameterized.getActualTypeArguments()) {
      collect(argument, bindings, involved, resolving);
    }
  } else if (type instanceof JavaWildcardType wildcard) {
    for (JavaType bound : wildcard.getUpperBounds()) {
      collect(bound, bindings, involved, resolving);
    }
    for (JavaType bound : wildcard.getLowerBounds()) {
      collect(bound, bindings, involved, resolving);
    }
  } else if (type instanceof JavaGenericArrayType array) {
    collect(array.getComponentType(), bindings, involved, resolving);
  } else {
    involved.addAll(type.getAllInvolvedRawTypes());
  }
}
```

### `TypeInspection.typeArgumentBindings`

```java
/**
   * What each superclass's type variables are bound to, walking up from {@code type}: for {@code
   * OrderResult extends Intermediate<Order>} and {@code Intermediate<U> extends Base<List<U>>} the
   * map holds {@code Intermediate.U -> Order} and {@code Base.T -> List<U>}; {@link #collect}
   * resolves the chain when it meets {@code U} inside {@code List<U>}.
   */
  private static Map<String, JavaType> typeArgumentBindings(JavaClass type) {
    Map<String, JavaType> bindings = new HashMap<>();
    Optional<JavaType> superclass = type.getSuperclass();
    while (superclass.isPresent()) {
      JavaType current = superclass.get();
      JavaClass erasure = current.toErasure();
      if (current instanceof JavaParameterizedType parameterized) {
        List<JavaTypeVariable<JavaClass>> parameters = erasure.getTypeParameters();
        List<JavaType> arguments = parameterized.getActualTypeArguments();
        for (int i = 0; i < Math.min(parameters.size(), arguments.size()); i++) {
          bindings.put(variableKey(parameters.get(i)), arguments.get(i));
        }
      }
      superclass = erasure.getSuperclass();
    }
    return bindings;
  }
```

### `TypeInspection.variableKey`

```java
/** A type variable is identified by its owner and name; {@code T} of two classes differ. */
  private static String variableKey(JavaTypeVariable<?> variable) {
    Object owner = variable.getOwner();
    String ownerName =
        owner instanceof JavaClass javaClass
            ? javaClass.getName()
            : owner instanceof JavaMethod method ? method.getFullName() : String.valueOf(owner);
    return ownerName + "#" + variable.getName();
  }
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-034",
    "A factory of an aggregate lives in that aggregate's package",
    "A factory builds one aggregate whole and valid; it knows the aggregate's inside and changes with it. A"
    + " factory that builds from several aggregates is a domain service",
    arch =>
    {
        var cut = CutOf(arch);
        const BindingFlags declared = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance
            | BindingFlags.Static | BindingFlags.DeclaredOnly;
        var subjects = new List<(IType, IEnumerable<string>)>();
        foreach (var factory in NonInterfaceTypes(arch).Where(t =>
                     IsRole(arch, t, nameof(DcaMarkers.Factory)) && cut.ModelPackageOfLayer(t) is not null))
        {
            if (arch.RuntimeType(factory) is not { } runtime)
            {
                continue;
            }

            var of = runtime.GetMethods(declared).Select(m => m.ReturnType)
                .SelectMany(InvolvedRuntimeTypes)
                .Select(t => AggregatePackageOfRoot(arch, cut, t))
                .OfType<string>()
                .ToList();
            subjects.Add((factory, of));
        }

        DcaRule.Fail(
            "Every factory of one aggregate must live in that aggregate's package.",
            PlacedWithTheirAggregate(cut, subjects, "a factory of", false),
            "move the factory into the package of the aggregate it builds");
    })
    .Experimental()
    .Selecting(
        "Non-interface types assignable to the factory role that the layout places in a domain layer, with"
        + " their runtime type in the loaded assemblies.")
    .Checking(
        "A factory is of the aggregate roots that appear in the return type of a method it declares - the type"
        + " itself or any of its generic arguments, at any depth, so Task<T> and T? count; only roots of its own"
        + " model package, mapped to their aggregate package. Of one aggregate package, the factory sits in that"
        + " package or below it; of two or more - a domain service - or of none, it is not checked. An empty"
        + " selection passes.")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
