---
type: Reference
title: DcaArchitecture
subject: architecture
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/DcaArchitecture.java
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/DcaArchitecture.cs
tags: [reference, archunit, archunitnet]
---

The classes under test together with the `DcaLayout` that describes them, plus the
discovery helpers every DCA rule builds on: which packages are bounded contexts, where the shared
kernel lives, which annotations a `package-info` carries.

Create one instance per test run and pass it to every rule — class import and context
discovery are cached.

## How the rules find their subjects (Java)

- **Bounded contexts** are declared: a package whose `package-info` carries `@BoundedContext`, at any depth below the base package. `boundedContexts()` lists them; `contextName(...)` names one relative to the base package (`sales.order`).
- **The shared kernel** is the package carrying `@SharedKernel` (`sharedKernelPackage()`).
- **Module roots** are structural: the shortest package prefix below the base package whose next segment is a layer segment (`domain`, `application`, `adapter`). No annotation is needed, so a module that is deliberately not a bounded context is still governed by the layer rules. The shared kernel is a module root when it owns a layer; `isolatedModuleRoots()` is every module root except the shared kernel.
- The `all*Patterns()` accessors expand over **module roots**, the `context*Patterns()` accessors over **declared bounded contexts**. Rule nodes name the accessors they use under *Architecture queries*.

## Java API: `DcaArchitecture`

### Construction and access

#### `static DcaArchitecture load(DcaLayout layout)`

Imports all production classes below the layout's base package, using the class path of the
calling test.

Jars and archives are imported as well, because `importPackages` already restricts the
result to the base package: in a multi-module build the other modules reach the test class path
as jars, and excluding those would leave their contexts undiscovered while every rule still
reported success. A project whose base package is also shipped by a third-party artifact
narrows the import with `load(DcaLayout,`.

Test code is excluded, the architecture test itself included.

#### `static DcaArchitecture load(DcaLayout layout, ImportOption... importOptions)`

Imports the base package under the given import options instead of the defaults — for a class
path the defaults read too broadly, such as a third-party artifact that ships the project's own
base package (`ImportOption.Predefined.DO_NOT_INCLUDE_JARS` keeps it out, at the price of
the sibling modules of a multi-module build).

#### `static boolean isEntryPoint(JavaClass javaClass, JavaClasses classes)`

Whether the class only starts the program — the shape an application generator writes before
any production code exists. Such a class is a top-level class that extends nothing, implements
nothing and declares no field and no nested type; its only declared method is `public static void main(String[])`, its constructors take no parameter (the implicit default one, or a
private one), and it may carry annotations. Synthetic methods the compiler writes for a lambda
inside `main` are part of `main`. Every other class is production code.

#### `boolean holdsProductionCode()`

Whether the imported classes hold production code: a class that is not a program entry point. A
project whose only class starts the program holds none yet.

#### `Optional<String> noProductionCodeNotice()`

Set when `load` found no production code at all — nothing below the base package and
nothing in the project's own output but, at most, classes that only start the program: a
project that holds no production code yet. Every rule passes on it; the notice says why the
suite is green.

#### `static DcaArchitecture of(DcaLayout layout, JavaClasses classes)`

Wraps already imported classes — for tests and custom importers.

#### `DcaLayout layout()`

#### `JavaClasses classes()`

### Bounded-context discovery

#### `Map<String, BoundedContext> boundedContexts()`

All packages whose `package-info` carries `BoundedContext`, keyed by package name,
in encounter order. Discovery is by annotation, so a context may sit at any depth below the
base package — see `rootContextPackage(String)`.

#### `List<String> boundedContextPackages()`

Package names of all bounded contexts (no pattern suffix).

#### `String[] boundedContextPatterns()`

Bounded-context patterns, e.g. `com.acme.shop.cart..`.

#### `String[] boundedContextPatternsExcluding(String contextPackage)`

Bounded-context patterns without the given context package.

#### `Optional<String> sharedKernelPackage()`

The package annotated with `SharedKernel` — or with the annotation the `sharedKernel` marker role names — at whatever depth below the base package it sits. Where no
package carries it, the conventional package `.` is the
shared kernel when it holds classes: a project that has not declared its kernel yet still gets
the kernel's exemption from module isolation.

#### `String rootContextPackage(String fullPackageName)`

