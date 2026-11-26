---
type: Section
title: "Three levels, by what a wish sets off"
chapter: Finding the bounded contexts by event storming
source: guide
resource: dca-guide/process/finding-contexts.md
tags: [guide, section]
---

Event storming is not run for every wish. It scales with what the wish touches.

| Level | The wish | What runs | Who decides |
|---|---|---|---|
| 1 | stays within the map | a light check: which context, which terms and operations of its glossary, which events — and whether one of them leaves the context | nobody; the story is written as usual |
| 2 | does not fit the map: a new context, a new relationship, an event handed to another context | a targeted event storming over the wish's slice only; the story is not written yet | the person: a new context or a widened one, the integration events as hand-over points, the change to the domain map |
| 3 | a rebuild or a new product | the full event storming: all passes, the blind one included, the synthesis, an in-between epic to move the code | the person, started on purpose — never from a wish |

A product that is one context, built as an app of its own, pays nothing. Its domain map names one
context; level 1 is trivial, and level 2 only fires where a wish truly leaves it. How many contexts a
product has stays the person's decision, never the tool's.
