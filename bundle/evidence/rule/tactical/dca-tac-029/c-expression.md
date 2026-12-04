---
type: Reference
title: "An entity lives in the package of its aggregate root — C# expression"
tags: [reference]
evidence_for: "/rule/tactical/dca-tac-029.md#c-expression"
---

[Full node and context](/rule/tactical/dca-tac-029.md#c-expression). This is an evidence excerpt; retain the parent selection and caveats.

### C# expression

```csharp
DcaRule.Check(
    "DCA-TAC-029",
    "An entity lives in the package of its aggregate root",
    "An entity has no life outside its aggregate: the root guards its invariants and the repository loads and"
    + " saves it with the root. Its place in the code says the same - the aggregate package of the root that"
    + " holds it. An entity elsewhere reads as shared, and an entity two aggregates hold is one aggregate too"
    + " many",
    arch =>
    {
        var cut = CutOf(arch);
        var holders = new Dictionary<string, SortedSet<string>>(StringComparer.Ordinal);
        foreach (var root in arch.Types.Where(t => IsCutAggregateRoot(arch, t)))
        {
            if (cut.SubPackage(root) is not { } rootPackage)
            {
                continue;
            }

            var open = new Stack<IType>(new[] { root });
            var seen = new HashSet<string>(StringComparer.Ordinal);
            while (open.Count > 0)
            {
                var holder = open.Pop();
                if (!seen.Add(holder.FullName))
                {
                    continue;
                }

                foreach (var member in InstanceDataMembers(arch, holder))
                {
                    foreach (var involved in member.ElementTypes.Prepend(member.Type))
                    {
                        if (involved is not Interface && IsConcreteNonRootEntity(arch, involved))
                        {
                            if (!holders.TryGetValue(involved.FullName, out var owners))
                            {
                                holders[involved.FullName] = owners = new SortedSet<string>(StringComparer.Ordinal);
                            }

                            owners.Add(rootPackage);
                            open.Push(involved);
                        }
                    }
                }
            }
        }

        var violations = new List<string>();
        foreach (var entity in NonRootEntities(arch).Where(e => cut.ModelPackage(e) is not null))
        {
            var owners = holders.TryGetValue(entity.FullName, out var found) ? found : new SortedSet<string>();
            var own = cut.SubPackage(entity);
            if (owners.Count > 1)
            {
                violations.Add($"{entity.FullName} is held by the aggregates of several packages: {string.Join(", ", owners)}");
            }
            else if (owners.Count == 1)
            {
                if (own != owners.Min)
                {
                    violations.Add($"{entity.FullName} is held by the aggregate root in {owners.Min} but sits in {entity.Namespace?.FullName}");
                }
            }
            else if (cut.AggregatePackage(entity) is null)
            {
                violations.Add($"{entity.FullName} is held by no aggregate root and sits in {entity.Namespace?.FullName}, which holds no aggregate root");
            }
        }

        DcaRule.Fail(
            "Every entity must live in the aggregate package of the root that holds it.",
            violations.OrderBy(v => v, StringComparer.Ordinal).ToList(),
            "move the entity into the package of the aggregate root that holds it; an entity two aggregates need"
            + " is a sign of a missing aggregate or of a value");
    })
    .Experimental()
    .Selecting(
        "Non-interface types assignable to the entity role but not to the aggregate-root role that the layout"
        + " places in a domain model.")
    .Checking(
        "The owning root of an entity is the aggregate root whose instance state holds it - through a field's"
        + " or property's type, arrays or generic arguments, directly or through other entities it holds. An"
        + " entity held by roots of one aggregate package sits in that package or below it; an entity held by"
        + " roots of two or more aggregate packages is reported; an entity no root holds sits in an aggregate"
        + " package - a sub-package of the model package that holds an aggregate root. Roots that sit directly"
        + " in the model package hold nothing for this rule. An empty selection passes.")
```
