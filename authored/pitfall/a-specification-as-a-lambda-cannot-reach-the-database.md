---
type: Pitfall
title: "A specification as a lambda cannot reach the database"
tags: [pitfall, domain, specification, adapter, port-out]
review: draft
owner: DCA catalog maintainers
evidence: [/marker/tactical/specification.md, /template/specification.md, /decision/specification-vs-query-method.md]
---

**When it applies:** a repository or store method takes a specification, and the rule is built as a lambda, a
function-typed field or a captured closure — or the project writes its own combinators that wrap such functions.
The pitfall does not apply to a specification that is only ever asked about a candidate already in hand.

A specification exists so an outgoing adapter can translate it into a query. A lambda carries no data the adapter can
read: it can be called, not inspected. The adapter then has one way to answer — load every entry and call the lambda on
each. It works on ten rows in a test and fails on ten million in production, and no rule and no review of the use case
sees it, because the use case is correct.

## Why it happens

- **The language makes a lambda the shortest specification.** `Specification<T>` has one method, so a lambda fits it;
  a combinator written as `candidate -> a.isSatisfiedBy(candidate) && b.isSatisfiedBy(candidate)` looks finished.
- **The in-memory adapter hides it.** The test double filters in memory anyway, so the first adapter that would have
  to translate is the production one.

## The cure

- Each leaf is a type of its own whose state is values (value objects, ids, amounts), named in the ubiquitous language.
- Combine leaves only with the building blocks' composites (`and`, `or`, `not`, `allOf`, `anyOf`): immutable types
  holding their operands, so the tree is data.
- The adapter walks the composites generically and maps each leaf type through a mapping it owns. A leaf it has no
  mapping for is refused with a named failure — never answered by a full load filtered in memory.

## Related

- [Specification](/marker/tactical/specification.md) — the marker contract; the composites are part of the building
  blocks.
- [Specification template](/template/specification.md) — a leaf as a type of its own and a combination of leaves.
- [Specification or query method](/decision/specification-vs-query-method.md) — when a store method takes a
  specification at all.
