---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `vocabularyPackages`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#vocabularypackages"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#vocabularypackages). This is an evidence excerpt; retain the parent selection and caveats.

### `vocabularyPackages`

```java
/** The packages of the vocabulary's marker types: its own generic types are no domain types. */
  private static java.util.Set<String> vocabularyPackages(DcaMarkers markers) {
    java.util.Set<String> packages = new java.util.TreeSet<>();
    for (String role : markers.roles().keySet()) {
      for (String type : markers.marker(role).valuesOf(DcaMarker.Kind.TYPE)) {
        if (type.contains(".")) {
          packages.add(type.substring(0, type.lastIndexOf('.')));
        }
      }
    }
    return packages;
  }
```
