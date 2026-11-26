---
type: Reference
title: "Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter — `fieldDescription`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-027.md#fielddescription"
---

[Full node and context](/rule/tactical/dca-tac-027.md#fielddescription). This is an evidence excerpt; retain the parent selection and caveats.

### `fieldDescription`

```java
/**
   * {@code Owner has field 'f' of type X} when the field's own type is the offender, {@code Owner
   * has field 'f' containing X} when it is hidden in a container or type argument.
   */
  private static String fieldDescription(JavaClass owner, JavaField field, JavaClass involved) {
    String relation = involved.equals(field.getRawType()) ? "' of type " : "' containing ";
    return owner.getName() + " has field '" + field.getName() + relation + involved.getName();
  }
```
