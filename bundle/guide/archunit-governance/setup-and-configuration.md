---
type: Section
title: Setup and Configuration
chapter: ArchUnit Governance for Domain-Centric Architecture
source: guide
resource: dca-guide/topics/archunit-governance.md
tags: [guide, section]
---

The DCA rules ship as a library — `dev.domaincentric:dca-archunit` — pinned to the building blocks
your code implements (`dev.domaincentric:dca-building-blocks`). A project adds one dependency and one
test class; the rule categories below explain what that class checks and serve as templates for the
project-specific rules you add next to it.

### Gradle Dependency

```kotlin
dependencies {
    implementation("dev.domaincentric:dca-building-blocks:0.4.0")
    testImplementation("dev.domaincentric:dca-archunit:0.13.0")     // brings ArchUnit
    testImplementation("org.junit.jupiter:junit-jupiter")
}
```

### Maven Dependency

```xml
<dependency>
    <groupId>dev.domaincentric</groupId>
    <artifactId>dca-archunit</artifactId>
    <version>0.13.0</version>
    <scope>test</scope>
</dependency>
```

### Basic Test Class Structure

```java
package com.company.project;

import dev.domaincentric.dca.archunit.DcaLayout;
import dev.domaincentric.dca.archunit.junit.DcaArchitectureTest;

/**
 * Runs the whole DCA rule catalog against this code base.
 * Every rule appears as one dynamic test, named "[DCA-TAC-001] Aggregate roots must …".
 */
class ArchitectureTest extends DcaArchitectureTest {

    @Override
    protected DcaLayout layout() {
        return DcaLayout.forBasePackage("com.company.project");
    }
}
```

That is the complete test. `DcaLayout` tells the rules where your code lives; its defaults are the
package conventions of this guide (`domain`, `application`, `adapter/incoming`, `adapter/outgoing`,
`infrastructure`, `*UseCase`, `*InputPort`). Deviations are declared, not hidden:

```java
DcaLayout.forBasePackage("com.company.project")
    .withIncomingSubpackage("in")                 // adapter/in instead of adapter/incoming
    .withOutgoingSubpackage("out")
    .withUseCaseSuffix("ApplicationService")
    .withControllerSuffix("Page")
    .withTimestampTypes("com.company.platform.Timestamp")   // what a domain event stores its time in
    .withReconstitutingFactories("rehydrate")      // the factory that rebuilds a stored aggregate
    .allowingInDomain("org.jmolecules..")         // extra third-party packages tolerated in the domain
    .withFrameworkAnnotations(FrameworkAnnotations.jakarta());   // default: spring()
```

The rules never name a framework. Where a rule needs one — the optional stereotype of a use case, the
annotations a domain model must not carry, the transactional annotation, the controller stereotypes,
a module system's declarations — it reads a *role* from `FrameworkAnnotations`: `injectable`,
`webController`, `restController`, `transactional`, `eventListener`, `moduleDeclaration`,
`publishedInterface`, `persistenceEntity`, `injectionSite`, `persistenceMapping`, `transportStatus`,
and the two the rules match as class dependencies rather than as annotations, `transactionApi` and
`transactionManager`. Each role is a list of fully qualified names.
Presets fill them: `spring()` (the default), `jakarta()` (CDI scopes, JAX-RS, JTA, JPA), `quarkus()`,
`micronaut()`, and `none()` for a hand-wired application. Adjust a single role when your platform
has its own annotation:

```java
DcaLayout.forBasePackage("com.company.project")
    .withFrameworkAnnotations(
        FrameworkAnnotations.jakarta().withRestController("com.company.platform.Endpoint"));
```

A role may hold several annotations because frameworks overlap: the Spring preset accepts Spring's
`@Transactional` and JTA's `jakarta.transaction.Transactional` alike (Spring honours both), the
Micronaut preset its own and JTA's. A rule that requires the role accepts any of them; a rule that
forbids it forbids all of them.

An empty role is not an error: a rule that forbids it has nothing to forbid, a rule that requires it
selects nothing, and the rules about transactions then count only the explicit `TransactionBoundary`.

The same idea covers the building blocks themselves. The rules do not name `AggregateRoot`,
`Repository` or `InputPort` as types either — they read a *role* from `DcaMarkers`, resolved by fully
qualified name, and the default vocabulary is the one the building blocks ship. A code base that
already has its own markers, or another library's, keeps them and says so once:

```java
DcaLayout.forBasePackage("com.company.project")
    .withMarkers(
        DcaMarkers.dca()
            .named("company")
            .withAggregateRoot("com.company.platform.ddd.AggregateRoot")
            .withRepository("com.company.platform.ddd.Repository"));
```

