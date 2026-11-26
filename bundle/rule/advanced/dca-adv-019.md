---
type: Rule
id: DCA-ADV-019
title: "Aggregates, entities and value objects must not use domain services"
rule: "A domain service exists for logic that spans several aggregates, so the application calls it; a model type that reaches for one would drive another aggregate from inside its own."
constraint: "Aggregates, entities and value objects must not use domain services."
selects: "Classes anywhere on the classpath under scan that carry the aggregate-root, entity or value role."
checks: "None of them calls a method of, reads a field of, or instantiates a type carrying the domain-service role. Holding one as a parameter or a field type is not an access and is not reported. A domain service calling another domain service is outside this selection. An empty selection passes."
enforced_by: "AdvancedPatternRules#DCA-ADV-019"
status: enforced
maturity: released
rule_set: advanced
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/AdvancedPatternRules.java
tags: [advanced, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/AdvancedPatternRules.cs
---

# Aggregates, entities and value objects must not use domain services

## Selection

Classes anywhere on the classpath under scan that carry the aggregate-root, entity or value role.

## Check

None of them calls a method of, reads a field of, or instantiates a type carrying the domain-service role. Holding one as a parameter or a field type is not an access and is not reported. A domain service calling another domain service is outside this selection. An empty selection passes.

## .NET reading

**Selection.** Types anywhere under scan that carry the aggregate-root, entity or value role.

**Check.** None of them calls a method of, or constructs, a type carrying the domain-service role. Holding one as a parameter or a field type is not a call and is not reported. A domain service calling another domain service is outside this selection. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Methods of types that implement AggregateRoot, Entity or Value.

**Check.** No method body calls a function of, or constructs, a type that implements DomainService, nor calls a method on one held in a parameter (through its generic bounds), a field of self, or a local binding whose type is written out or that is initialised with one. A parameter of that type alone is not reported.

## Implementation

```java
DcaRule.of(
        "DCA-ADV-019",
        "Aggregates, entities and value objects must not use domain services",
        "A domain service exists for logic that spans several aggregates, so the application"
            + " calls it; a model type that reaches for one would drive another aggregate from"
            + " inside its own",
        arch ->
            noClasses()
                .that(arch.layout().markers().is("aggregateRoot"))
                .or(arch.layout().markers().is("entity"))
                .or(arch.layout().markers().is("value"))
                .should()
                .accessClassesThat(arch.layout().markers().is("domainService"))
                .allowEmptyShould(true))
    .selecting(
        "Classes anywhere on the classpath under scan that carry the aggregate-root, entity or"
            + " value role.")
    .checking(
        "None of them calls a method of, reads a field of, or instantiates a type carrying the"
            + " domain-service role. Holding one as a parameter or a field type is not an"
            + " access and is not reported. A domain service calling another domain service is"
            + " outside this selection. An empty selection passes.",
        "let the use case call the domain service and hand the model the result; DCA-ADV-021"
            + " holds the same for every caller outside the application")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `layout()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Of(
    "DCA-ADV-019",
    "Aggregates, entities and value objects must not use domain services",
    "A domain service exists for logic that spans several aggregates, so the application calls it; "
        + "a model type that reaches for one would drive another aggregate from inside its own",
    arch => SelectionArchRule.ForEach(
        "aggregates, entities and value objects should not call a domain service",
        () => arch.Types.Where(t => IsModelType(arch, t)),
        type => type.Dependencies
            .Where(d => d is MethodCallDependency)
            .Select(d => d.Target)
            .Distinct()
            .Where(target => arch.Layout.Markers.Is(nameof(DcaMarkers.DomainService), target))
            .Select(target => $"{type.FullName} uses {target.FullName}")))
    .Selecting("Types anywhere under scan that carry the aggregate-root, entity or value role.")
    .Checking(
        "None of them calls a method of, or constructs, a type carrying the domain-service role. "
        + "Holding one as a parameter or a field type is not a call and is not reported. A domain "
        + "service calling another domain service is outside this selection. An empty selection passes.",
    "let the use case call the domain service and hand the model the result; DCA-ADV-021 holds the"
    + " same for every caller outside the application")
```

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
