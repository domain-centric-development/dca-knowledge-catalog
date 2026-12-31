---
type: Reference
title: "An output port that serves unrelated concepts is two ports — `involvedBySignature`"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#involvedbysignature"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#involvedbysignature). This is an evidence excerpt; retain the parent selection and caveats.

### `involvedBySignature`

```java
/**
   * Each non-static method of an interface, inherited ones included, worded with its parameter
   * types, with the raw classes its parameter and return types name - unwrapped from generic
   * arguments and arrays, the type arguments the interface gives its supertypes resolved.
   */
  static java.util.Map<String, java.util.Set<JavaClass>> involvedBySignature(JavaClass port) {
    return involvedBySignature(port, false);
  }

/**
   * As {@link #involvedBySignature(JavaClass)}; with {@code declaredFailures} the types of each
   * method's throws clause are named as well.
   */
  static java.util.Map<String, java.util.Set<JavaClass>> involvedBySignature(
      JavaClass port, boolean declaredFailures) {
    java.util.Map<String, java.util.Map<String, JavaType>> bindings = new java.util.HashMap<>();
    java.util.Deque<JavaClass> todo = new java.util.ArrayDeque<>(List.of(port));
    bindings.put(port.getName(), java.util.Map.of());
    java.util.Map<String, java.util.Set<JavaClass>> methods = new java.util.TreeMap<>();
    java.util.Set<String> seen = new java.util.HashSet<>();
    while (!todo.isEmpty()) {
      JavaClass type = todo.pop();
      if (!seen.add(type.getName()) || type.getName().startsWith("java.")) {
        continue;
      }
      java.util.Map<String, JavaType> own = bindings.get(type.getName());
      for (JavaType supertype : type.getInterfaces()) {
        JavaClass raw = supertype.toErasure();
        java.util.Map<String, JavaType> next = new java.util.HashMap<>();
        if (supertype instanceof JavaParameterizedType parameterized) {
          List<JavaType> arguments = parameterized.getActualTypeArguments();
          List<? extends JavaTypeVariable<?>> parameters = raw.getTypeParameters();
          for (int i = 0; i < Math.min(arguments.size(), parameters.size()); i++) {
            JavaType argument = arguments.get(i);
            if (argument instanceof JavaTypeVariable<?> variable
                && own.containsKey(variable.getName())) {
              argument = own.get(variable.getName());
            }
            next.put(parameters.get(i).getName(), argument);
          }
        }
        bindings.putIfAbsent(raw.getName(), next);
        todo.add(raw);
      }
      for (JavaMethod method : type.getMethods()) {
        if (method.getModifiers().contains(JavaModifier.STATIC)
            || method.getModifiers().contains(JavaModifier.SYNTHETIC)) {
          continue;
        }
        java.util.Set<JavaClass> involved = new java.util.LinkedHashSet<>();
        method.getParameterTypes().forEach(t -> involve(t, own, involved, 0));
        involve(method.getReturnType(), own, involved, 0);
        if (declaredFailures) {
          method.getThrowsClause().getTypes().forEach(t -> involve(t, own, involved, 0));
        }
        String key =
            method.getName()
                + "("
                + String.join(
                    ", ", method.getParameterTypes().stream().map(t -> simpleName(t, own)).toList())
                + ")";
        methods.computeIfAbsent(key, k -> new java.util.LinkedHashSet<>()).addAll(involved);
      }
    }
    return methods;
  }
```
