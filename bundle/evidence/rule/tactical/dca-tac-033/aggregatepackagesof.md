---
type: Reference
title: "A specification over one aggregate lives in that aggregate's package — `aggregatePackagesOf`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-033.md#aggregatepackagesof"
---

[Full node and context](/rule/tactical/dca-tac-033.md#aggregatepackagesof). This is an evidence excerpt; retain the parent selection and caveats.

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
