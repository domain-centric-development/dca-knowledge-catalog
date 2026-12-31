---
type: Section
title: Is it an aggregate?
chapter: Repository vs. Store
source: guide
resource: dca-guide/architecture/repository-vs-store.md
tags: [guide, section]
---

The choice between the two ports follows from one question asked first: is the concept an aggregate? Neither its name
nor where it is kept decides; four criteria do, and all four must hold. They are asked of the concept in the domain,
not of the code as it stands: that nothing writes it yet, or that only one adapter reads it today, answers none of them.

| # | Criterion | Question |
|---|---|---|
| 1 | Identity | Does it keep one identity for its whole life, independent of where it lies — not a path, not a row number? |
| 2 | Lifecycle by commands | Is it created, changed or ended by operations of the domain — performed today or already part of what the domain does with it — each a method of the root? |
| 3 | Invariants of the whole | Must a rule spanning its parts hold whenever it exists and after every change — one a stale or concurrent write could break? |
| 4 | Its own transaction | Can it be changed alone, without changing another aggregate in the same transaction? |

All four → an aggregate root and a repository. One missing → a value, an entity inside another aggregate, or data a
store records. Three signs that a concept marked as a value or kept behind a store is an aggregate after all:

- its state is loaded, changed and written back — a store method that replaces a whole state (`replace(lock)`,
  `write(text)`) is a repository's `save` without the aggregate;
- it is written through more than one port — one lifecycle with two ways in;
- the rule that must hold on a change sits in a use case ("a value a person wrote is never overwritten");
- a rule over its parts is checked where it is read — on loading, in a parser or an adapter, or a second time by
  another reader of the same data.

**Read-only today is not an answer.** A definition that the running system only reads — a workflow, a price list, a
set of rules — still has an identity, rules over the whole and operations that create and replace it, even where a
text editor performs them for now. Put behind a store, its rules scatter over every reader, and the day it is edited
through the application there is no root to hold them. Model the root; let a published state be immutable and a change
yield a new version, and let whoever runs against it keep the identity and the version.

**How it is asked tells the two apart.** An aggregate is fetched by its identity, to change exactly that one or to ask it
what may happen to it. A store is asked by searching and counting over many entries, seldom for a single one. The
`Store` is the port for operational data: recorded, searched and counted, with no rules of its own. It records and is
read; it decides nothing. A type it hands out that refuses a change is an aggregate without its root,
and a store that hands out one value and takes it back, whatever the methods are called, is a repository without its
aggregate (`DCA-RS-011`, `DCA-RS-012` in Rust, experimental).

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
