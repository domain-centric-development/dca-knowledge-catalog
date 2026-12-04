---
type: Reference
title: "A specification over one aggregate lives in that aggregate's package — C# expression"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-033.md#c-expression"
---

[Full node and context](/rule/tactical/dca-tac-033.md#c-expression). This is an evidence excerpt; retain the parent selection and caveats.

### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-033",
    "A specification over one aggregate lives in that aggregate's package",
    "A specification is a rule about one aggregate's state; it belongs to that aggregate as much as its"
    + " invariants do. A specification over two aggregates takes both and is a domain service",
    arch =>
    {
        var cut = CutOf(arch);
        const BindingFlags declared = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance
            | BindingFlags.Static | BindingFlags.DeclaredOnly;
        var subjects = new List<(IType, IEnumerable<string>)>();
        foreach (var spec in NonInterfaceTypes(arch).Where(t =>
                     t.Name != arch.Layout.SpecificationSuffix
                     && t.FullName != arch.Layout.Markers.Specification
                     && (AdvancedPatternRules.IsSpecificationRole(arch, t)
                         || t.Name.EndsWith(arch.Layout.SpecificationSuffix, StringComparison.Ordinal))
                     && cut.ModelPackageOfLayer(t) is not null))
        {
            if (arch.RuntimeType(spec) is not { } runtime)
            {
                continue;
            }

            var over = runtime.GetMethods(declared).SelectMany(m => m.GetParameters()).Select(p => p.ParameterType)
                .Concat(new[] { runtime.BaseType }.OfType<Type>().Concat(runtime.GetInterfaces())
                    .Where(s => s.IsGenericType).SelectMany(s => s.GetGenericArguments()))
                .SelectMany(InvolvedRuntimeTypes)
                .Select(t => AggregatePackageOfRoot(arch, cut, t))
                .OfType<string>()
                .ToList();
            subjects.Add((spec, over));
        }

        DcaRule.Fail(
            "Every specification over one aggregate must live in that aggregate's package.",
            PlacedWithTheirAggregate(cut, subjects, "over", false),
            "move the specification into the package of the aggregate it tests");
    })
    .Experimental()
    .Selecting(
        "Non-interface types that the layout places in a domain layer and that are assignable to the configured"
        + " specification role or whose simple name ends with Specification, the role's own type and a type"
        + " named exactly Specification excluded, with their runtime type in the loaded assemblies.")
    .Checking(
        "A specification is over the aggregate roots that appear - themselves, in arrays or as generic"
        + " arguments at any depth - as the type of a parameter of a method it declares, or as a type argument"
        + " of a generic base type or interface it extends or implements; only roots of its own model package,"
        + " mapped to their aggregate package. Over one aggregate package, the specification sits in that"
        + " package or below it; over two or more - a domain service - or over none, it is not checked. Generic"
        + " combinators take no root and are never over anything. An empty selection passes.")
```
