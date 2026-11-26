---
type: Section
title: "Event storming by agents, blind"
chapter: Finding the bounded contexts by event storming
source: guide
resource: dca-guide/process/finding-contexts.md
tags: [guide, section]
---

Event storming finds the cut from behaviour, not from code. With agents, it runs as several passes,
each in a fresh context of its own, each writing one file:

| Pass | Reads | Writes |
|---|---|---|
| Events | the product description, the epics, the code | a timeline of domain events, in the past tense |
| Commands | the same | who triggers what: actors, commands, the policies "whenever … then …" |
| Aggregates | the same | what is written consistently in one step, the read models, the hotspots |
| Masterplan | the plan and the epics only | the events and boundaries the plan intends |
| **Blind** | behaviour only: the product description, the epics' intent and journey, the stories' Given/When/Then | the timeline, the aggregates and the boundaries — from nothing else |

**The blind pass reads no domain map, no context fields and no code.** A domain map that exists is
read as the answer, and the pass confirms it. A context field on each story is the old cut written
down a second time. Code that is not finished shows how it is built today, not where its boundaries
belong. The blind pass is the one that can disagree; the others find the detail.

A pass that reads the existing map confirms it. That is no evidence for the map. Only the blind pass
counts as evidence for a boundary.

### The synthesis

The passes are compared in one more step:

- **Seams appear where few events cross.** A cluster of aggregates and events that talk among
  themselves and send few events out is a context.
- **Pivotal events mark a boundary.** Where the language changes and someone else takes over, the
  event that crosses is a hand-over point. An event that stays in one sequence of steps is no
  boundary, however important it is.
- **Where the passes disagree, the criterion decides.** The blind pass may split what the criterion
  keeps together: three steps of one process, synchronous among themselves, are one context.
- **The same word in two meanings is a boundary.** "Order" as a cart being filled and "order" as a
  shipment being packed are two contexts, each with its own glossary.

The customer journey checks the result. It is walked once across the contexts, from the first
contact to the last, and each step is named by the event that hands it over. A step that needs a
synchronous call outside the rule above, or a file another context writes, shows the cut is not yet
right.

A command name in the client is a hint, not a cut. A verb of a command line or a menu often shows a
feature, sometimes a context.

### Hand-over points are integration events

Every hand-over the synthesis found becomes an integration event (`…Event`), a published contract
mapped from the domain event at the boundary. Domain events stay inside their context.

- **A domain event is thin**: the aggregate's id and what changed. A listener in the same context
  loads the rest through its repository.
- **An integration event is fat**: it carries every value its receiver needs. The mapper at the
  boundary builds it from the domain event and what it loads.

Both land in an outbox; another context reads only integration events. The mechanics are in
[Optional events and reliable delivery](/guide/integration-patterns/optional-events-and-reliable-delivery.md)
and [Reacting to an event](/guide/integration-patterns/reacting-to-an-event.md).
