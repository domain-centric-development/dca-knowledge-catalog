---
type: Reference
title: "A domain event lives in the package of the aggregate that raises it — `classesMatching`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-032.md#classesmatching"
---

[Full node and context](/rule/tactical/dca-tac-032.md#classesmatching). This is an evidence excerpt; retain the parent selection and caveats.

### `classesMatching`

```java
private static List<JavaClass> classesMatching(
    DcaArchitecture arch, Predicate<JavaClass> filter) {
  return arch.classes().stream().filter(filter).collect(Collectors.toList());
}
```
