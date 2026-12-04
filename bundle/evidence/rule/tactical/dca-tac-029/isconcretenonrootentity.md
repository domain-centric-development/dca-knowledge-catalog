---
type: Reference
title: "An entity lives in the package of its aggregate root — `isConcreteNonRootEntity`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-029.md#isconcretenonrootentity"
---

[Full node and context](/rule/tactical/dca-tac-029.md#isconcretenonrootentity). This is an evidence excerpt; retain the parent selection and caveats.

### `isConcreteNonRootEntity`

```java
private static boolean isConcreteNonRootEntity(JavaClass type, DcaMarkers markers) {
  return markers.is("entity").test(type) && !markers.is("aggregateRoot").test(type);
}
```
