---
type: Reference
title: "An output port carries no type of the medium it reaches — `carryNoMediumType`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-023.md#carrynomediumtype"
---

[Full node and context](/rule/hexagonal/dca-hex-023.md#carrynomediumtype). This is an evidence excerpt; retain the parent selection and caveats.

### `carryNoMediumType`

```java
/** Each method of a port that names a medium type, with the medium types it names. */
  private static ArchCondition<JavaClass> carryNoMediumType() {
    return new ArchCondition<>("carry no type of the medium they reach") {
      @Override
      public void check(JavaClass port, ConditionEvents events) {
        involvedBySignature(port, true)
            .forEach(
                (method, involved) -> {
                  List<String> media =
                      involved.stream()
                          .filter(HexagonalRules::isMediumType)
                          .map(JavaClass::getName)
                          .distinct()
                          .sorted()
                          .toList();
                  if (!media.isEmpty()) {
                    events.add(
                        SimpleConditionEvent.violated(
                            port,
                            port.getName()
                                + "."
                                + method
                                + " carries "
                                + String.join(", ", media)
                                + " "
                                + port.getSourceCodeLocation()));
                  }
                });
      }
    };
  }
```
