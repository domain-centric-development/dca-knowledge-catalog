---
type: Reference
title: "An entity lives in the package of its aggregate root — `classesMatching`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-029.md#classesmatching"
---

[Full node and context](/rule/tactical/dca-tac-029.md#classesmatching). This is an evidence excerpt; retain the parent selection and caveats.

### `classesMatching`

```java
private static List<JavaClass> classesMatching(
    DcaArchitecture arch, Predicate<JavaClass> filter) {
  return arch.classes().stream().filter(filter).collect(Collectors.toList());
}
```
