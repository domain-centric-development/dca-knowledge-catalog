---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `conceptGroups`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#conceptgroups"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#conceptgroups). This is an evidence excerpt; retain the parent selection and caveats.

### `conceptGroups`

```java
/**
   * The connected groups of the methods that name a domain type - two methods are linked when they
   * name one type - each worded with its methods and the types that hold it together, in a stable
   * order. Methods naming no domain type are in no group.
   */
  static List<String> conceptGroups(java.util.Map<String, java.util.Set<String>> typesOf) {
    java.util.Map<String, String> parent = new java.util.TreeMap<>();
    java.util.function.UnaryOperator<String> find =
        new java.util.function.UnaryOperator<>() {
          @Override
          public String apply(String m) {
            String p = parent.get(m);
            return p.equals(m) ? m : apply(p);
          }
        };
    java.util.Map<String, String> firstWith = new java.util.TreeMap<>();
    typesOf.forEach(
        (method, types) -> {
          if (types.isEmpty()) {
            return;
          }
          parent.putIfAbsent(method, method);
          for (String type : types) {
            String other = firstWith.putIfAbsent(type, method);
            if (other != null) {
              parent.put(find.apply(method), find.apply(other));
            }
          }
        });
    java.util.Map<String, java.util.Set<String>> methodsOf = new java.util.TreeMap<>();
    java.util.Map<String, java.util.Set<String>> typesOfGroup = new java.util.TreeMap<>();
    parent
        .keySet()
        .forEach(
            m -> {
              String root = find.apply(m);
              methodsOf.computeIfAbsent(root, k -> new java.util.TreeSet<>()).add(m);
              typesOfGroup
                  .computeIfAbsent(root, k -> new java.util.TreeSet<>())
                  .addAll(typesOf.get(m));
            });
    List<String> groups = new ArrayList<>();
    methodsOf.forEach(
        (root, methods) ->
            groups.add(
                "{"
                    + String.join(", ", methods)
                    + "} held by "
                    + String.join(", ", typesOfGroup.get(root))));
    groups.sort(null);
    return groups;
  }
```
