---
type: Pitfall
title: The port hands over the file instead of the aggregate
tags: [pitfall, hexagonal, port-out, adapter, domain, onion]
review: draft
owner: DCA catalog maintainers
evidence: [/rule/hexagonal/dca-hex-023.md, /rule/onion/dca-oni-005.md, /rule/onion/dca-oni-006.md, /rule/onion/dca-oni-002.md, /guide/elements/application-layer-use-cases-application-business-rules.md, /guide/rules/application-layer-rules.md, /guide/rules/adapter-layer-rules.md, /marker/port-out/outputport.md, /marker/port-out/repository.md]
---

**When it applies:** the data an application keeps lives in a medium with a format of its own — text files, a
document format, a line-oriented export, a response body — and an output port reads or writes it.

The project has ports and adapters, every dependency points inward, and the rule suite is green. Yet the domain
parses: aggregates hold raw text and split it into lines, read headers and fields, and write the format back. The
port says why. It returns "the files, read as they are" — paths with their text, or a stream — and fails with the
platform's I/O error. The adapter behind it only reads and writes bytes.

## Why it is wrong

- **The port is cut at the medium, not at the model.** A port is the domain's contract with the outside; it speaks
  the aggregate, its values, a read model. A port that hands over the file leaves the translation from the medium
  into the model to its caller, and the caller is the domain.
- **The format's grammar moves inward.** Every change of the format — a new field, another separator, another
  encoding — reaches the aggregates, and the model is shaped by the file instead of the business.
- **The adapter loses its job.** Translating between the outside and the model is the adapter's work. An adapter
  that only moves bytes can be replaced by another medium only if every aggregate learns the new format as well.
- **The dependency rules do not see it.** The platform library is allowed in the domain, so files, paths and string
  splitting pass every check that looks only at frameworks and layers.

## How it shows up

- An output port's parameters or return types name a path, a file, a stream, the text of a file, or declare the
  platform's I/O failure.
- An aggregate or value object takes a whole document as a string and splits it into lines or fields.
- The domain reads the file system, the environment or the clock itself.
- The repository's adapter is a few lines of reading and writing; the parsing lives in the domain.

## What forbids it

- [An output port carries no type of the medium it reaches](/rule/hexagonal/dca-hex-023.md) — no file, path, stream,
  socket or I/O failure in a port's signature.
- [The domain reaches nothing outside the process](/rule/onion/dca-oni-005.md) — no file system, network, process,
  environment or system clock in the domain.
- [The domain does not split text into lines](/rule/onion/dca-oni-006.md) — a heuristic for the format's grammar
  in the domain.

All three are experimental: they are opt-in and a project that has the pitfall today freezes its violations first.

## Do instead

- **The port returns the model.** A repository returns the aggregate, a gateway returns the values the domain
  asks for; a write takes the aggregate. Its failures are the port's own, named in the domain's language.
- **The adapter translates.** It reads the medium, parses the format and builds the aggregate; on a write it renders
  the aggregate back into the format. A failure of the medium becomes the port's declared failure. Test the format
  at the adapter, against real files.
- **Time and the outside come in as values.** The use case hands the current instant to the aggregate; an adapter
  hands back what it read. The domain never asks the machine.
- **Moving an existing project:** cut one port at a time — move its parsing from the domain into its adapter,
  change the signature to the model, and let the frozen violations shrink.

## Anchors

- Guide: [What is a port, and what is not](/guide/elements/application-layer-use-cases-application-business-rules.md)
  · [Application layer rules](/guide/rules/application-layer-rules.md) · [Adapter layer rules](/guide/rules/adapter-layer-rules.md)
- Markers: [OutputPort](/marker/port-out/outputport.md) · [Repository](/marker/port-out/repository.md)
- Related pitfalls: [Framework leak in the domain layer](/pitfall/framework-leak-in-domain.md) ·
  [A standard algorithm re-implemented instead of asking for the library](/pitfall/a-standard-algorithm-re-implemented-instead-of-asking-for-the-library.md)
