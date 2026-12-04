---
type: Reference
title: "An output port that serves unrelated concepts is two ports — C# expression"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-022.md#c-expression"
---

[Full node and context](/rule/hexagonal/dca-hex-022.md#c-expression). This is an evidence excerpt; retain the parent selection and caveats.

### C# expression

```csharp
DcaRule.Check(
        "DCA-HEX-022",
        "An output port that serves unrelated concepts is two ports",
        "An output port is one conversation the application holds with the outside - one aggregate's persistence"
            + " or one external capability. When its methods fall into groups whose signatures share no domain type,"
            + " the port serves unrelated concepts: each group changes for its own concept, every adapter implements"
            + " both, and every caller depends on a concept it does not use. The size of the port is not the signal;"
            + " the concepts its signatures name are",
        arch =>
        {
            var markers = arch.Layout.Markers;
            var vocabulary = VocabularyNamespaces(markers);
            bool DomainType(Type t) =>
                !t.IsPrimitive && t != typeof(string) && t != typeof(decimal) && !t.IsGenericParameter
                && t.Namespace is { } ns && !vocabulary.Contains(ns)
                && !ns.StartsWith("System", StringComparison.Ordinal) && !ns.StartsWith("Microsoft", StringComparison.Ordinal)
                && (arch.InLayer(t, DcaLayout.Layer.Domain) || DomainTypeRoles.Any(r => markers.Is(r, t)));

            var violations = new List<string>();
            foreach (var port in arch.RuntimeTypes()
                .Where(t => t.IsInterface && markers.Is(nameof(DcaMarkers.OutputPort), t)
                    && !(t.Namespace is { } ns && vocabulary.Contains(ns)))
                .OrderBy(PortName, StringComparer.Ordinal))
            {
                var typesOf = new SortedDictionary<string, SortedSet<string>>(StringComparer.Ordinal);
                foreach (var (key, involved) in InvolvedBySignature(port))
                {
                    var domain = involved.Where(DomainType).Distinct().ToList();
                    if (key.EndsWith("()", StringComparison.Ordinal) && domain.Count > 0
                        && domain.All(t => markers.Is(nameof(DcaMarkers.Id), t)))
                    {
                        domain.Clear();
                    }

                    domain.AddRange(domain.Select(d => ElementOf(d, DomainType)).OfType<Type>().ToList());
                    typesOf[key] = new SortedSet<string>(domain.Select(SimpleName), StringComparer.Ordinal);
                }

                var groups = ConceptGroups(typesOf);
                if (groups.Count > 1)
                {
                    violations.Add($"{PortName(port)} has {groups.Count} method groups that share no domain type: {string.Join("; ", groups)}");
                }
            }

            DcaRule.Fail(
                "An output port that serves unrelated concepts is two ports",
                violations,
                "split the port along the groups, one port per concept, each named for it");
        })
    .Experimental()
    .Selecting(
        "Every interface in the loaded assemblies assignable to the output-port role - repositories, stores,"
            + " gateways, event publishers and every other output port alike - with its methods, the methods of the"
            + " interfaces it extends included with their type arguments; property getters count as methods by their"
            + " return type. The vocabulary's own interfaces are not selected. The domain types of a method are the"
            + " types its parameters and its return type name, unwrapped from generic containers such as Task,"
            + " IEnumerable or a result type, arrays and nullables, that sit in the domain layer or carry an"
            + " aggregate-root, owned, entity, value, id, domain-event or specification role; primitives, strings, BCL"
            + " and framework types and the vocabulary's own types are none.")
    .Checking(
        "The methods of each port, linked when their signatures share a domain type, form at most one connected"
            + " group. A port with one method passes; a method whose signature names no domain type is in no group, it"
            + " neither links nor splits; overloads naming the same type are linked; a parameterless method naming identities only - the"
            + " implementation's own identity - is in no group; a first-class collection (a type whose fields hold"
            + " exactly one other domain type, in a collection or an array) names its element type too. Whether the one group is one"
            + " purpose, and whether the port mirrors one implementation, is not checked - that is for the review.")
```
