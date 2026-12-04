---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `signatureTypes`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#signaturetypes"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#signaturetypes). This is an evidence excerpt; retain the parent selection and caveats.

### `signatureTypes`

```java
/**
   * Each method of the port, worded with its parameter types, with the domain types its signature
   * names. Inherited methods are read with the type arguments the port gives its supertypes. A
   * parameterless accessor naming identities only - the implementation's own identity - names none;
   * a first-class collection names its element type beside itself.
   */
  private static java.util.Map<String, java.util.Set<String>> signatureTypes(
      JavaClass port,
      DescribedPredicate<JavaClass> domainType,
      DescribedPredicate<JavaClass> identity,
      java.util.Set<String> vocabulary) {
    java.util.Map<String, java.util.Set<String>> methods = new java.util.TreeMap<>();
    involvedBySignature(port)
        .forEach(
            (key, involved) -> {
              java.util.Set<JavaClass> domain = new java.util.LinkedHashSet<>();
              involved.stream().filter(domainType).forEach(domain::add);
              if (key.endsWith("()") && !domain.isEmpty() && domain.stream().allMatch(identity)) {
                domain.clear();
              }
              java.util.Set<JavaClass> elements = new java.util.LinkedHashSet<>();
              domain.forEach(d -> elementOf(d, domainType).ifPresent(elements::add));
              domain.addAll(elements);
              methods.put(
                  key,
                  domain.stream()
                      .map(JavaClass::getSimpleName)
                      .collect(java.util.stream.Collectors.toCollection(java.util.TreeSet::new)));
            });
    return methods;
  }
```
