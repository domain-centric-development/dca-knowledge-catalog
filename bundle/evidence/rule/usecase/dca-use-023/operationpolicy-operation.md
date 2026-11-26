---
type: Reference
title: "An output port declared in a use case's package is used by that use case only — `OperationPolicy.operation`"
tags: [reference]
evidence_for: "/rule/usecase/dca-use-023.md#operationpolicyoperation"
---

[Full node and context](/rule/usecase/dca-use-023.md#operationpolicyoperation). This is an evidence excerpt; retain the parent selection and caveats.

### `OperationPolicy.operation`

```java
static boolean operation(JavaClass type, DcaArchitecture arch) {
  return !type.isInterface()
      && !type.isNestedClass()
      && !type.getModifiers().contains(JavaModifier.ABSTRACT)
      && arch.inApplication().test(type)
      && (arch.layout().markers().is("inputPort").test(type)
          || type.getSimpleName().endsWith(arch.layout().useCaseSuffix()));
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `inApplication()`, `layout()`, `moduleRootOf()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
