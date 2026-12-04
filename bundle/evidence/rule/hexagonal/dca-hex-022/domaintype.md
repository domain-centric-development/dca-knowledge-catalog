---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `domainType`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#domaintype"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#domaintype). This is an evidence excerpt; retain the parent selection and caveats.

### `domainType`

```java
/** Types of the domain: in the domain layer or carrying one of its building-block roles. */
  private static DescribedPredicate<JavaClass> domainType(DcaArchitecture arch) {
    DescribedPredicate<JavaClass> inDomain = arch.inDomain();
    List<DescribedPredicate<JavaClass>> roles =
        DOMAIN_TYPE_ROLES.stream().map(r -> arch.layout().markers().is(r)).toList();
    java.util.Set<String> vocabulary = vocabularyPackages(arch.layout().markers());
    return DescribedPredicate.describe(
        "domain types",
        c ->
            !c.isPrimitive()
                && !c.isArray()
                && !vocabulary.contains(c.getPackageName())
                && !c.getName().startsWith("java.")
                && !c.getName().startsWith("javax.")
                && !c.getName().startsWith("jakarta.")
                && (inDomain.test(c) || roles.stream().anyMatch(r -> r.test(c))));
  }
```
