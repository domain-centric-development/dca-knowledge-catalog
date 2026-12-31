---
type: Reference
title: An output port carries no type of the medium it reaches — Overview
tags: [reference]
evidence_for: /rule/hexagonal/dca-hex-023.md
---

[Full node and context](/rule/hexagonal/dca-hex-023.md). This is an evidence excerpt; retain the parent selection and caveats.

# An output port carries no type of the medium it reaches

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Every interface anywhere under scan assignable to the output-port role - repositories, stores, gateways, event publishers and every other output port alike - with its methods, inherited ones included, the type arguments it gives its supertypes resolved; static methods and the methods of platform supertypes (java..) are not selected. Of each method its parameter types, its return type and the types of its throws clause are read, unwrapped from generic arguments, bounds and arrays at any depth, so List<Path> and Optional<File> count.

## Check

None of those types is a type of the platform's file, path, stream, channel or socket API, nor the platform's I/O failure: java.io.File, any type in java.nio.file.. or java.nio.channels.., a type assignable to java.io.InputStream, java.io.OutputStream, java.io.Reader or java.io.Writer, a java.net type assignable to Socket, ServerSocket, DatagramSocket or SocketAddress or named Socket*, and a type assignable to java.io.IOException or java.io.UncheckedIOException - declared in the throws clause or wrapped in the return type. A port extending java.io.Closeable is not reported for its inherited close(). The implementations of the ports are not selected; an adapter reads and writes the medium freely. Each method that names such a type is reported with the types it names. An empty selection passes.

## .NET reading

**Selection.** Every interface in the loaded assemblies assignable to the output-port role - repositories, stores, gateways, event publishers and every other output port alike - with its methods, the methods of the interfaces it extends included with their type arguments; property getters count as methods by their return type. The methods of platform interfaces (System..) and the vocabulary's own interfaces are not selected. Of each method its parameter types and its return type are read, unwrapped from generic arguments, arrays and by-ref at any depth, so Task<Stream>, IEnumerable<FileInfo> and TextReader[] count. .NET has no throws clause: a failure the method throws is not in its signature and is not read.

**Check.** None of those types is a type of the platform's file, stream or socket API, nor the platform's I/O failure: a type assignable to System.IO.FileSystemInfo (FileInfo, DirectoryInfo), System.IO.Stream, System.IO.TextReader or System.IO.TextWriter, any type in System.Net.Sockets.., and a type assignable to System.IO.IOException wrapped in the return type. A path is a string in .NET and is not seen. A port extending IDisposable or IAsyncDisposable is not reported for its inherited Dispose. The implementations of the ports are not selected; an adapter reads and writes the medium freely. Each method that names such a type is reported with the types it names. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Every trait of the workspace that carries the output-port role - repositories, stores, event publishers and every other output port alike; a trait with the DomainGateway role only is no output port and is not selected - the building blocks' own excluded, and every trait of the workspace such a port extends, with the methods each declares. Of each method its parameter types and its return type are read, every path in them - through references, tuples, slices, Option, Result, Vec, Box and every other generic argument, the Output of an impl Future or a dyn Future, the bounds of impl Trait and dyn Trait - and a generic parameter of the method or the trait stands for its bounds. A method of a building-block supertrait and an associated type of the trait are not read.

**Check.** None of those paths names an item of the platform's file, path, stream or network API, nor the platform's I/O failure: anything in std::fs, std::path (Path, PathBuf), std::io (io::Error, io::Result, the Read, Write, BufRead and Seek traits, BufReader, BufWriter, Stdin, Stdout and the other readers and writers) or std::net. Paths are resolved through the module's use declarations: an io::Result after use std::io; counts, a type of the project's own named Path does not. Crates outside std (an async runtime's fs or io) are not checked. The implementations of the ports are not selected; an adapter reads and writes the medium freely. Each method that names such a type is reported with the types it names. An empty selection passes.

## Implementation

```java
DcaRule.of(
        "DCA-HEX-023",
        "An output port carries no type of the medium it reaches",
        "A port is the domain's contract with the outside; it speaks the model - the"
            + " aggregate, its values, a read model. A port that hands over the medium - a"
            + " file, a path, a stream, a socket, the failure of reading one - leaves the"
            + " translation from the medium into the model to its caller, and the caller is"
            + " the application and in the end the domain: the adapter only moves bytes, the"
            + " format's grammar moves inward. The adapter behind the port reads the medium"
            + " and returns the model",
        arch -> {
          DescribedPredicate<JavaClass> outputPort = arch.layout().markers().is("outputPort");
          return classes()
              .that(
                  DescribedPredicate.describe(
                      "are output port interfaces", c -> c.isInterface() && outputPort.test(c)))
              .should(carryNoMediumType())
              .allowEmptyShould(true);
        })
    .experimental()
    .selecting(
        "Every interface anywhere under scan assignable to the output-port role -"
            + " repositories, stores, gateways, event publishers and every other output port"
            + " alike - with its methods, inherited ones included, the type arguments it gives"
            + " its supertypes resolved; static methods and the methods of platform supertypes"
            + " (java..) are not selected. Of each method its parameter types, its return type"
            + " and the types of its throws clause are read, unwrapped from generic arguments,"
            + " bounds and arrays at any depth, so List<Path> and Optional<File> count.")
    .checking(
        "None of those types is a type of the platform's file, path, stream, channel or"
            + " socket API, nor the platform's I/O failure: java.io.File, any type in"
            + " java.nio.file.. or java.nio.channels.., a type assignable to java.io.InputStream,"
            + " java.io.OutputStream, java.io.Reader or java.io.Writer, a java.net type"
            + " assignable to Socket, ServerSocket, DatagramSocket or SocketAddress or named"
            + " Socket*, and a type assignable to java.io.IOException or"
            + " java.io.UncheckedIOException - declared in the throws clause or wrapped in the"
            + " return type. A port extending java.io.Closeable is not reported for its"
            + " inherited close(). The implementations of the ports are not selected; an"
            + " adapter reads and writes the medium freely. Each method that names such a type"
            + " is reported with the types it names. An empty selection passes.",
        "let the port take and return the model - the aggregate, its values or a read model -"
            + " and translate the medium in the adapter that implements it")
```

## Helpers
