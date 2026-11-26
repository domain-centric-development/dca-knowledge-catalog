---
type: Rule
id: DCA-HEX-014
title: GET handlers must not drive an input port that takes a command
rule: "A state-changing use case is reached only by an unsafe HTTP method, never by GET. Links, prefetching, crawlers and cross-site navigation issue GET requests on their own; a GET that runs a command changes state nobody asked to change. A handler that names no HTTP method answers GET as well."
constraint: GET handlers must not drive an input port that takes a command.
selects: "Classes in <module>.adapter.incoming.. of every module root that are directly annotated with one of the configured web-controller or REST-controller stereotypes; within them, the methods carrying, directly or as a meta-annotation, an annotation of the configured GET-mapping role - or, for an entry that names an attribute value, an annotation of that type whose attribute holds the value (a general mapping annotation restricted to GET), and for an entry that names an attribute without a value, an annotation of that type whose attribute holds none (a general mapping that names no HTTP method). The values of the same annotation on the declaring class count as well; a class-level mapping alone makes no method a handler. A mapping that names no HTTP method answers every method, GET included, and counts as a GET handler."
checks: "No such method - or a method of the same class it reaches through calls within the class - calls a type assignable to the configured input-port role whose input is a command (the configured command role, by default a simple name ending with Command): a parameter of the called method, of a public method of the port, or a type argument of the input port it extends. A mapping that names no HTTP method is checked like a GET handler. With empty web-controller and REST-controller roles, or an empty GET-mapping role, nothing is selected and the rule passes."
enforced_by: "HexagonalRules#DCA-HEX-014"
status: enforced
maturity: experimental
rule_set: hexagonal
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/HexagonalRules.java
tags: [hexagonal, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/HexagonalRules.cs
---

# GET handlers must not drive an input port that takes a command

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Classes in <module>.adapter.incoming.. of every module root that are directly annotated with one of the configured web-controller or REST-controller stereotypes; within them, the methods carrying, directly or as a meta-annotation, an annotation of the configured GET-mapping role - or, for an entry that names an attribute value, an annotation of that type whose attribute holds the value (a general mapping annotation restricted to GET), and for an entry that names an attribute without a value, an annotation of that type whose attribute holds none (a general mapping that names no HTTP method). The values of the same annotation on the declaring class count as well; a class-level mapping alone makes no method a handler. A mapping that names no HTTP method answers every method, GET included, and counts as a GET handler.

## Check

No such method - or a method of the same class it reaches through calls within the class - calls a type assignable to the configured input-port role whose input is a command (the configured command role, by default a simple name ending with Command): a parameter of the called method, of a public method of the port, or a type argument of the input port it extends. A mapping that names no HTTP method is checked like a GET handler. With empty web-controller and REST-controller roles, or an empty GET-mapping role, nothing is selected and the rule passes.

## .NET reading

**Selection.** Methods declared by classes in <module>.Adapter.Incoming of every module root that carry an attribute of the configured GET-mapping role (derived attributes included) - for an entry that names a property value, an attribute of that type whose property holds the value (a general verb attribute restricted to GET); for an entry that names a property without a value, a public instance method of a class recognised as a controller, not a page model, that carries no attribute of the configured non-action role and none of whose attributes of that type holds a value (an action that names no HTTP method) - or - on a class recognised as a controller or page model - whose name starts with a configured GET-handler prefix. A mapping that names no HTTP method answers every method, GET included, and counts as a GET handler. Both roles are empty in the None() preset, which then selects nothing.

**Check.** No method reached from the handler through calls within the class - async state machines and lambdas included - calls a method of a type assignable to IInputPort that takes a command (the configured command role, by default a simple name ending with Command) as a parameter. A mapping that names no HTTP method is checked like a GET handler. A handler mapped by a routing call rather than by an attribute or a name is not seen, and a command reached through a second class is not followed. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a test, reformulated for Rust (source-test).

**Selection.** Handler functions in the incoming module of every adapters crate that a router preset named in [workspace.metadata.dca] routers registers for GET: axum - a free function passed to a routing function of axum (get(show)) or to get chained on one (post(create).get(show)); actix-web - one passed to .to(..) on web::get(), or one carrying #[get(..)] or #[route(..)] with GET; rocket - one carrying #[get(..)] or #[route(..)] with GET. Without a preset nothing is selected. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No such function names, in its signature or body, a type of an application crate whose name ends with Command - the input of a command port - and none calls a method on an input port that takes a command (a trait with the input-port role whose UseCase<..> input or a method parameter is a ...Command type, or a type that implements one): a parameter, a local binding whose type is written out, a field of a parameter's struct, or a local bound to one of these by a straight-line let. The same holds for the free functions of the handler's module it calls, one level deep. Not seen: a helper of another module or a method, a call through more than one helper, and a receiver whose type the suite cannot resolve; a handler registered through a router another crate builds is found when that crate is in the workspace. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

The verbatim ArchUnit expression is in the evidence slice [Overview](/evidence/rule/hexagonal/dca-hex-014/overview.md); every helper it calls has a slice of its own, listed under *Evidence slices* below.

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inIncomingAdapter()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).

## Related mentions (heuristic)

- [UseCase<INPUT, OUTPUT>](/marker/port-in/usecase.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)

## Evidence slices

- [Overview](/evidence/rule/hexagonal/dca-hex-014/overview.md)
- [`driveNoCommandFromGet`](/evidence/rule/hexagonal/dca-hex-014/drivenocommandfromget.md)
- [`AnnotationRoles.annotatedWithAny`](/evidence/rule/hexagonal/dca-hex-014/annotationroles-annotatedwithany.md)
- [`takesCommand`](/evidence/rule/hexagonal/dca-hex-014/takescommand.md)
- [`AnnotationRoles.matchingEntry`](/evidence/rule/hexagonal/dca-hex-014/annotationroles-matchingentry.md)
- [`IntraClassCalls.reachableFrom`](/evidence/rule/hexagonal/dca-hex-014/intraclasscalls-reachablefrom.md)
- [`TypeInspection.takesInput`](/evidence/rule/hexagonal/dca-hex-014/typeinspection-takesinput.md)
- [`AnnotationRoles.collect`](/evidence/rule/hexagonal/dca-hex-014/annotationroles-collect.md)
- [`IntraClassCalls.closure`](/evidence/rule/hexagonal/dca-hex-014/intraclasscalls-closure.md)
- [`TypeInspection.inputTypes`](/evidence/rule/hexagonal/dca-hex-014/typeinspection-inputtypes.md)
- [`AnnotationRoles.addValues`](/evidence/rule/hexagonal/dca-hex-014/annotationroles-addvalues.md)
- [`TypeInspection.collectInputs`](/evidence/rule/hexagonal/dca-hex-014/typeinspection-collectinputs.md)
- [`TypeInspection.involvedTypes`](/evidence/rule/hexagonal/dca-hex-014/typeinspection-involvedtypes.md)
- [`TypeInspection.collect`](/evidence/rule/hexagonal/dca-hex-014/typeinspection-collect.md)
- [`TypeInspection.typeArgumentBindings`](/evidence/rule/hexagonal/dca-hex-014/typeinspection-typeargumentbindings.md)
- [`TypeInspection.variableKey`](/evidence/rule/hexagonal/dca-hex-014/typeinspection-variablekey.md)
- [C# expression](/evidence/rule/hexagonal/dca-hex-014/c-expression.md)
- [C# helper IntraClassCalls](/evidence/rule/hexagonal/dca-hex-014/c-helper-intraclasscalls.md)
