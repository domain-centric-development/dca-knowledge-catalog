---
type: Section
title: The criterion for a context
chapter: Finding the bounded contexts by event storming
source: guide
resource: dca-guide/process/finding-contexts.md
tags: [guide, section]
---

A cut is right when every context passes one test.

**A context lives on its own from its interface to its storage.** It has its own UI or API, its own
use cases, its own model and its own repositories. Nothing of another context is needed to run it,
apart from what reaches it as events.

**Dependencies between contexts are asynchronous and few.** A context hands over through integration
events. Each event carries the values its receiver needs, never a reference the receiver would have
to follow back. So each context could run on a system of its own.

**Synchronous only as a read-only Conformist on a published model that changes seldom.** A context
may read another's Published Language — a product description, a glossary, a configuration, a
catalog of rules — as long as it changes nothing in it and the model changes seldom and reads the
same everywhere. A context never asks another synchronously for an answer or for state that changes
often. Such a call couples the two at runtime: one is down, both are down; one changes its model,
both are deployed.

Reading the event stream is how a context receives events, not a read of another's model.

**Each context serves its own view; a view embeds another's part read-only.** The rule above is about a
context's flow — what it needs to decide and go on. A screen is something else: it only shows. Each
context serves its own view, and where that view shows another context's data, it embeds that
context's part — a fragment, a read-only query of its api — as micro frontends do. Data a view only
shows is never replicated into a context for the view's sake; events carry only what a context's own
flow needs. No view decides anything, and a part whose context does not answer stays empty instead of
taking the view down.

If a context fails the test, the cut is wrong, not the test. Two places a cut usually breaks:

- **A synchronous write into another context.** Ordering writes the order's status into Shipping's
  table. Either the status belongs to one of them and the other learns of it through an event, or
  the two are one context.
- **A synchronous question about live state.** Ordering asks Inventory "is it in stock?" during
  checkout. Either Ordering keeps its own read model fed by Inventory's events, or reservation is a
  step of a process both take part in, through events.
