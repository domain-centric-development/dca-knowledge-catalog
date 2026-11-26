---
type: Reference
title: "Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter — `TypeInspection.variableKey`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-027.md#typeinspectionvariablekey"
---

[Full node and context](/rule/tactical/dca-tac-027.md#typeinspectionvariablekey). This is an evidence excerpt; retain the parent selection and caveats.

### `TypeInspection.variableKey`

```java
/** A type variable is identified by its owner and name; {@code T} of two classes differ. */
  private static String variableKey(JavaTypeVariable<?> variable) {
    Object owner = variable.getOwner();
    String ownerName =
        owner instanceof JavaClass javaClass
            ? javaClass.getName()
            : owner instanceof JavaMethod method ? method.getFullName() : String.valueOf(owner);
    return ownerName + "#" + variable.getName();
  }
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
