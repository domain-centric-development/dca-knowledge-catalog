---
type: Reference
title: "The domain reaches nothing outside the process — C# expression"
tags: [reference]
evidence_for: "/rule/onion/dca-oni-005.md#c-expression"
---

[Full node and context](/rule/onion/dca-oni-005.md#c-expression). This is an evidence excerpt; retain the parent selection and caveats.

### C# expression

```csharp
DcaRule.Of(
        "DCA-ONI-005",
        "The domain reaches nothing outside the process",
        "DCA-ONI-002 keeps frameworks out of the domain but lets the platform library in, and the platform library"
            + " is where files, paths, sockets, processes, the environment and the system clock are. A domain that"
            + " reads a file, asks the environment or the clock depends on the machine it runs on: it is neither"
            + " deterministic nor testable without that machine. Time and the outside reach the domain through a port"
            + " or as a value",
        arch => SelectionArchRule.ForEach(
            "types in the domain layer should reach nothing outside the process",
            () => arch.Types.Where(arch.InDomain),
            type =>
            {
                var runtime = arch.RuntimeType(type);
                var units = runtime is null ? [] : OwnUnits(runtime).ToList();
                var outside = type.Dependencies
                    .Select(d => d.Target)
                    .Where(target => IsOutsideType(target.FullName, Resolve(target)))
                    .Select(target => target.FullName)
                    .Concat(units.SelectMany(IntraClassCalls.IlInstructions).SelectMany(i => TypesOf(i.Operand))
                        .SelectMany(Parts)
                        .Where(t => IsOutsideType(t.FullName ?? t.Name, t))
                        .Select(t => $"{t.Namespace}.{t.Name}".Replace('+', '.')))
                    .Select(name => name.Split('<')[0])
                    .Distinct()
                    .OrderBy(n => n, StringComparer.Ordinal)
                    .ToList();
                var clock = units.SelectMany(IntraClassCalls.IlCalls)
                    .Where(ReadsTheSystemClock)
                    .Select(m => $"{m.DeclaringType!.FullName}.{m.Name["get_".Length..]}")
                    .Distinct()
                    .OrderBy(n => n, StringComparer.Ordinal)
                    .ToList();
                var lines = new List<string>();
                if (outside.Count > 0)
                {
                    lines.Add($"{type.FullName} depends on {string.Join(", ", outside)}");
                }

                if (clock.Count > 0)
                {
                    lines.Add($"{type.FullName} reads the system clock through {string.Join(", ", clock)}");
                }

                return lines;
            }))
    .Experimental()
    .Selecting("Types the layout places in the domain layer of every module root, the shared kernel's domain included.")
    .Checking(
        "No dependency - in a signature, a field, an attribute or a method body, lambdas and async methods included -"
            + " on a type of the platform's file system, network, processes, environment or console: a System.IO type"
            + " named File* or Directory*, System.IO.Path, DriveInfo, StreamReader, StreamWriter and RandomAccess, a"
            + " type assignable to System.IO.IOException, any type in System.IO.Pipes.., System.IO.MemoryMappedFiles..,"
            + " System.IO.IsolatedStorage.., System.IO.Enumeration.. or System.Net.., System.Diagnostics.Process,"
            + " ProcessStartInfo and Stopwatch, System.Environment and System.Console, nested types and generic"
            + " arguments included. System.Uri is a value and passes. And no read of DateTime.Now, DateTime.UtcNow,"
            + " DateTime.Today, DateTimeOffset.Now or DateTimeOffset.UtcNow - a TimeProvider handed in passes. A"
            + " Stream, TextReader or TextWriter handed in, in-memory streams and readers over a string (MemoryStream,"
            + " StringReader, StringWriter) and a date or an instant held as a value pass. The application and"
            + " adapter layers are not selected. An empty selection passes.",
        "hand the domain the value it needs - the instant, the setting, the content - or let it ask through an output"
            + " port the adapter implements")
```
