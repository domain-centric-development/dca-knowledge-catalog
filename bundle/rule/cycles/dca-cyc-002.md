---
type: Rule
id: DCA-CYC-002
title: "Application Layer must not have cyclic dependencies (package-based slice discovery)"
rule: Application services should have clear boundaries and no cycles.
constraint: "Application Layer must not have cyclic dependencies (package-based slice discovery)."
selects: "One slice per module root, holding the classes in <module>.application.. of that module (application.shared included); classes outside every module or outside the application layer are ignored."
checks: "The slices form no dependency cycle between modules' application layers. Slices are per module root, so a cycle between use cases or features inside one module is not detected here - DCA-CYC-005 covers the application layer per operation - and dependencies into domain or adapter classes do not count."
enforced_by: "CycleRules#DCA-CYC-002"
status: enforced
maturity: released
rule_set: cycles
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/CycleRules.java
tags: [cycles, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/CycleRules.cs
---

# Application Layer must not have cyclic dependencies (package-based slice discovery)

## Selection

One slice per module root, holding the classes in <module>.application.. of that module (application.shared included); classes outside every module or outside the application layer are ignored.

## Check

The slices form no dependency cycle between modules' application layers. Slices are per module root, so a cycle between use cases or features inside one module is not detected here - DCA-CYC-005 covers the application layer per operation - and dependencies into domain or adapter classes do not count.

## .NET reading

**Selection.** One slice per module root, holding the types in <module>.Application of that module and below (Application.Shared included); types outside every module or outside the application layer are ignored.

**Check.** The slices form no dependency cycle between modules' application layers. Slices are per module root, so a cycle between use cases or features inside one module is not detected here - DCA-CYC-005 covers the application layer per operation - and dependencies into domain or adapter types do not count.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a test, reformulated for Rust (workspace, source-test).

**Selection.** One slice per top-level module of every application crate, the shared module included; the items of the crate root belong to no slice.

**Check.** The slices form no dependency cycle through the paths their modules name. Cargo refuses a cycle between crates; inside one crate the compiler allows it. A cycle between use cases or features alone is also DCA-CYC-005's; one through the shared module is this rule's only. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-CYC-002",
        "Application Layer must not have cyclic dependencies (package-based slice discovery)",
        "Application services should have clear boundaries and no cycles",
        arch ->
            slices()
                .assignedFrom(
                    moduleLayerSlices(
                        arch, root -> root + "." + layout.applicationSubpackage()))
                .should()
                .beFreeOfCycles()
                .allowEmptyShould(true))
    .selecting(
        "One slice per module root, holding the classes in <module>.application.. of that"
            + " module (application.shared included); classes outside every module or outside"
            + " the application layer are ignored.")
    .checking(
        "The slices form no dependency cycle between modules' application layers. Slices are"
            + " per module root, so a cycle between use cases or features inside one module is"
            + " not detected here - DCA-CYC-005 covers the application layer per operation -"
            + " and dependencies into domain or adapter classes do not count.")
```

## Helpers

### `moduleLayerSlices`

```java
/**
   * One slice per module, holding that module's classes in the layer {@code layerOf} names.
   *
   * <p>Replaces {@code slices().matching(base + ".(*)." + layer + "..")}. A slice pattern needs a
   * capture group to derive the slice identity, and {@code (*)} is exactly one segment — so the
   * matching form only ever sliced modules that were direct children of the base package, and a
   * grouped or nested one was silently excluded from the cycle check. Assigning slices explicitly
   * uses {@link DcaArchitecture#moduleRootOf(String)} and therefore holds at any depth.
   */
  private static SliceAssignment moduleLayerSlices(
      DcaArchitecture arch, UnaryOperator<String> layerOf) {
    return new SliceAssignment() {

      @Override
      public SliceIdentifier getIdentifierOf(JavaClass javaClass) {
        String root = arch.moduleRootOf(javaClass.getPackageName());
        if (root == null) {
          return SliceIdentifier.ignore();
        }
        String layer = layerOf.apply(root);
        String pkg = javaClass.getPackageName();
        return pkg.equals(layer) || pkg.startsWith(layer + ".")
            ? SliceIdentifier.of(root)
            : SliceIdentifier.ignore();
      }

      @Override
      public String getDescription() {
        return "modules";
      }
    };
  }
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `moduleRootOf()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
    "DCA-CYC-002",
    "Application Layer must not have cyclic dependencies (package-based slice discovery)",
    "Application services should have clear boundaries and no cycles",
    arch => SliceRule(arch, layout, layout.ApplicationSegment, "the application layers of the modules should be free of cycles"))
    .Selecting(
        "One slice per module root, holding the types in <module>.Application of that module and "
        + "below (Application.Shared included); types outside every module or outside the "
        + "application layer are ignored.")
    .Checking(
        "The slices form no dependency cycle between modules' application layers. Slices are per "
        + "module root, so a cycle between use cases or features inside one module is not detected "
        + "here - DCA-CYC-005 covers the application layer per operation - and dependencies into "
        + "domain or adapter types do not count.",
        "break the cycle by moving the shared concept into one slice or behind a port")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
