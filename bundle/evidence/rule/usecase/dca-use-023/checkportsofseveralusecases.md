---
type: Reference
title: "An output port declared in a use case's package is used by that use case only — `checkPortsOfSeveralUseCases`"
tags: [reference]
evidence_for: "/rule/usecase/dca-use-023.md#checkportsofseveralusecases"
---

[Full node and context](/rule/usecase/dca-use-023.md#checkportsofseveralusecases). This is an evidence excerpt; retain the parent selection and caveats.

### `checkPortsOfSeveralUseCases`

```java
private static void checkPortsOfSeveralUseCases(DcaArchitecture arch, DcaLayout layout) {
  DescribedPredicate<JavaClass> outputPort = arch.layout().markers().is("outputPort");
  String marker = arch.layout().markers().outputPort();
  TreeSet<String> roots = new TreeSet<>();
  for (JavaClass type : arch.classes()) {
    if (OperationPolicy.operation(type, arch)) {
      roots.add(type.getPackageName());
    }
  }
  Map<String, TreeSet<String>> foreignUsers = new TreeMap<>();
  Map<String, String> homes = new TreeMap<>();
  for (JavaClass user : arch.classes()) {
    String userRoot = useCasePackageOf(user.getPackageName(), roots, arch, layout);
    if (userRoot == null) {
      continue;
    }
    for (var dependency : user.getDirectDependenciesFromSelf()) {
      JavaClass target = dependency.getTargetClass().getBaseComponentType();
      if (!target.isInterface() || target.getName().equals(marker) || !outputPort.test(target)) {
        continue;
      }
      String home = useCasePackageOf(target.getPackageName(), roots, arch, layout);
      if (home == null || home.equals(userRoot)) {
        continue;
      }
      homes.put(target.getName(), home);
      foreignUsers.computeIfAbsent(target.getName(), k -> new TreeSet<>()).add(userRoot);
    }
  }
  if (foreignUsers.isEmpty()) {
    return;
  }
  List<String> violations = new ArrayList<>();
  foreignUsers.forEach(
      (port, users) ->
          violations.add(
              port
                  + " is declared in the use case package "
                  + homes.get(port)
                  + " and used by "
                  + String.join(", ", users)));
  throw new DcaRuleViolation(
      "An output port used by several use cases is declared in one of them. Fix: move it into"
          + " the shared application package.",
      violations);
}
```
