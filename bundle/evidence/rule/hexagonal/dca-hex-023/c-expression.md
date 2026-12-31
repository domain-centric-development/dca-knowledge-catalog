---
type: Reference
title: "An output port carries no type of the medium it reaches — C# expression"
tags: [reference]
evidence_for: "/rule/hexagonal/dca-hex-023.md#c-expression"
---

[Full node and context](/rule/hexagonal/dca-hex-023.md#c-expression). This is an evidence excerpt; retain the parent selection and caveats.

### C# expression

```csharp
DcaRule.Of(
        "DCA-HEX-023",
        "An output port carries no type of the medium it reaches",
        "A port is the domain's contract with the outside; it speaks the model - the aggregate, its values, a read"
            + " model. A port that hands over the medium - a file, a path, a stream, a socket, the failure of reading"
            + " one - leaves the translation from the medium into the model to its caller, and the caller is the"
            + " application and in the end the domain: the adapter only moves bytes, the format's grammar moves"
            + " inward. The adapter behind the port reads the medium and returns the model",
        arch =>
        {
            var markers = arch.Layout.Markers;
            var vocabulary = VocabularyNamespaces(markers);
            return SelectionArchRule.ForEach(
                "output ports should carry no type of the medium they reach",
                () => arch.RuntimeTypes()
                    .Where(t => t.IsInterface && markers.Is(nameof(DcaMarkers.OutputPort), t)
                        && !(t.Namespace is { } ns && vocabulary.Contains(ns))),
                PortName,
                port => InvolvedBySignature(port)
                    .Select(entry => (Method: entry.Key, Media: entry.Value.Where(IsMediumType)
                        .Select(TypeName).Distinct().OrderBy(n => n, StringComparer.Ordinal).ToList()))
                    .Where(m => m.Media.Count > 0)
                    .Select(m => $"{PortName(port)}.{m.Method} carries {string.Join(", ", m.Media)}"));
        })
    .Experimental()
    .Selecting(
        "Every interface in the loaded assemblies assignable to the output-port role - repositories, stores,"
            + " gateways, event publishers and every other output port alike - with its methods, the methods of the"
            + " interfaces it extends included with their type arguments; property getters count as methods by their"
            + " return type. The methods of platform interfaces (System..) and the vocabulary's own interfaces are not"
            + " selected. Of each method its parameter types and its return type are read, unwrapped from generic"
            + " arguments, arrays and by-ref at any depth, so Task<Stream>, IEnumerable<FileInfo> and TextReader[]"
            + " count. .NET has no throws clause: a failure the method throws is not in its signature and is not read.")
    .Checking(
        "None of those types is a type of the platform's file, stream or socket API, nor the platform's I/O"
            + " failure: a type assignable to System.IO.FileSystemInfo (FileInfo, DirectoryInfo), System.IO.Stream,"
            + " System.IO.TextReader or System.IO.TextWriter, any type in System.Net.Sockets.., and a type"
            + " assignable to System.IO.IOException wrapped in the return type. A path is a string in .NET and is not"
            + " seen. A"
            + " port extending IDisposable or IAsyncDisposable is not reported for its inherited Dispose. The"
            + " implementations of the ports are not selected; an adapter reads and writes the medium freely. Each"
            + " method that names such a type is reported with the types it names. An empty selection passes.",
        "let the port take and return the model - the aggregate, its values or a read model - and translate the"
            + " medium in the adapter that implements it")
```
