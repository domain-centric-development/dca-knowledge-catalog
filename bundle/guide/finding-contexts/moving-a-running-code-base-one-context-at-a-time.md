---
type: Section
title: Moving a running code base one context at a time
chapter: Finding the bounded contexts by event storming
source: guide
resource: dca-guide/process/finding-contexts.md
tags: [guide, section]
---

A new cut on a code base that runs is not a rewrite. The code moves into its contexts piece by piece,
and the product keeps working after every piece. Four lessons hold for it.

**Boundary decisions come first, as tasks of their own.** Moving a context runs into questions the
move cannot answer: who writes a record that two contexts write today, where a reading lives, whether
a test that pins old behaviour may change. Each is a real design decision. Asked one by one, in the
middle of a move, each stops the work. So they are found before the move — by a reader that has the
code in front of it — and answered in one sitting. Each answer becomes a task that runs before the
move:

- **One writer per file and per model.** Where two contexts write the same record, one becomes its
  owner and the other publishes an event the owner applies.
- **Reads go onto events before the move.** Where a context reads another's live state, it gets its
  own read model fed by events first. Then the move changes no behaviour.

**A move is a task, and its tests move with their code.** A move that changes no behaviour carries no
new acceptance criteria; the whole suite is its evidence. The tests move with the code they test:
their behaviour and assertions stay, their imports and module may change. A rule "a test stays as it
is" means the behaviour, not the bytes of the file.

**A hand-over made visible is the one criterion.** A story that moves code and claims criteria finds
them green before it starts. What is new is a hand-over that was a write into another context and
is now an event on the stream. That event is the criterion, and nothing else.

**The architecture suite reads one module per layer and per context.** When each context has its own
module per layer — domain, application, adapters — the rule suite sees the boundary in the module
graph. A raw import across contexts then fails the build, and two names for the same context are
refused. The cut stays honest while it is being made.
