---
type: Reference
title: "An output port declared in a use case's package is used by that use case only — `useCasePackageOf`"
tags: [reference]
evidence_for: "/rule/usecase/dca-use-023.md#usecasepackageof"
---

[Full node and context](/rule/usecase/dca-use-023.md#usecasepackageof). This is an evidence excerpt; retain the parent selection and caveats.

### `useCasePackageOf`

```java
/** The deepest use case package containing the package, or {@code null}. */
  private static String useCasePackageOf(
      String pkg, TreeSet<String> roots, DcaArchitecture arch, DcaLayout layout) {
    String module = arch.moduleRootOf(pkg);
    if (module == null) {
      return null;
    }
    String application = module + "." + layout.applicationSubpackage();
    String shared = application + "." + layout.sharedSubpackage();
    if (pkg.equals(shared) || pkg.startsWith(shared + ".")) {
      return null;
    }
    String found = null;
    for (String root : roots) {
      if (!root.equals(application)
          && root.startsWith(application + ".")
          && (pkg.equals(root) || pkg.startsWith(root + "."))
          && (found == null || root.length() > found.length())) {
        found = root;
      }
    }
    return found;
  }
```
