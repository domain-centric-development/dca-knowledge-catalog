---
type: Reference
title: "A domain event lives in the package of the aggregate that raises it — `fail`"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-032.md#fail"
---

[Full node and context](/rule/tactical/dca-tac-032.md#fail). This is an evidence excerpt; retain the parent selection and caveats.

### `fail`

```java
private static void fail(String message, List<String> violations) {
  if (!violations.isEmpty()) {
    throw new DcaRuleViolation(message, violations);
  }
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
