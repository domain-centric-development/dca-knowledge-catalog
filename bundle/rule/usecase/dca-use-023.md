---
type: Rule
id: DCA-USE-023
title: An output port declared in a use case's package is used by that use case only
rule: "A port used by one use case stays with that use case; a port used by several belongs in the shared application package. A port declared in one use case's package and used by another ties the second to the first: it changes with a use case it does not belong to, grows methods only the other one calls, and hides that the port is shared."
constraint: An output port declared in a use case's package is used by that use case only.
selects: "Interfaces assignable to the output-port role (the role type itself excluded) that are declared in a use case package: the package of a non-interface, non-abstract, non-nested application class with the input-port role or the configured use-case suffix, and everything below it - a class belongs to the deepest such package. Ports in application.shared, in a feature package or directly in the application package are not selected."
checks: "No class of another use case package depends on the port - a field, a parameter, a call or any other direct dependency, read from the byte code. Adapters, the shared package and classes outside a use case package are not counted. An empty selection passes."
enforced_by: "UseCaseRules#DCA-USE-023"
status: enforced
maturity: experimental
rule_set: usecase
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/UseCaseRules.java
tags: [usecase, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/UseCaseRules.cs
---

# An output port declared in a use case's package is used by that use case only

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Interfaces assignable to the output-port role (the role type itself excluded) that are declared in a use case package: the package of a non-interface, non-abstract, non-nested application class with the input-port role or the configured use-case suffix, and everything below it - a class belongs to the deepest such package. Ports in application.shared, in a feature package or directly in the application package are not selected.

## Check

No class of another use case package depends on the port - a field, a parameter, a call or any other direct dependency, read from the byte code. Adapters, the shared package and classes outside a use case package are not counted. An empty selection passes.

## .NET reading

**Selection.** Interfaces assignable to the output-port role (the role type itself excluded) that are declared in a use case namespace: the namespace of a non-abstract, non-nested application class with the input-port role or the configured use-case suffix, and everything below it - a type belongs to the deepest such namespace. Ports in Application.Shared, in a feature namespace or directly in the application namespace are not selected.

**Check.** No type of another use case namespace depends on the port - a field, a parameter, a call or any other dependency the type model records. Adapters, the shared namespace and types outside a use case namespace are not counted. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Traits with the OutputPort role declared in a use case module: the module of a struct or enum of an application crate with the input-port role or a name ending in UseCase, and every module below it - a module belongs to the deepest one. Traits in the shared module, in a feature module or at the crate root are not selected.

**Check.** No module of another use case module, in any crate, names the trait - a use, a path in a signature, a bound or a body. Adapters, the shared module and modules outside a use case module are not counted. An empty selection passes.

## Implementation

The verbatim ArchUnit expression is in the evidence slice [Overview](/evidence/rule/usecase/dca-use-023/overview.md); every helper it calls has a slice of its own, listed under *Evidence slices* below.

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `classes()`, `inApplication()`, `layout()`, `moduleRootOf()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)

## Evidence slices

- [Overview](/evidence/rule/usecase/dca-use-023/overview.md)
- [`checkPortsOfSeveralUseCases`](/evidence/rule/usecase/dca-use-023/checkportsofseveralusecases.md)
- [`useCasePackageOf`](/evidence/rule/usecase/dca-use-023/usecasepackageof.md)
- [`OperationPolicy.operation`](/evidence/rule/usecase/dca-use-023/operationpolicy-operation.md)
- [C# expression](/evidence/rule/usecase/dca-use-023/c-expression.md)
- [C# helper OperationPolicy](/evidence/rule/usecase/dca-use-023/c-helper-operationpolicy.md)
