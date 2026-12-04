---
type: Section
title: Is it an aggregate?
chapter: Repository vs. Store
source: guide
resource: dca-guide/architecture/repository-vs-store.md
tags: [guide, section]
---

The choice between the two ports follows from one question asked first: is the concept an aggregate? Neither its name
nor where it is kept decides; four criteria do, and all four must hold:

| # | Criterion | Question |
|---|---|---|
| 1 | Identity | Does it keep one identity for its whole life, independent of where it lies — not a path, not a row number? |
| 2 | Lifecycle by commands | Is it created, changed or ended by operations of the domain, each a method of the root? |
| 3 | Invariants on change | Must a rule spanning its parts hold after every change — one a stale or concurrent write could break? |
| 4 | Its own transaction | Can it be changed alone, without changing another aggregate in the same transaction? |

All four → an aggregate root and a repository. One missing → a value, an entity inside another aggregate, or data a
store records. Three signs that a concept marked as a value or kept behind a store is an aggregate after all:

- its state is loaded, changed and written back — a store method that replaces a whole state (`replace(lock)`,
  `write(text)`) is a repository's `save` without the aggregate;
- it is written through more than one port — one lifecycle with two ways in;
- the rule that must hold on a change sits in a use case ("a value a person wrote is never overwritten").

**Many entries decide nothing.** That a concept occurs many times says nothing about the port — orders are many
aggregates, one per order. A store fits when the single entry has no identity that matters and no lifecycle: it is
appended and then only queried — counted, checked for existence, searched — as login attempts are. A rule over the
set of entries decides by how strictly it must hold. If it may be slightly off under concurrency — block a login after
five failures, where a sixth that slips through does no harm — a store and a query decide it. If it must hold strictly
on every change — no seat booked twice — the set itself is the aggregate: the performance with its seats, one boundary
a concurrent write cannot break.

The same test cuts the domain model into packages: a concept that passes gets an aggregate package of its own with
root and repository; only values that fail it go into a concept module (see Cutting the domain model in the package
structure).

**Storage is the adapter's.** An aggregate is not a file and not a table. One file may hold one aggregate (the file
name its id), several (one row each, each with its own state), or one aggregate may span several files (a rule that
must hold across all of them makes them one boundary). The repository's adapter maps between the two; the model and
its ids are the same whether the adapter reads files today or a database later. A file adapter takes the digest of
what it read as the aggregate's version and refuses a save whose expected digest no longer matches — the lost-update
protection the aggregate rules ask for.
