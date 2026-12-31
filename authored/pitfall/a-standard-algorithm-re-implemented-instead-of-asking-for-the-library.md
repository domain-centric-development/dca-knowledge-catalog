---
type: Pitfall
title: A standard algorithm re-implemented instead of asking for the library
tags: [pitfall, onion, domain, governance]
review: draft
owner: DCA catalog maintainers
evidence: [/rule/onion/dca-oni-002.md, /rule/onion/dca-oni-005.md, /guide/rules/domain-layer-rules.md, /guide/dependency-structure/forbidden-dependencies.md]
---

**When it applies:** a dependency rule limits which libraries the domain may use, and the domain needs a computation
that a well-known library provides — a hash, a checksum, an encoding, a parser for a standard notation.

The rule forbids the library, the build is red, and the quickest way to green is to write the algorithm by hand. The
domain now carries its own hash function or its own parser. The rule passes, and nobody decided anything: the
question whether the domain may use that library was never asked.

## Why it is wrong

- **A re-implementation is a defect waiting to be found.** A standard algorithm has corner cases, test vectors and
  years of fixes behind it. A hand-written copy has none of them, and its errors look like data, not like a crash.
- **The rule did not ask for it.** A dependency rule says where a library may be used. It says nothing about copying
  the library into the code it guards; the copy keeps the letter of the rule and drops its reason.
- **The decision is hidden.** Whether a library belongs in the domain is a project decision with a person behind it.
  A re-implementation makes that decision silently, and it is harder to undo than a line in a list.

## How it shows up

- The domain contains a hash, checksum, encoding or parser for a published standard, written from scratch.
- Its tests compare against values computed elsewhere, or there are none.
- The commit that added it also turned a dependency rule green.

## Do instead

Ask where the computation belongs, then ask the person who decides:

- **The computation belongs where its library is allowed.** When it is technical — reading a format, talking to the
  outside — it is the adapter's work, and the adapter may use the library. The domain gets the result as a value.
- **Or the library goes on the domain's allowed list.** When the computation is part of the model — the aggregate
  decides by it — the person who owns the architecture puts the library on the list of libraries the domain may use.
  That is one line in the rule's configuration, visible in review.
- **Never a re-implementation.** When neither is decided yet, stop and ask; a red build with an open question is
  better than a green build with a hidden copy.

## What it touches

- [The Domain Model should be framework independent](/rule/onion/dca-oni-002.md) — the rule that keeps libraries out
  of the domain and carries the project's allowed list.
- [The domain reaches nothing outside the process](/rule/onion/dca-oni-005.md) — reading a medium is the adapter's,
  so is the library that reads it.

## Anchors

- Guide: [Domain layer rules](/guide/rules/domain-layer-rules.md) ·
  [Forbidden dependencies](/guide/dependency-structure/forbidden-dependencies.md)
- Related pitfalls: [The port hands over the file instead of the aggregate](/pitfall/the-port-hands-over-the-file-instead-of-the-aggregate.md) ·
  [Framework leak in the domain layer](/pitfall/framework-leak-in-domain.md)
