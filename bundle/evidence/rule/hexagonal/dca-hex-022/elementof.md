---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `elementOf`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#elementof"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#elementof). This is an evidence excerpt; retain the parent selection and caveats.

### `elementOf`

```java
/**
   * The element type of a first-class collection: a type whose instance fields name exactly one
   * other domain type, held in a collection or an array.
   */
  private static java.util.Optional<JavaClass> elementOf(
      JavaClass type, DescribedPredicate<JavaClass> domainType) {
    java.util.Set<JavaClass> named = new java.util.LinkedHashSet<>();
    boolean collection = false;
    for (com.tngtech.archunit.core.domain.JavaField field : type.getFields()) {
      if (field.getModifiers().contains(JavaModifier.STATIC)) {
        continue;
      }
      JavaClass raw = field.getRawType();
      java.util.Set<JavaClass> involved = new java.util.LinkedHashSet<>();
      involve(field.getType(), java.util.Map.of(), involved, 0);
      java.util.Set<JavaClass> domain = new java.util.LinkedHashSet<>();
      involved.stream().filter(domainType).filter(c -> !c.equals(type)).forEach(domain::add);
      if (!domain.isEmpty() && (raw.isArray() || raw.isAssignableTo(Iterable.class))) {
        collection = true;
      }
      named.addAll(domain);
    }
    return collection && named.size() == 1
        ? java.util.Optional.of(named.iterator().next())
        : java.util.Optional.empty();
  }
```
