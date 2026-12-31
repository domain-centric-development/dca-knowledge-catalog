---
type: Reference
title: The domain reaches nothing outside the process — Overview
tags: [reference]
evidence_for: /rule/onion/dca-oni-005.md
---

[Full node and context](/rule/onion/dca-oni-005.md). This is an evidence excerpt; retain the parent selection and caveats.

# The domain reaches nothing outside the process

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Classes in <module>.domain.. of every module root, the shared kernel's domain included.

## Check

No dependency - in a signature, a field, an annotation or a method body - on a type of the platform's file system, paths, network or processes: a java.io type named File*, java.io.RandomAccessFile, java.io.Console and java.io.PrintStream (so a write to the standard output is reported), a type assignable to java.io.IOException or java.io.UncheckedIOException, any type in java.nio.file.., java.nio.channels.. or java.net.. except java.net.URI, java.lang.ProcessBuilder and java.lang.Process, nested types included. A URI is a value; a URL is not, its equals resolves the host over the network. And no call of Runtime.exec, of System.getenv, System.getProperty, System.currentTimeMillis or System.nanoTime, nor of a zero-argument now() of a java.time type - now(Clock) with a clock handed in passes. In-memory streams and readers over a string, a date or an instant held as a value and java.io.Serializable pass. The application and adapter layers are not selected. An empty selection passes.

## .NET reading

**Selection.** Types the layout places in the domain layer of every module root, the shared kernel's domain included.

**Check.** No dependency - in a signature, a field, an attribute or a method body, lambdas and async methods included - on a type of the platform's file system, network, processes, environment or console: a System.IO type named File* or Directory*, System.IO.Path, DriveInfo, StreamReader, StreamWriter and RandomAccess, a type assignable to System.IO.IOException, any type in System.IO.Pipes.., System.IO.MemoryMappedFiles.., System.IO.IsolatedStorage.., System.IO.Enumeration.. or System.Net.., System.Diagnostics.Process, ProcessStartInfo and Stopwatch, System.Environment and System.Console, nested types and generic arguments included. System.Uri is a value and passes. And no read of DateTime.Now, DateTime.UtcNow, DateTime.Today, DateTimeOffset.Now or DateTimeOffset.UtcNow - a TimeProvider handed in passes. A Stream, TextReader or TextWriter handed in, in-memory streams and readers over a string (MemoryStream, StringReader, StringWriter) and a date or an instant held as a value pass. The application and adapter layers are not selected. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Every module of every domain crate, the shared kernel's domain crate included. #[cfg(test)] items and test targets are not read. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No path names an item of std that reaches outside the process: anything in std::fs, std::path, std::net, std::process, std::env or std::io (std::io::stdout() and the readers and writers included), nor std::time::SystemTime or std::time::Instant - a use declaration or a path in a signature, a field or a body, resolved through the module's use declarations (an io::Result after use std::io; counts, a type of the project's own named Path does not). Nor does it call print!, println!, eprint!, eprintln! or dbg!, which write to the standard output or error. Each path is reported with what it names. A std::time::Duration, a date or an instant held as a value of the project's own, and core's and alloc's items pass; crates outside std are DCA-ONI-002's. The application and adapter crates are not selected. An empty selection passes. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.of(
        "DCA-ONI-005",
        "The domain reaches nothing outside the process",
        "DCA-ONI-002 keeps frameworks out of the domain but lets the platform library in, and"
            + " the platform library is where files, paths, sockets, processes, the"
            + " environment and the system clock are. A domain that reads a file, asks the"
            + " environment or the clock depends on the machine it runs on: it is neither"
            + " deterministic nor testable without that machine. Time and the outside reach"
            + " the domain through a port or as a value",
        arch ->
            noClasses()
                .that(arch.inDomain())
                .should()
                .dependOnClassesThat(OUTSIDE_TYPES)
                .orShould()
                .callMethodWhere(OUTSIDE_CALLS)
                .allowEmptyShould(true))
    .experimental()
    .selecting(
        "Classes in <module>.domain.. of every module root, the shared kernel's domain"
            + " included.")
    .checking(
        "No dependency - in a signature, a field, an annotation or a method body - on a type"
            + " of the platform's file system, paths, network or processes: a java.io type"
            + " named File*, java.io.RandomAccessFile, java.io.Console and java.io.PrintStream"
            + " (so a write to the standard output is reported), a type assignable to"
            + " java.io.IOException or java.io.UncheckedIOException, any type in"
            + " java.nio.file.., java.nio.channels.. or java.net.. except java.net.URI,"
            + " java.lang.ProcessBuilder and java.lang.Process, nested types included. A URI is"
            + " a value; a URL is not, its equals resolves the host over the network. And no call of Runtime.exec, of"
            + " System.getenv, System.getProperty, System.currentTimeMillis or"
            + " System.nanoTime, nor of a zero-argument now() of a java.time type - now(Clock)"
            + " with a clock handed in passes. In-memory streams and readers over a string, a"
            + " date or an instant held as a value and java.io.Serializable pass. The"
            + " application and adapter layers are not selected. An empty selection passes.",
        "hand the domain the value it needs - the instant, the setting, the content - or let"
            + " it ask through an output port the adapter implements")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inDomain()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
