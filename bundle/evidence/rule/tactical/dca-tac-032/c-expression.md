---
type: Reference
title: "A domain event lives in the package of the aggregate that raises it — C# expression"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-032.md#c-expression"
---

[Full node and context](/rule/tactical/dca-tac-032.md#c-expression). This is an evidence excerpt; retain the parent selection and caveats.

### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-032",
    "A domain event lives in the package of the aggregate that raises it",
    "The aggregate whose state change the event records owns it; the event sits beside the root that raises"
    + " it, so the aggregate package shows what the aggregate does and what it announces. An event raised by"
    + " two aggregates is two facts under one name",
    arch =>
    {
        var cut = CutOf(arch);
        var events = NonInterfaceTypes(arch)
            .Where(t => !(t is Class { IsAbstract: true })
                && IsRole(arch, t, nameof(DcaMarkers.DomainEvent))
                && cut.ModelPackageOfLayer(t) is not null)
            .ToList();
        var byName = events.ToDictionary(e => e.FullName, StringComparer.Ordinal);
        var raisers = events.ToDictionary(e => e.FullName, _ => new SortedSet<string>(StringComparer.Ordinal), StringComparer.Ordinal);
        foreach (var type in NonInterfaceTypes(arch))
        {
            if (cut.AggregatePackage(type) is not { } from || arch.RuntimeType(type) is not { } runtime)
            {
                continue;
            }

            foreach (var unit in new IntraClassCalls(runtime).Units)
            {
                foreach (var (_, operand) in IntraClassCalls.IlInstructions(unit))
                {
                    var built = operand switch
                    {
                        ConstructorInfo c => c.DeclaringType,
                        MethodInfo { IsStatic: true } m when m.DeclaringType is { } d && m.ReturnType == d => d,
                        _ => null,
                    };
                    if (built is null)
                    {
                        continue;
                    }

                    var name = built.IsGenericType ? built.GetGenericTypeDefinition().FullName : built.FullName;
                    if (name is null || !byName.ContainsKey(name))
                    {
                        continue;
                    }

                    var site = unit.DeclaringType?.FullName ?? "";
                    if (site == name || site.StartsWith(name + "+", StringComparison.Ordinal))
                    {
                        continue;
                    }

                    raisers[name].Add(from);
                }
            }
        }

        DcaRule.Fail(
            "Every domain event must live in the package of the aggregate that raises it.",
            PlacedWithTheirAggregate(cut, events.Select(e => (e, (IEnumerable<string>)raisers[e.FullName])), "raised by", true),
            "move the event into the package of the aggregate that raises it; an event two aggregates raise is two"
            + " events");
    })
    .Experimental()
    .Selecting(
        "Concrete types assignable to the domain-event role that the layout places in a domain layer, with"
        + " their runtime type in the loaded assemblies.")
    .Checking(
        "An event is raised by an aggregate package when a type there - its nested types, closures and state"
        + " machines included - constructs it: a newobj of one of its constructors in the IL, or a call of a static method of the event that"
        + " returns it. Constructions"
        + " inside the event type itself do not count, and only aggregate packages of the event's own model"
        + " package count. Raised by one aggregate package, the event sits in that package or below it; raised"
        + " by two or more, it is reported; raised by none - only a domain service builds it, say - it is not"
        + " checked and left to review. An empty selection passes.")
```
