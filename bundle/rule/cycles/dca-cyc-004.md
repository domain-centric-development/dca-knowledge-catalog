---
type: Rule
id: DCA-CYC-004
title: Incoming Adapter Packages must not have cyclic dependencies
rule: Incoming adapters should have clear boundaries and no cycles.
constraint: Incoming Adapter Packages must not have cyclic dependencies.
selects: "One slice per module root, holding the classes in <module>.adapter.incoming.. of that module; everything else is ignored."
checks: "The slices form no dependency cycle between modules' incoming adapters. Slices are per module root, so a cycle inside one module's incoming adapters is not detected here, and dependencies into other layers do not count. DCA-CYC-005 covers the application layer per operation; no rule slices the adapters within a module."
enforced_by: "CycleRules#DCA-CYC-004"
status: enforced
maturity: released
rule_set: cycles
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/CycleRules.java
tags: [cycles, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/CycleRules.cs
---

# Incoming Adapter Packages must not have cyclic dependencies

## Selection

One slice per module root, holding the classes in <module>.adapter.incoming.. of that module; everything else is ignored.

## Check

The slices form no dependency cycle between modules' incoming adapters. Slices are per module root, so a cycle inside one module's incoming adapters is not detected here, and dependencies into other layers do not count. DCA-CYC-005 covers the application layer per operation; no rule slices the adapters within a module.

## .NET reading

**Selection.** One slice per module root, holding the types in <module>.Adapter.Incoming of that module and below; everything else is ignored.

**Check.** The slices form no dependency cycle between modules' incoming adapters. Slices are per module root, so a cycle inside one module's incoming adapters is not detected here, and dependencies into other layers do not count. DCA-CYC-005 covers the application layer per operation; no rule slices the adapters within a module.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a test, reformulated for Rust (workspace, source-test).

**Selection.** One slice per module directly below the incoming module of every adapters crate; items of the incoming module itself belong to no slice.

**Check.** The slices form no dependency cycle through the paths their modules name. Cargo refuses a cycle between crates; inside one crate the compiler allows it. A path from the incoming into the outgoing module is DCA-HEX-006's. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-CYC-004",
        "Incoming Adapter Packages must not have cyclic dependencies",
        "Incoming adapters should have clear boundaries and no cycles",
        arch ->
            slices()
                .assignedFrom(
                    moduleLayerSlices(
                        arch,
                        root ->
                            root
                                + "."
                                + layout.adapterSubpackage()
                                + "."
                                + layout.incomingSubpackage()))
                .should()
                .beFreeOfCycles()
                .allowEmptyShould(true))
    .selecting(
        "One slice per module root, holding the classes in <module>.adapter.incoming.. of"
            + " that module; everything else is ignored.")
    .checking(
        "The slices form no dependency cycle between modules' incoming adapters. Slices are"
            + " per module root, so a cycle inside one module's incoming adapters is not"
            + " detected here, and dependencies into other layers do not count. DCA-CYC-005"
            + " covers the application layer per operation; no rule slices the adapters within"
            + " a module.")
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
    "DCA-CYC-004",
    "Incoming Adapter Namespaces must not have cyclic dependencies",
    "Incoming adapters should have clear boundaries and no cycles",
    arch => SliceRule(arch, layout, $"{layout.AdapterSegment}.{layout.IncomingSegment}", "the incoming adapters of the modules should be free of cycles"))
    .Selecting(
        "One slice per module root, holding the types in <module>.Adapter.Incoming of that module "
        + "and below; everything else is ignored.")
    .Checking(
        "The slices form no dependency cycle between modules' incoming adapters. Slices are per "
        + "module root, so a cycle inside one module's incoming adapters is not detected here, and "
        + "dependencies into other layers do not count. DCA-CYC-005 covers the application layer "
        + "per operation; no rule slices the adapters within a module.",
        "break the cycle by moving the shared concept into one slice or behind a port")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
