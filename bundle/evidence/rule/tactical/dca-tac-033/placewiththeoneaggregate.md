---
type: Reference
title: "A specification over one aggregate lives in that aggregate's package — `placeWithTheOneAggregate`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-033.md#placewiththeoneaggregate"
---

[Full node and context](/rule/tactical/dca-tac-033.md#placewiththeoneaggregate). This is an evidence excerpt; retain the parent selection and caveats.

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
