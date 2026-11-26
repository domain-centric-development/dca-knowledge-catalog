---
type: Reference
title: "A port call is never wrapped in a catch of every failure — `CollectedViolations.check`"
tags: [reference]
evidence_for: "/rule/errors/dca-err-010.md#collectedviolationscheck"
---

[Full node and context](/rule/errors/dca-err-010.md#collectedviolationscheck). This is an evidence excerpt; retain the parent selection and caveats.

### `CollectedViolations.check`

```java
/** Evaluates every rule, then throws all their violations at once. */
  static void check(List<ArchRule> rules, JavaClasses classes) {
    CollectedViolations collected = withoutHeader();
    rules.forEach(rule -> collected.addAll(rule, classes));
    collected.throwIfAny();
  }
```
