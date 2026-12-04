---
type: Reference
title: "An entity lives in the package of its aggregate root — `TypeInspection.instanceFields`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-029.md#typeinspectioninstancefields"
---

[Full node and context](/rule/tactical/dca-tac-029.md#typeinspectioninstancefields). This is an evidence excerpt; retain the parent selection and caveats.

### `TypeInspection.instanceFields`

```java
/**
   * The instance fields of a class, inherited ones included, sorted by name so that reports are
   * stable across runs. Static fields — constants, counters — are not part of an object's state.
   */
  static List<JavaField> instanceFields(JavaClass type) {
    return type.getAllFields().stream()
        .filter(field -> !field.getModifiers().contains(JavaModifier.STATIC))
        .sorted(Comparator.comparing(JavaField::getName))
        .toList();
  }
```
