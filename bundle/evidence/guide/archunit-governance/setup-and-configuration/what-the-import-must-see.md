---
type: Reference
title: Setup and Configuration — What the Import Must See
tags: [reference]
evidence_for: "/guide/archunit-governance/setup-and-configuration.md#what-the-import-must-see"
---

[Full node and context](/guide/archunit-governance/setup-and-configuration.md#what-the-import-must-see). This is an evidence excerpt; retain the parent selection and caveats.

### What the Import Must See

A rule can only report what the import found. `DcaArchitecture.load(layout)` reads the class path of
the running test and keeps every class below the base package — from the compiled classes of the
module under test and from jars alike. Jars matter: in a multi-module build every other module reaches
the test class path as a jar, and a module that is not imported has no contexts, no aggregates and no
violations. Every rule about it then passes.

Two mechanisms keep that silence from reading as success:

- `load` refuses an import that found no class below the base package while the project's own output
  — the directories on the test class path, test output and the DCA libraries left out — holds
  production classes elsewhere. A misspelt base package ends as a failed test that names one of those
  classes, not as a green suite. A test module that depends on no production module ends the same way
  when it has code of its own; when it has none, its siblings reach it only as jars, and a jar of a
  sibling module cannot be told from a third-party library.
- `DCA-STR-011` fails when no package declares `@BoundedContext`. The structural rules govern a module
  by its layers and need no declaration; the context-map and isolation rules select over the declared
  contexts, and without one they assert nothing. A code base that deliberately declares no context
  switches the rule off with a recorded reason. `DCA-STR-012` does the same for the layers: it fails
  when no package carries one of the configured layer segments.

A project without production code is none of these cases: there is nothing to govern yet. A class
that only starts the program is no production code either — a top-level class that extends and
implements nothing, declares no field and no nested type, takes no constructor parameter and whose
only declared method is `public static void main(String[])`, annotations allowed. That is the class an
application generator writes, so a freshly generated project counts as empty. The import finds no
other class, the project's output holds none either, so `load` passes and says so in the report, and
`DCA-STR-011` and `DCA-STR-012` pass as well. The shape decides, not an annotation. The suite is green
until the first class of another shape exists; from then on both mechanisms apply.

The module that runs the architecture test therefore depends on every module that holds production
code. Where a third-party artifact ships the project's own base package, narrow the import instead of
widening the test module:

```java
DcaArchitecture.load(
    DcaLayout.forBasePackage("com.company.project"),
    ImportOption.Predefined.DO_NOT_INCLUDE_TESTS,
    ImportOption.Predefined.DO_NOT_INCLUDE_JARS);   // sibling modules are then excluded as well
```

In .NET the assemblies are named instead of found: `DcaArchitecture.Load(layout, assemblies)` reads
exactly what it is passed, so the test project references every production project and passes every
assembly. `Load` refuses a run whose assemblies hold types of the project but none below the root
namespace, and `DCA-STR-011` and `DCA-STR-012` cover the missing declarations there under the same ids.
Assemblies without a type of the project other than the one that starts the program are a project
without production code: `Load` passes with a notice, and so do both rules. The type that starts the
program is the `Program` the compiler writes for top-level statements, or a class whose only method is
a static `Main` — so the application `dotnet new web` writes starts green.
