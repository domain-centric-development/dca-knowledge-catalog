---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `involve`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#involve"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#involve). This is an evidence excerpt; retain the parent selection and caveats.

### `involve`

```java
/** The raw classes a type names - itself, its type arguments, bounds and array components. */
  private static void involve(
      JavaType type,
      java.util.Map<String, JavaType> bindings,
      java.util.Set<JavaClass> into,
      int depth) {
    if (depth > 8) {
      return;
    }
    if (type instanceof JavaTypeVariable<?> variable) {
      JavaType bound = bindings.get(variable.getName());
      if (bound != null) {
        involve(bound, java.util.Map.of(), into, depth + 1);
      } else {
        variable.getUpperBounds().forEach(b -> involve(b, bindings, into, depth + 1));
      }
    } else if (type instanceof JavaParameterizedType parameterized) {
      into.add(parameterized.toErasure());
      parameterized.getActualTypeArguments().forEach(a -> involve(a, bindings, into, depth + 1));
    } else if (type instanceof JavaWildcardType wildcard) {
      wildcard.getUpperBounds().forEach(b -> involve(b, bindings, into, depth + 1));
      wildcard.getLowerBounds().forEach(b -> involve(b, bindings, into, depth + 1));
    } else if (type instanceof JavaGenericArrayType array) {
      involve(array.getComponentType(), bindings, into, depth + 1);
    } else if (type instanceof JavaClass javaClass) {
      into.add(javaClass.isArray() ? javaClass.getBaseComponentType() : javaClass);
    }
  }
```