The root package of the bounded context (or shared kernel) that a fully qualified package
belongs to — the nearest ancestor at or below the base package whose `package-info`
carries `BoundedContext` or `SharedKernel`.

Because the declaration is the annotation and not the position in the tree, a context may
sit at any depth: `com.acme.shop.cart.domain.model → com.acme.shop.cart` when `cart` is annotated, and `com.acme.shop.sales.order.domain.model → com.acme.shop.sales.order` when `sales.order` is. A single-context application may
annotate the base package itself.

Falls back to the direct sub-package of the base package when no ancestor is annotated, so
that a project which has not declared its contexts yet still groups classes the way it used to.
Such a package is not a discovered context; whether it owns layers — and is therefore governed
— is decided structurally by `moduleRoots()`, not by this fallback.

#### `String contextName(String contextPackage)`

The identifier of a context package: its name relative to the base package, e.g. `com.acme.shop.cart → cart` and `com.acme.shop.sales.order → sales.order`.

This is the name a context is referenced by in `@Upstream(context = ...)`, in the
rendered context map, and in rule messages. It deliberately matches the identifier a module
system derives from the package tree - the package name trailing the base package - so a module
declaration and the context map agree without a mapping layer. For a context that is a direct
child of the base package it is the last segment, so nothing changes for a flat layout; grouped
contexts keep their group in the name, which is also what makes them unambiguous — two contexts
named `order` under different groups would otherwise collide.

#### `static String simpleContextName(String contextPackage)`

Last segment of a package: `com.acme.shop.cart → cart`.

### package-info annotations

#### `<T extends Annotation> Optional<T> packageAnnotation(String packageName, Class<T> annotationType)`

A single annotation from the package's `package-info`, if present.

Read from the imported bytecode, never by loading the `package-info` class: the
classes under test need not be loadable, and an annotation retained only in the class file is
enough. For `BoundedContext` and `SharedKernel` the annotation looked for is the
one the layout's marker role names (`boundedContext()`, `sharedKernel()`); a project's own annotation is then answered as the library type,
its members read by name.

#### `<T extends Annotation> List<T> packageAnnotations(String packageName, Class<T> annotationType)`

All instances of a repeatable annotation from the package's `package-info` — the one
written directly and those inside its container — read from the bytecode like `packageAnnotation(String,`.

### Module discovery — structural, unlike context discovery

#### `List<String> moduleRoots()`

Every package that owns a DCA layer, in encounter order — the roots the layer rules apply to.

