---
type: Section
title: The backlog contract
chapter: "Delivering a story: backlog, stages, gates"
source: guide
resource: dca-guide/process/factory.md
tags: [guide, section]
---

The backlog is markdown with front matter, one file per item, readable and reviewable without any
tooling — no database, and no JSON as the source of truth.

```text
product/epics/
  <epic>/
    epic.md              the epic
    <story>/             one story, a folder named after its id
      story.md           the story, with its state in its front matter
      decisions/         its questions and acceptances, one file each
      findings.md        the judge's confirmed findings, kept once it is delivered — with origin and outcome
```

One shape for both: a folder and its file. Everything that belongs to a story lives in its folder.
Stories stay with their epic for life. *Backlog* is a view — the stories that can be pulled:
approved, not delivered, their dependencies met — not a folder things move in and out of. A story's
id is unique in the whole project; a second one under the same id is refused, naming both.

An **epic** carries four mandatory fields, and a story whose epic is missing one of them is
refused before any planning starts:

| Field | Meaning |
|---|---|
| `intent` | why the epic exists — the problem, not the solution |
| `goal` | what changes for the user when it is delivered |
| `metric` | the **outcome event** that measures it (see below) |
| `domain_contact` | who answers domain questions for this epic |

This is not bureaucracy. A stage that cannot read the intent invents one, and an invented intent is
indistinguishable from a stated one once it is in the code.

**An epic may wait for another.** `depends_on:` in the epic names the epics that must be delivered before its
stories start; an epic is delivered when every one of its stories is. Without it, epics run side by side
where the factory runs more than one story, and the earlier epic first where it runs one. The order is
written down, never assumed: an epic that names no epic there is, itself or a cycle is refused.

A **story** names the bounded context it changes — a context the designed map already carries,
built or not yet — and states its acceptance criteria as observable end-user behaviour. Each criterion is a
scenario with a **key**, grouped under the business rule it illustrates:

```markdown
## Acceptance criteria

### Rule: An entry nobody has recorded is not an error

#### shows-empty-state (happy path)
- Given the reader has recorded nothing
- When they open the list
- Then they see an invitation to start
- And no error is shown

### Rule: The newest entry comes first

#### lists-newest-first
- Given entries recorded on Monday and on Tuesday
- When the reader opens the list
- Then Tuesday's entry is shown first

## Out of scope

- Archiving entries — a story of its own.

## Assumptions

- open: Does an archived entry still count towards the list?
```

A scenario may carry a `Title:` line under its heading; without one, its title is the key in words. The
scenario's end-to-end test carries that title verbatim as its display name, and the gate checks it: two
implementations of one story then name the test alike, and a test report names the scenario it proves.

A scenario has exactly one `When`. Two triggers are two scenarios, and every rule has at least one
scenario. A check can count both, and does. Concrete values belong in the steps, because a value is
what turns a range or a default into a question someone answers. A criterion may also be one line,
`- <key>: <criterion>`; the scenario form is what makes the gaps visible. `## Out of scope` names
what the story deliberately leaves to another, so no stage builds it on the way.

The key is lowercase, hyphenated and names the behaviour. It is committed: the test stage records it
next to the test that proves it, and the gate joins the two on it. A running number would point at
nothing the moment the list is reordered.

`## Assumptions` is the asynchronous channel to the domain contact — one line per assumption, `open:`
or `answered:`. An assumption is a question, never a decision the team took itself. A story whose
criterion silently answers one of its own open assumptions is not ready; that contradiction is worth
finding before the code exists, not after.

A `status` field (`draft` / `approved` / `superseded`) carries the one thing no script can check: a
human released this story for building. The most expensive mistake is well-built wrong code.

**A run asks no one.** Before its questions are asked, a drafted story is read by three readers that
did not write it, each in a context of its own: one explains the story back — what is built, for
whom, what is observable at the end — and the paraphrase is compared with the story; the other reads
it against its sources — the context's glossary and spec, the stack profile, the code the story
names and the rules the profile switches on — and lists what contradicts them, what two readings
would build differently, what seems to hold already and what the rules would refuse; the third reads
the project's own code as far as the change reaches and names the decisions its plan would otherwise
stop for — a write across a context boundary, a type two contexts would share, a test that pins the
behaviour the change alters — and the criteria that hold already. Where a source
decides, the story is corrected without a question; a reader cites its source by an anchor — a glossary term or
a heading, a criterion's key, a table row by its first cell, a code symbol by its definition — and the gate finds
the anchor and the cited word in its section, so an invented source becomes a question, never a correction, and a
line moved around the anchor stops nothing. A record from before anchors cites a line; where that line moved and
the word stands elsewhere in the file, the record is stale and the readers read again. What stays open joins the
question pass below. A released story read again asks its person once: each answer changes the story, and readers
who read it anew after every answer find the next level of detail without end. Read again on the answer, they read
only what it changed, and what they still leave open is the plan's to decide. The record — the story's digest, each reader's state, every row and what became
of it — lies beside the story as `review.md`, and from the contract that brings it a release waits for
it. A question a run still asks is checked against it: if the story's sources showed it, the miss is
counted, and its correction goes into the readers' brief or into a script of the backlog check. The
critic also places the story — one right solution with its context in the sources, or several by taste
— and where a look at acceptance is asked for, only the second waits for it.

**A story is planned when it is written, not when it runs.** A question the story leaves open stops
the plan stage later, at the moment nobody is there to answer it. So before a story is released, the
backlog skill goes through a fixed list of questions against the story, the project description and
the code the story touches, while the person who writes it is still there:

- Does a trigger or an outcome need a way in the system does not have yet — a page, an endpoint, a
  message — and who may use it? The question asks *whether*, never *which* one to build.
- Is the story's context on the designed map, and does it need nothing the technical decisions
  exclude — a second persistence, a client framework on server-rendered pages?
- Does the story rely on an external system neither the designed map nor the technical decisions
  carry? Then it is a question about the description first, and the system's contract belongs
  there, not in every story.
- For every input: the format, the allowed range, what happens at the boundaries. Every limit gets a
  scenario on each side: "1 to 200 characters" is 200 accepted and 201 refused, 1 accepted and an empty
  value refused. A limit whose refusal alone is written leaves its acceptance without a test.
- For every order: a scenario that changes an item in the middle, not only at the ends.
- For every default: one stated value.
- For every dependency: what the user sees when it fails, and after how long a slow answer counts
  as a failure.
- For every state a rule names: each transition, including the case where two sources of the same
  value meet.
- Which behaviour the system shows today will look different afterwards?
- Does a scenario already hold before the build? "Nothing is shown" is often true today, because
  the element does not exist yet. Such a scenario is a guarantee for the existing tests, not a
  criterion, and a gate refuses a criterion that is green before the build.
- Can a user probe or exhaust a rule by repeating it?
- Does every rule have a scenario, and does every scenario have one cause?
- Is every scenario's `When` an operation the glossary names, with its code word? A verb the glossary
  lacks is asked as its effect — what exists before the step and after it, and whose state changes
  (does the thing exist before, or does the step create it? is it gone afterwards, or kept with a
  state?) — never translated by whoever writes the code.

What the project description already answers is not asked again. What stays open becomes an `open:`
assumption, and a story whose open assumption fixes an observable result stays a draft.