It is then governed by the whole catalog, instead of switching off the rules that would have selected
nothing. `withRole("aggregateRoot", "...")` sets a role by name where the code is generated rather
than written. A role names one type and must not be blank: an empty role would select nothing
and report success, which is the failure mode these rules exist to prevent. Selection is by
assignability, so the marker may be an interface or a base class. A code base that marks its building
blocks with annotations instead points the role at the annotation —
`withValue(DcaMarker.ofAnnotation("com.company.platform.ddd.ValueObject"))` — or, while a migration has
both, at either: `DcaMarker.anyOf(DcaMarker.ofType(...), DcaMarker.ofAnnotation(...))`. The annotation
counts on the class and on its supertypes. A package never names a building block: it says where a
type sits, not what it is, and the role refuses it. The test report
names the vocabulary in use — `building block markers: dca (library default)`, or the name and the
roles that differ — so a wrong vocabulary is visible instead of silently selecting nothing.

Three roles name annotations rather than supertypes: `boundedContext` and `sharedKernel` on a
`package-info`, `integrationEventType` on an integration event. A project's own `@BoundedContext(name,
description)` serves like the library's; the rules read its members by name from the compiled class,
so `CLASS` retention is enough, and a member the rules need and the annotation lacks is reported with
package and member. When no package declares a shared kernel, `{base}.sharedkernel` (the configured
sub-package) is taken as one. The relationship annotations (`@Upstream`, `@ExternalUpstream`,
`@Partnership`, `@OpenHostService`) stay the library's: the rules read their nested values.

Commands and queries are roles too. The rules recognise them by name by default — a use case's input
ending in `Command` or `Query` — and a code base that names every input `…Command`, the read-only
ones included, would have its queries reported as commands. It points the roles at what tells them
apart in its code: `DcaMarkers.dca().withCommand(DcaMarker.ofType("com.company.platform.Command"))`, or
an annotation. Renaming the read-only inputs `…Query` is the other way out.

The layers are found the same way. By default a layer is its package below a module root —
`domain`, `application`, `adapter.incoming`, `adapter.outgoing`, `infrastructure`. A code base whose
packages say it differently names the package, or the annotation it already uses for the layer:

```java
DcaLayout.forBasePackage("com.company.project")
    .withOutgoingAdapter(DcaMarker.anyOf(
        DcaMarker.ofPackage("adapter.out"),
        DcaMarker.ofAnnotation("com.company.platform.arch.OutgoingAdapterLayer")));
```

An annotation on a `package-info` holds for the whole package tree below it; one on a single class
places that class, wherever it sits. The annotation wins over the path, and the report lists every
package where it overrides one, and every package that declares another layer than a package above
it — one layer per subtree. In .NET the attribute sits on the type, as an assembly attribute that
names a namespace (it holds for that namespace and the ones below), or on the whole assembly; the
type's own wins, then the named namespace, then the assembly, then the path. The library ships no annotations of its own for layers or roles; it
reads the ones a project has. Which kind fits which: a layer by package or annotation, a building
block by supertype or annotation, a command and a query also by name. `DCA-LAY-007` (experimental)
lists the classes of a module that sit in no layer — a mapper beside the adapter packages, a class
whose layer is declared only on its neighbour — because every rule written for a layer passes over
them.

A few conventions are settings of the layout, so a code base that chose differently says so once
instead of switching rules off:

```java
DcaLayout.forBasePackage("com.company.project")
    .withExcludedPackages("com.company.project.boot")   // a start-up module named like a layer
    .withInputPortSuffix("UseCase")                      // DCA-NAM-003: interfaces named *UseCase
    .withLocalOutputPorts("com.company.project.platform.LocalPort"); // DCA-USE-013: never remote
```

A local output port is one that never leaves the process — a hasher, a clock, a metrics port — so a
use case may call it inside its transaction; selection is by assignability, so one own supertype
covers them all.

Usually you name no preset at all: `DcaLayout.forBasePackage` detects the framework on the test class
path and picks the matching preset — Spring when it finds nothing — and the test report names the
choice as its first entry: `framework annotations: quarkus (detected; also jakarta)`, `spring
(default)`, `spring (default; undecided: micronaut, quarkus)` when two frameworks of equal standing are
present and none is chosen, `jakarta (explicit)`. A wrong default is therefore visible instead of silently selecting
nothing. To choose by hand without code, put `dca.framework=micronaut` into `dca-archunit.properties`;
an explicit `withFrameworkAnnotations(...)` in code wins over both. A framework the library does not
know ships its preset in a library of its own — one class implementing
`FrameworkAnnotationsProvider`, one `META-INF/services` line — and is detected, selectable and reported
like a built-in.

Without JUnit — from any test framework or a build step:

```java
DcaArchitecture arch = DcaArchitecture.load(DcaLayout.forBasePackage("com.company.project"));
DcaRules.checkAll(arch);          // throws on the first violated rule; checkAll(arch, selection) to tune
```

Which rules run, and how strictly, is the subject of [Tuning the Rule Catalog](#tuning-the-rule-catalog).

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

### Adding Project-Specific Rules

The library covers the architecture; your project has rules of its own (a forbidden legacy package, a
naming rule for a protocol). Write them with plain ArchUnit next to the catalog test:

```java
package com.company.project;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.*;

