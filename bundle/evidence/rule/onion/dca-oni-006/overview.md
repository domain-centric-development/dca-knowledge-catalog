---
type: Reference
title: "The domain does not split text into lines (heuristic) — Overview"
tags: [reference]
evidence_for: /rule/onion/dca-oni-006.md
---

[Full node and context](/rule/onion/dca-oni-006.md). This is an evidence excerpt; retain the parent selection and caveats.

# The domain does not split text into lines (heuristic)

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Classes in <module>.domain.. of every module root, the shared kernel's domain included.

## Check

A heuristic over the calls. No call of String.lines(), of readLine() or lines() on a java.io.BufferedReader or a subtype of it, or of java.util.Scanner.nextLine(). String.split and Pattern.split are not reported whatever they split on: the bytecode carries the call but not the separator it is handed, so this reading is narrower than one over the source - a split on a line break or a tab passes here and is for the review. Reading a file line by line is also reported by DCA-ONI-005. The application and adapter layers are not selected. An empty selection passes.

## .NET reading

**Selection.** Types the layout places in the domain layer of every module root, the shared kernel's domain included.

**Check.** A heuristic over the calls, lambdas and async methods included. No call of ReadLine or ReadLineAsync on a System.IO.TextReader or a type derived from it (StringReader and StreamReader included), of System.Console.ReadLine, of System.IO.File.ReadLines, ReadAllLines or their async forms, or of MemoryExtensions.EnumerateLines. String.Split and Regex.Split are not reported whatever they split on: the IL carries the call but not, reliably, the separator it is handed, so this reading is narrower than one over the source - a split on a line break, a tab or Environment.NewLine passes here and is for the review. Reading a file line by line is also reported by DCA-ONI-005. The application and adapter layers are not selected. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Every module of every domain crate, the shared kernel's domain crate included. #[cfg(test)] items and test targets are not read. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** A heuristic over the method calls, whatever the receiver: no .lines() without arguments, and no split, splitn, rsplit, rsplitn, split_terminator or split_inclusive whose separator - the last argument - is the literal '\n', "\n", '\t', "\t" or "\r\n". A split on any other separator ('-', ',', a closure, a variable) passes: a value object parsing its own short notation splits nothing into lines. Calls inside the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! are read; a call in any other macro, a separator held in a constant or a variable, and the function form str::lines(text) are not seen. The application and adapter crates are not selected. An empty selection passes.

## Implementation

```java
DcaRule.of(
        "DCA-ONI-006",
        "The domain does not split text into lines (heuristic)",
        "Splitting text into lines is reading a document - the grammar of a file format, the"
            + " work of the adapter that reads the medium and hands the domain its model. A"
            + " domain that splits lines holds the document's text instead of the model, and"
            + " every change of the format reaches it. A value object that parses its own"
            + " short notation splits nothing into lines and passes",
        arch ->
            noClasses()
                .that(arch.inDomain())
                .should()
                .callMethodWhere(LINE_SPLITS)
                .allowEmptyShould(true))
    .experimental()
    .selecting(
        "Classes in <module>.domain.. of every module root, the shared kernel's domain"
            + " included.")
    .checking(
        "A heuristic over the calls. No call of String.lines(), of readLine() or lines() on a java.io.BufferedReader or"
            + " a subtype of it, or of java.util.Scanner.nextLine(). String.split and"
            + " Pattern.split are not reported whatever they split on: the bytecode carries"
            + " the call but not the separator it is handed, so this reading is narrower than"
            + " one over the source - a split on a line break or a tab passes here and is for"
            + " the review. Reading a file line by line is also reported by DCA-ONI-005. The"
            + " application and adapter layers are not selected. An empty selection passes.",
        "let the adapter read the document and hand the domain the model it describes")
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `inDomain()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
