---
type: Reference
title: "An entity lives in the package of its aggregate root — `nonRootEntities`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-029.md#nonrootentities"
---

[Full node and context](/rule/tactical/dca-tac-029.md#nonrootentities). This is an evidence excerpt; retain the parent selection and caveats.

### `nonRootEntities`

```java
private static List<JavaClass> nonRootEntities(DcaArchitecture arch) {
  return classesMatching(
      arch,
      c ->
          arch.layout().markers().is("entity").test(c)
              && !arch.layout().markers().is("aggregateRoot").test(c)
              && !c.isInterface());
}
```
