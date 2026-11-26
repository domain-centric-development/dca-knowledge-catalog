---
type: Reference
title: "Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter — `classesMatching`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-027.md#classesmatching"
---

[Full node and context](/rule/tactical/dca-tac-027.md#classesmatching). This is an evidence excerpt; retain the parent selection and caveats.

### `classesMatching`

```java
private static List<JavaClass> classesMatching(
    DcaArchitecture arch, Predicate<JavaClass> filter) {
  return arch.classes().stream().filter(filter).collect(Collectors.toList());
}
```