@AnalyzeClasses(
    packages = "com.company.project",
    importOptions = {
        ImportOption.DoNotIncludeTests.class,
        ImportOption.DoNotIncludeJars.class
    }
)
public class ProjectRulesTest {

    @ArchTest
    static final ArchRule no_legacy_persistence =
        noClasses()
            .that().resideInAPackage("..domain..")
            .should().dependOnClassesThat()
                .resideInPackage("com.company.legacy..");
}
```

**Key Annotations:**
- `@AnalyzeClasses` - Defines which packages to analyze
- `@ArchTest` - Marks a field or method as an architecture test
- `importOptions` - Excludes tests and external libraries from analysis

The rule categories below are written in this plain form: they show what each `DCA-*` rule
checks and how to express a rule of the same kind yourself.

### .NET: ArchUnitNET

The same catalog exists for C# — `DomainCentric.ArchRules` on ArchUnitNET, with the xUnit base
class `DomainCentric.ArchRules.Xunit`. Rule ids are identical to the Java library's, so a team, a
review checklist or a knowledge base can speak of `DCA-TAC-001` in either language.

```text
dotnet add package DomainCentric.BuildingBlocks            # production projects
dotnet add package DomainCentric.ArchRules.Xunit           # the architecture test project
```

```csharp
using System.Reflection;
using DomainCentric.ArchRules;
using DomainCentric.ArchRules.Xunit;

public sealed class ArchitectureTest : DcaArchitectureTest
{
    protected override DcaLayout Layout => DcaLayout.ForRootNamespace("Company.Project");

    protected override IEnumerable<Assembly> Assemblies =>
        new[] { typeof(Company.Project.Cart.CartContext).Assembly, typeof(Program).Assembly };
}
```

Every rule runs as its own theory case named by id. The rules work on namespaces, so one project
per bounded context is fine — pass all assemblies. Differences worth knowing:

- **Debug builds only.** `DcaArchitecture.Load` refuses optimized assemblies: the compiler emits async
  state machines as structs there, and ArchUnitNET drops them, which would hide every dependency
  that occurs only inside an `async` method. `dotnet test` builds Debug by default.
- **Context declaration** is a marker class in the context's root namespace carrying
  `[BoundedContext]`, not a `package-info`.
- **Framework types by role, too.** `FrameworkTypes.AspNetCore()` is the default (controller base
  class, `[ApiController]`, page-model base, `TransactionScope`); `FrameworkTypes.None()` leaves every
  role empty, a `with` expression adjusts one. .NET has no injectable stereotype, so the **Java rules
  that check only a container stereotype** are listed as *not applicable*; six `DCA-NET`
  rules exist only for .NET (synchronous domain, `Async` suffix on port methods, an awaitable and
  cancellable use-case contract, records for values and ids, no persistence framework in the
  application layer). Two of those six — the synchronous domain and the persistence-free application
  layer — say something about architecture rather than about C#; Java has no twin for them yet, and
  their `checks` texts say so.
- **No baseline dial** (`frozen`): ArchUnitNET has no `FreezingArchRule`; lower such rules to a warning
  instead. The `dca-archunit.properties` keys are otherwise the same.

---

## Related mentions (heuristic)

- [TransactionBoundary](/marker/application/transactionboundary.md)
- [InputPort](/marker/port-in/inputport.md)
- [UseCase<INPUT, OUTPUT>](/marker/port-in/usecase.md)
- [Repository<T, ID>](/marker/port-out/repository.md)
- [@BoundedContext](/marker/strategic/boundedcontext.md)
- [@ExternalUpstream](/marker/strategic/externalupstream.md)
- [@OpenHostService](/marker/strategic/openhostservice.md)
- [@Partnership](/marker/strategic/partnership.md)
- [@Upstream](/marker/strategic/upstream.md)
- [AggregateRoot<T, ID>](/marker/tactical/aggregateroot.md)

## Evidence slices

- [Overview](/evidence/guide/archunit-governance/setup-and-configuration/overview.md)
- [Gradle Dependency](/evidence/guide/archunit-governance/setup-and-configuration/gradle-dependency.md)
- [Maven Dependency](/evidence/guide/archunit-governance/setup-and-configuration/maven-dependency.md)
- [Basic Test Class Structure](/evidence/guide/archunit-governance/setup-and-configuration/basic-test-class-structure.md)
- [What the Import Must See](/evidence/guide/archunit-governance/setup-and-configuration/what-the-import-must-see.md)
- [Adding Project-Specific Rules](/evidence/guide/archunit-governance/setup-and-configuration/adding-project-specific-rules.md)
- [.NET: ArchUnitNET](/evidence/guide/archunit-governance/setup-and-configuration/net-archunitnet.md)
