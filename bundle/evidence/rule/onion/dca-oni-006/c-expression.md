---
type: Reference
title: "The domain does not split text into lines (heuristic) — C# expression"
tags: [reference]
evidence_for: "/rule/onion/dca-oni-006.md#c-expression"
---

[Full node and context](/rule/onion/dca-oni-006.md#c-expression). This is an evidence excerpt; retain the parent selection and caveats.

### C# expression

```csharp
DcaRule.Of(
        "DCA-ONI-006",
        "The domain does not split text into lines (heuristic)",
        "Splitting text into lines is reading a document - the grammar of a file format, the work of the adapter"
            + " that reads the medium and hands the domain its model. A domain that splits lines holds the document's"
            + " text instead of the model, and every change of the format reaches it. A value object that parses its"
            + " own short notation splits nothing into lines and passes",
        arch => SelectionArchRule.ForEach(
            "types in the domain layer should not split text into lines",
            () => arch.Types.Where(arch.InDomain),
            type =>
            {
                var runtime = arch.RuntimeType(type);
                var splits = runtime is null
                    ? []
                    : OwnUnits(runtime).SelectMany(IntraClassCalls.IlCalls)
                        .Where(SplitsIntoLines)
                        .Select(m => $"{m.DeclaringType!.FullName}.{m.Name}")
                        .Distinct()
                        .OrderBy(n => n, StringComparer.Ordinal)
                        .ToList();
                return splits.Count > 0
                    ? [$"{type.FullName} splits text into lines through {string.Join(", ", splits)}"]
                    : (IEnumerable<string>)[];
            }))
    .Experimental()
    .Selecting("Types the layout places in the domain layer of every module root, the shared kernel's domain included.")
    .Checking(
        "A heuristic over the calls, lambdas and async methods included. No call of ReadLine or ReadLineAsync on a"
            + " System.IO.TextReader or a type derived from it (StringReader and StreamReader included), of"
            + " System.Console.ReadLine, of System.IO.File.ReadLines, ReadAllLines or their async forms, or of"
            + " MemoryExtensions.EnumerateLines. String.Split and Regex.Split are not reported whatever they split on:"
            + " the IL carries the call but not, reliably, the separator it is handed, so this reading is narrower"
            + " than one over the source - a split on a line break, a tab or Environment.NewLine passes here and is"
            + " for the review. Reading a file line by line is also reported by DCA-ONI-005. The application and"
            + " adapter layers are not selected. An empty selection passes.",
        "let the adapter read the document and hand the domain the model it describes")
```