**Why this is not the same as `boundedContexts()`.** Being a bounded context is a
strategic statement: it is declared with `@BoundedContext` and it decides isolation, the
context map, upstream relationships. Owning a `domain`/`application`/`adapter` layer is a structural fact, and the layer rules — the domain knows no infrastructure,
transactions are an application concern, a `Command` lives in `application` — apply
to it either way. A module that is deliberately *not* a bounded context (an operational
backoffice reading other contexts' data, say) still follows DCA layering and must still be
governed.

A root is the **shortest** package prefix at or below the base package whose remainder
starts with a layer segment. Shortest wins so that an adapter's own `domain` package — an
outgoing adapter mapping to a foreign model — stays inside its module instead of becoming a
root of its own: for `base.cart.adapter.outgoing.domain.Foo` the root is `base.cart`, not `base.cart.adapter.outgoing`.

Because the test is structural, a module is found at any depth and without any annotation —
which is what keeps a grouped or nested layout governed. The isolation rules select over module
roots as well (`isolatedModuleRoots()`), so a module that declares nothing can neither
reach into a neighbour's internals nor have its own internals reached into. Declaring a module
a bounded context decides its place on the context map, nothing more.

#### `Optional<String> baseModuleRootNotice()`

A finding about the layout itself, or empty: the base package resolves as a module root next to
other module roots. That happens when a package directly below the base package is named like a
layer - a boot module in `.application`, say - and it makes every module a
neighbour of every other, because each one lies inside `..`. `withExcludedPackages(String...)` leaves such a module out.

#### `List<String> isolatedModuleRoots()`

The module roots the isolation rules govern: every module root except the shared kernel. The
shared kernel is a module root too (it may own `domain`, `application` and `adapter` packages), but everyone may depend on it, and what *it* may depend on is `DCA-STR-002`'s business.

#### `String[] moduleRootPatternsExcluding(String moduleRoot)`

Package patterns of every isolated module root except the given one — `root..` each.
Built from `isolatedModuleRoots()`, so an undeclared module is a forbidden target like
any other, not only a governed source.

#### `String[] publishedPackagePatternsExcluding(String moduleRoot)`

The published packages of every isolated module root except the given one: `root.api..`
(synchronous, in-process) and `root.events..` (asynchronous), with the segment names
taken from `publishedSubpackages()`. These are DCA's in-process contract
convention — package names, a convention of the architecture and not of any framework — and the
only part of a foreign module an adapter may depend on.

#### `java.util.Set<String> layerSegments()`

The layer sub-package names of this layout: `domain`, `application`, `adapter`.

#### `String moduleRootOf(String packageName)`

The module root of a package, or `null` when the package carries no layer segment — the
global infrastructure package, for instance, or a plain support package.

### Layer placement — annotation on the class, then on its package tree, then the path

#### `Optional<Placement> placement(JavaClass javaClass)`

The layer a class sits in, or empty. A layer annotation the layout names on the class wins;
then one on the `package-info` of its package or the nearest package above it (a
declaration holds for its whole subtree); then the path below its module root. Without layer
annotations in the layout this is the path alone, exactly the packages the `all…Patterns`
name.

#### `String moduleRootOf(JavaClass javaClass)`

The module root a class belongs to — by its placement, else by its path; null for neither.

#### `DescribedPredicate<JavaClass> inLayer(DcaLayout.Layer layer)`

Classes the layout places in the given layer.

#### `DescribedPredicate<JavaClass> inLayerOf(DcaLayout.Layer layer, String moduleRoot)`

Classes the layout places in the given layer of the given module root.

#### `DescribedPredicate<JavaClass> inLayerSegment(DcaLayout.Layer layer, String segment)`

Classes in a sub-package of their layer's package — `...`.

#### `DescribedPredicate<JavaClass> inDomain()`

#### `DescribedPredicate<JavaClass> inDomainModel()`

The domain model: `...`.

#### `DescribedPredicate<JavaClass> inApplication()`

#### `DescribedPredicate<JavaClass> inSharedOutputPorts()`

The output ports shared by one context's use cases: `...`.

#### `DescribedPredicate<JavaClass> inIncomingAdapter()`

#### `DescribedPredicate<JavaClass> inOutgoingAdapter()`

#### `DescribedPredicate<JavaClass> inAdapter()`

Classes in either adapter layer, or below a module root's adapter package outside both — the
`.adapter..` the path rules have always meant.

#### `DescribedPredicate<JavaClass> inInfrastructure()`

#### `List<String> layerNotices()`

Findings about the layout's layer declarations: a package whose annotation names another layer
than its path, and a package that declares another layer than a package above it. Notices in
the report, not failures — a migration keeps path and annotation side by side.

### Pattern helpers: context* over declared bounded contexts, all* over module roots

#### `String[] contextDomainPatterns()`

#### `String[] contextDomainModelPatterns()`

#### `String[] contextApplicationPatterns()`

#### `String[] contextAdapterPatterns()`

#### `String[] allApplicationPatterns()`

Application-layer patterns of every module root — the discovery equivalent of the former `base.*.application..` wildcard, which matched a direct child of the base package and nothing
else. Built from `moduleRoots()`, so it holds at any depth.

#### `String[] allAdapterPatterns()`

Adapter patterns of every module root.

#### `String[] allSharedOutputPortPatterns()`

Shared-output-port patterns (`application.shared`) of every module root.

#### `String[] allDomainPatterns()`

Domain-layer patterns of every module root.

#### `String[] allDomainModelPatterns()`

Domain-model patterns of every module root.

#### `String[] allIncomingAdapterPatterns()`

Incoming-adapter patterns of every module root.

#### `String[] allOutgoingAdapterPatterns()`

Outgoing-adapter patterns of every module root.

#### `List<String> infrastructurePackages()`

The infrastructure packages of this architecture: the global one (`base.infrastructure`)
and every isolated module's own (`base.cart.infrastructure`), each without pattern
suffix. A module's infrastructure is not a layer — it does not make the module a root — but it
is an implementation detail like the global one, and the rules that keep implementation details
out of the inner layers treat both alike.

The shared kernel's `infrastructure` package is deliberately not in this list. The
shared kernel is the one package everyone may depend on; what it keeps under `infrastructure` — a project-wide lifecycle annotation, say — is shared support, not a detail of
one module that another module's adapter would be reaching into.

#### `String[] allInfrastructurePatterns()`

`infrastructurePackages()` as patterns, `package..` each.

#### `DescribedPredicate<JavaClass> infrastructureImplementation()`

Classes residing in an infrastructure package — the package itself or any sub-package, with an
exact segment boundary: `base.infrastructure.Wiring` counts, `base.infrastructurex.Other` does not.

#### `List<String> packagesBelowBase()`

Every package at or below the base package that an imported class lives in, together with all
its ancestors down to the base package, in encounter order. This is the set of packages that
may carry a `package-info` declaration.

#### `static boolean inPackageTree(String packageName, String root)`

True when `packageName` is `root` itself or a sub-package of it.

## .NET twin: `DcaArchitecture` in `DomainCentric.ArchRules`

The types under test together with the `DcaLayout` that describes them, plus the
discovery helpers every DCA rule builds on: which namespaces are bounded contexts, where the shared
kernel lives, which context-level attributes a namespace carries.

Create one instance per test run and pass it to every rule — the ArchUnitNET import and the
context discovery are cached.

Context-level declarations (`[BoundedContext]`, `[SharedKernel]`, `[Upstream]`, …)
are read with reflection from a *marker class* that resides directly in the context's root
namespace — the .NET stand-in for Java's `package-info`. Therefore the assemblies passed to
`Load(DcaLayout, Assembly[])` must be the loaded runtime assemblies. The context and
shared-kernel attributes are matched by the full type name their marker role names
(`BoundedContext`, `SharedKernel`), so a project's own
attribute serves like the library's.

### .NET API

| Member | Summary |
|---|---|
| `sealed record Placement(DcaLayout.Layer Layer, string LayerNamespace, PlacementSource Source)` | Where a type sits: its layer, the namespace that placed it there — the namespace an assembly attribute names, the type's own namespace for an attribute on the type, the namespace the assembly's types share for an attribute on the assembly, `<root>.<segment>` for the path — and how. |
| `enum PlacementSource` | How a `Placement` was found, in precedence order. |
| `string? NoProductionCodeNotice` | Set when `Load(DcaLayout, Assembly[])` found no production code at all — the passed assemblies hold no type of the project, below the root namespace or elsewhere: a project that holds no production code yet. Every rule passes on it; the notice says why the suite is green. |
| `static DcaArchitecture Load(DcaLayout layout, params Assembly[] assemblies)` | Imports every type of the given assemblies that resides in the layout's root namespace (or below). Pass the production assemblies of the application, e.g. `typeof(Program).Assembly` or one assembly per bounded context.  **Run architecture tests against Debug builds.** In a Release build the C# compiler emits async state machines as structs, and ArchUnitNET drops those compiler-generated value types — every dependency that occurs only inside an `async` method body becomes invisible to dependency rules. In a Debug build the state machine is a class whose dependencies ArchUnitNET attributes to the declaring type. This method therefore refuses JIT-optimized assemblies; use `Load(DcaLayout, bool, Assembly[])` with `allowOptimizedAssemblies: true` to accept the blind spot knowingly. |
| `static DcaArchitecture Load(DcaLayout layout, bool allowOptimizedAssemblies, params Assembly[] assemblies)` | Like `Load(DcaLayout, Assembly[])`; with `allowOptimizedAssemblies` set, Release-built assemblies are accepted although dependencies inside `async` method bodies are then not analysed. |
| `static bool IsEntryPoint(Type type)` | Whether the type only starts the program — the shape an application generator writes before any production code exists: the `Program` the compiler writes for top-level statements, or a class whose only method is a static `Main`. Such a type is a top-level class that derives from nothing but `object`, implements no interface, declares no field, property, event or nested type and no constructor with a parameter, and whose only method is a static `Main` or the compiler's entry method of top-level statements. Attributes are allowed, and what the compiler writes for the body of `Main` (closures, local functions, cached delegates, state machines) is part of `Main`. Every other type is production code. |
| `bool HoldsProductionCode` | Whether the assemblies hold production code below the root namespace: a type of the project that is not a program entry point (`IsEntryPoint`). A project whose only type starts the program holds none yet. Without assemblies — an architecture built by the caller — every type below the root namespace counts. |
| `static DcaArchitecture Of(DcaLayout layout, Architecture architecture, params Assembly[] assemblies)` | Wraps an already built ArchUnitNET architecture — for tests and custom loaders. |
| `DcaLayout Layout` |  |
| `Architecture Architecture` | The ArchUnitNET model of the imported types. |
| `IEnumerable<IType> Types` | Imported types below the root namespace (ArchUnitNET model, referenced types excluded). |
| `IType? TypeNamed(string? fullName)` | The imported type of that full name below the root namespace, or `null` — to place a reflected type. |
| `IEnumerable<Class> Classes` | Imported classes below the root namespace. |
| `IEnumerable<Interface> Interfaces` | Imported interfaces below the root namespace. |
| `IReadOnlyDictionary<string, BoundedContextAttribute> BoundedContexts` | All namespaces at or below the root namespace that carry a `[BoundedContext]` marker class, keyed by namespace, in encounter order. A context may sit at any depth (`Acme.Shop.Cart`, `Acme.Shop.Sales.Order`, or the root namespace itself); the declaration is the attribute, not the position in the namespace tree. |
| `IReadOnlyList<string> BoundedContextNamespaces` | Namespaces of all bounded contexts (plain names). |
| `string[] BoundedContextPatterns()` | Bounded-context patterns, e.g. the regex for `Acme.Shop.Cart` and below. |
| `string[] BoundedContextPatternsExcluding(string contextNamespace)` | Bounded-context patterns without the given context namespace. |
| `string? SharedKernelNamespace` | The namespace, at whatever depth below the root, whose marker class carries `[SharedKernel]` — or the attribute the `SharedKernel` role names. Where no namespace carries it, the conventional namespace `Root.<SharedKernelSegment>` is the shared kernel when it holds types: a project that has not declared its kernel yet still gets the kernel's exemption from module isolation. |
| `string? RootContextNamespace(string fullNamespace)` | The root namespace of the bounded context (or shared kernel) a full namespace belongs to — the nearest ancestor at or below the root namespace whose marker class carries `[BoundedContext]` or `[SharedKernel]`: `Acme.Shop.Cart.Domain.Model → Acme.Shop.Cart` when `Cart` is declared, `Acme.Shop.Sales.Order.Domain.Model → Acme.Shop.Sales.Order` when `Sales.Order` is.  Falls back to the direct child namespace of the root when no ancestor is declared, so that a project which has not declared its contexts yet still groups types the way it used to. Such a namespace is not a discovered context; whether it owns layers — and is therefore governed — is decided structurally by `ModuleRoots`, not by this fallback.  the context root namespace, or `null` for namespaces outside the root namespace |
| `string ContextName(string contextNamespace)` | The identifier of a context: its namespace relative to the root namespace — `Acme.Shop.Cart → Cart`, `Acme.Shop.Sales.Order → Sales.Order`. For a single-context application whose root namespace is the context, the root's last segment. Unambiguous for grouped contexts, where the last segment alone would not be; identical to the last segment for a context that is a direct child of the root, so existing `[Upstream("Cart")]` declarations keep working. |
| `IReadOnlyList<string> ModuleRoots()` | Every namespace that owns a DCA layer, in encounter order — the roots the layer rules apply to.  **Why this is not the same as `BoundedContexts`.** Being a bounded context is a strategic statement: it is declared with `[BoundedContext]` and it decides the context map and the upstream relationships. Owning a `Domain`/`Application`/`Adapter` layer is a structural fact, and the layer rules — the domain knows no infrastructure, transactions are an application concern, a `Command` lives in `Application` — apply to it either way. A module that is deliberately *not* a bounded context still follows DCA layering and must still be governed.  A root is the **shortest** namespace prefix at or below the root namespace whose remainder starts with a layer segment. Shortest wins so that an adapter's own `Domain` namespace — an outgoing adapter mapping to a foreign model — stays inside its module instead of becoming a root of its own: for `Root.Cart.Adapter.Outgoing.Domain.Foo` the root is `Root.Cart`.  Because the test is structural, a module is found at any depth and without any attribute — which is what keeps a grouped or nested layout governed. The isolation rules select over module roots as well (`IsolatedModuleRoots`), so a module that declares nothing can neither reach into a neighbour's internals nor have its own internals reached into. Declaring a module a bounded context decides its place on the context map, nothing more. |
| `ISet<string> LayerSegments()` | The layer segments of this layout: `Domain`, `Application`, `Adapter`. |
| `string? ModuleRootOf(string ns)` | The module root of a namespace, or `null` when the namespace carries no layer segment — the global infrastructure namespace, for instance, or a plain support namespace. |
| `string? RootModuleRootNotice()` | A finding about the layout itself, or `null`: the root namespace resolves as a module root next to other module roots. That happens when a namespace directly below the root namespace is named like a layer — a host in `Root.Application`, say — and it makes every module a neighbour of every other, because each one lies inside the root namespace. `WithExcludedNamespaces` leaves such a module out. |
| `IReadOnlyList<string> IsolatedModuleRoots()` | The module roots the isolation rules govern: every module root except the shared kernel. The shared kernel is a module root too (it may own `Domain`, `Application` and `Adapter` namespaces), but everyone may depend on it, and what *it* may depend on is `DCA-STR-002`'s business. |
| `string[] ModuleRootPatternsExcluding(string moduleRoot)` | Patterns of every isolated module root except the given one — `root` and below, each. Built from `IsolatedModuleRoots`, so an undeclared module is a forbidden target like any other, not only a governed source. |
| `string[] PublishedPatternsExcluding(string moduleRoot)` | The published namespaces of every isolated module root except the given one: `root.Api` (synchronous, in-process) and `root.Events` (asynchronous) and below, with the segment names taken from `PublishedSegments`. DCA's in-process contract convention — namespace names, a convention of the architecture and not of any framework — and the only part of a foreign module an adapter may depend on. |
| `Placement? PlacementOf(IType type)` | The layer a type sits in, or `null`. A layer attribute the layout names on the type wins; then an assembly attribute of that type whose first constructor argument names the type's namespace or the nearest namespace above it (a declaration holds for its whole subtree); then the attribute on the type's own assembly; then the path below its module root. Without layer attributes in the layout this is the path alone, exactly the namespaces the `All…Patterns` name. |
| `Placement? PlacementOf(Type type)` | The placement of a reflected type — the same answer as `PlacementOf(IType)`, for a rule that walks runtime types (a result's members, an enum an adapter formats). |
| `string? ModuleRootOf(IType type)` | The module root a type belongs to — by its placement, else by its namespace; `null` for neither. |
| `bool InLayer(IType type, DcaLayout.Layer layer)` | Whether the layout places the type in the given layer. |
| `bool InLayer(Type type, DcaLayout.Layer layer)` | Whether the layout places the reflected type in the given layer. |
| `Func<IType, bool> InLayerOf(DcaLayout.Layer layer, string moduleRoot)` | Types the layout places in the given layer of the given module root. |
| `bool InLayerSegment(IType type, DcaLayout.Layer layer, string segment)` | Types in a sub-namespace of their layer's namespace — `<layer namespace>.<segment>` and below. |
| `bool InDomain(IType type)` | Whether the layout places the type in the domain layer. |
| `bool InDomainModel(IType type)` | The domain model: `<domain layer namespace>.<Model>` and below. |
| `bool InApplication(IType type)` | Whether the layout places the type in the application layer. |
| `bool InSharedOutputPorts(IType type)` | The output ports shared by one context's use cases: `<application>.<Shared>` and below. |
| `bool InIncomingAdapter(IType type)` | Whether the layout places the type in the incoming adapters. |
| `bool InOutgoingAdapter(IType type)` | Whether the layout places the type in the outgoing adapters. |
| `bool InAdapter(IType type)` | Types in either adapter layer, or below a module root's adapter namespace outside both — the `<root>.Adapter` and below the path rules have always meant. |
| `bool InInfrastructure(IType type)` | Whether the layout places the type in the infrastructure. |
| `IReadOnlyList<string> LayerNotices()` | Findings about the layout's layer declarations: a namespace whose attribute names another layer than its path, and a namespace that declares another layer than a namespace above it or than its assembly. Notices in the report, not failures — a migration keeps path and attribute side by side. |
| `T? NamespaceAttribute<T>(string ns)` | The single attribute of type  declared on a marker class residing exactly in `ns`, or `null`. |
| `IReadOnlyList<T> NamespaceAttributes<T>(string ns)` | All attributes of type  declared on classes residing exactly in `ns` (repeatable attributes such as `[Upstream]`).  For `BoundedContextAttribute` and `SharedKernelAttribute` the attribute looked for is the one the layout's marker role names (`BoundedContext`, `SharedKernel`), matched by full type name; a project's own attribute is then answered as the library type, its members read by name (`NamespaceDeclarations`). |
| `IReadOnlyList<Type> RuntimeTypes()` | The runtime `Type`s of the loaded assemblies below the root namespace. |
| `Type? RuntimeType(IType type)` | The runtime `Type` behind an ArchUnitNET type, or `null` when it is not in the loaded assemblies. |
| `static bool IsJitOptimized(Assembly assembly)` | Whether the assembly was compiled with optimizations (Release) according to its `DebuggableAttribute`. |
| `string[] ContextDomainPatterns()` |  |
| `string[] ContextDomainModelPatterns()` |  |
| `string[] ContextApplicationPatterns()` |  |
| `string[] ContextAdapterPatterns()` |  |
| `string[] AllDomainPatterns()` | Domain patterns of every module root — the layer rules' selection, at any depth. |
| `string[] AllDomainModelPatterns()` | Domain-model patterns of every module root. |
| `string[] AllApplicationPatterns()` | Application patterns of every module root. |
| `string[] AllSharedOutputPortPatterns()` | Shared-output-port patterns (`Application.Shared`) of every module root. |
| `string[] AllAdapterPatterns()` | Adapter patterns of every module root. |
| `string[] AllIncomingAdapterPatterns()` | Incoming-adapter patterns of every module root (contexts, shared kernel and undeclared modules alike). |
| `string[] AllOutgoingAdapterPatterns()` | Outgoing-adapter patterns of every module root. |
| `IReadOnlyList<string> InfrastructureNamespaces()` | The infrastructure namespaces of this architecture: the global one (`Root.Infrastructure`) and every isolated module's own (`Root.Cart.Infrastructure`), each without pattern. A module's infrastructure is not a layer — it does not make the module a root — but it is an implementation detail like the global one, and the rules that keep implementation details out of the inner layers treat both alike. The shared kernel's `Infrastructure` namespace is deliberately not listed: the shared kernel is the one namespace everyone may depend on, and what it keeps there is shared support, not a detail of one module. |
| `string[] AllInfrastructurePatterns()` | `InfrastructureNamespaces` as patterns, each namespace and below. |
| `bool IsInfrastructureImplementation(IType type)` | Whether a type resides in an infrastructure namespace — the namespace itself or below, with an exact segment boundary: `Root.Infrastructure.Wiring` counts, `Root.InfrastructureX.Other` does not. |
| `IReadOnlyList<string> NamespacesBelowRoot()` | Every namespace at or below the root namespace that a loaded type lives in, together with all its ancestors down to the root namespace, in encounter order — the set of namespaces that may carry a marker class with context-map declarations. |

## See also

- [DcaLayout](/reference/layout.md)

## Evidence slices

- [Overview](/evidence/reference/architecture/overview.md)
- [Construction and access](/evidence/reference/architecture/construction-and-access.md)
- [Bounded-context discovery](/evidence/reference/architecture/bounded-context-discovery.md)
- [package-info annotations](/evidence/reference/architecture/package-info-annotations.md)
- [Module discovery — structural, unlike context discovery](/evidence/reference/architecture/module-discovery-structural-unlike-context-discovery.md)
- [Layer placement — annotation on the class, then on its package tree, then the path](/evidence/reference/architecture/layer-placement-annotation-on-the-class-then-on-its-package-tree-then-the-path.md)
- [Pattern helpers: context* over declared bounded contexts, all* over module roots](/evidence/reference/architecture/pattern-helpers-context-over-declared-bounded-contexts-all-over-module-roots.md)
- [.NET API](/evidence/reference/architecture/net-api.md)
