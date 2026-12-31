---
type: Reference
title: "Application Layer (Use Cases / Application Business Rules) — What is a port, and what is not"
tags: [reference]
evidence_for: "/guide/elements/application-layer-use-cases-application-business-rules.md#what-is-a-port-and-what-is-not"
---

[Full node and context](/guide/elements/application-layer-use-cases-application-business-rules.md#what-is-a-port-and-what-is-not). This is an evidence excerpt; retain the parent selection and caveats.

### What is a port, and what is not

An **input port** is what the application offers to its drivers: one interface per use case, called
by an incoming adapter. An **output port** is a capability the application needs but does not own:
persistence, another bounded context, an external system, messaging, the identity of the caller. The
application declares it in its own language; an adapter fulfils it, whether that adapter talks to a
database, a broker, a sibling module or a `HashMap`. What makes it a port is responsibility and
dependency direction, not distance: an in-memory adapter in the same process fulfils an output port
as well as a remote one. Both port kinds are declared in the application layer. A use case calls
output ports; an incoming adapter may use one port too — the identity port, which translates request
context into the project's language before the caller becomes a field of the Command or Query.

**This is narrower than Cockburn's.** In *Hexagonal Architecture Explained* (Cockburn & Garrido de
Paz, 2024) a port is a conversation the application has with the outside — an application may have
very few, and a single driving port can carry every use case. DCA cuts one input port per use case
instead, so that the application's offer is readable from the type list and a use case's contract
has a name the ubiquitous language can hold. What DCA keeps is the part that carries the pattern:
the direction of dependency, the adapter as the replaceable side, and the port owned by the
application rather than by the technology. The cost is more interfaces; the gain is that
`DCA-USE-017` can check that a class exposes nothing beyond its port, which a god-port makes
meaningless.

Not everything a use case calls is a port, and not every interface an adapter implements is one:

- **Execution semantics** are not a port. A transaction boundary defines how several port calls run
  together; it is no capability the application lacks, it is how the application runs.
  `TransactionBoundary` lives in the building blocks' `application` package and does not extend
  `OutputPort`.
- **Adapter-internal mechanics** are not a port. Cookies, tokens, sessions and response headers
  belong to the incoming adapter that owns the protocol. An interface for them may exist, but it
  lives in the adapter package and carries no `OutputPort` marker.
- **An inbound question dressed as an output port** is not one. When a filter or adapter asks its own
  bounded context whether an account exists or an order is open, the call points inward: that is a
  query use case or the context's published API.

The test in one sentence: *does the application need this capability without owning it, and does
the dependency point from the adapter to the port?* If not, drop the `OutputPort` marker and put
the type where its caller lives.

**An output port carries the model, not the medium.** Where the port is cut decides who does the
translation. A port that returns "the files, read as they are" — paths with their text, failing with
the platform's I/O error — leaves the adapter nothing but the reading; the format's grammar moves to
the caller, and the caller is the domain. The aggregate then holds the file's text and parses it,
and every change of the format reaches the model. A port that returns the aggregate puts the
grammar where the medium is: the adapter reads the file, parses it and hands back the aggregate or
its values; its own failure becomes the port's declared failure. The same holds for a stream, a
socket or a response body. `DCA-HEX-023` (experimental) checks the signature: no file, path,
stream, socket or I/O failure in a port's parameters, return types or declared failures.
