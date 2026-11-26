---
type: Reference
title: "A port call is never wrapped in a catch of every failure — `CollectedViolations.throwIfAny`"
tags: [reference]
evidence_for: "/rule/errors/dca-err-010.md#collectedviolationsthrowifany"
---

[Full node and context](/rule/errors/dca-err-010.md#collectedviolationsthrowifany). This is an evidence excerpt; retain the parent selection and caveats.

### `CollectedViolations.throwIfAny`

```java
/**
   * Throws the collected violations as one {@link DcaRuleViolation}; nothing when there are none.
   */
  void throwIfAny() {
    if (!violations.isEmpty()) {
      throw new DcaRuleViolation(header, violations);
    }
  }
```
