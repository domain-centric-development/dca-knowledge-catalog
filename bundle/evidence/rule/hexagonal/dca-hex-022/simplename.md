---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `simpleName`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#simplename"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#simplename). This is an evidence excerpt; retain the parent selection and caveats.

### `simpleName`

```java
/** A parameter type's simple name, a bound type variable read as its argument. */
  private static String simpleName(JavaType type, java.util.Map<String, JavaType> bindings) {
    if (type instanceof JavaTypeVariable<?> variable && bindings.containsKey(variable.getName())) {
      return bindings.get(variable.getName()).toErasure().getSimpleName();
    }
    return type.toErasure().getSimpleName();
  }
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `inDomain()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
