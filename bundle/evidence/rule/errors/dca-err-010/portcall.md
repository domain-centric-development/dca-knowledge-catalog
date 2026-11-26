---
type: Reference
title: "A port call is never wrapped in a catch of every failure — `portCall`"
tags: [reference]
evidence_for: "/rule/errors/dca-err-010.md#portcall"
---

[Full node and context](/rule/errors/dca-err-010.md#portcall). This is an evidence excerpt; retain the parent selection and caveats.

### `portCall`

```java
private static JavaAccess<?> portCall(TryCatchBlock block, DescribedPredicate<JavaClass> port) {
  for (JavaAccess<?> access : block.getAccessesContainedInTryBlock()) {
    JavaClass owner = access.getTargetOwner();
    if (access instanceof JavaCodeUnitAccess<?> && owner.isInterface() && port.test(owner)) {
      return access;
    }
  }
  return null;
}
```
