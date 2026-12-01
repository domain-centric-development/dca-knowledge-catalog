---
type: Section
title: The stages and their hand-over files
chapter: "Delivering a story: backlog, stages, gates"
source: guide
resource: dca-guide/process/factory.md
tags: [guide, section]
---

One story runs through six stages. Every stage is a **closed assignment**: it reads the story and
its predecessor's file, and it writes exactly one file of its own. No stage relies on a
conversation, so a stage can run in a fresh context, in a separate process, or on another day
without changing the result.

| Stage | Reads | Writes |
|---|---|---|
| plan | the story, the project description, the story's context's glossary and the generated context map if present | `.dca-factory/runs/<story>/plan.md` |
| test | the story, `plan.md` and the files it names | `.dca-factory/runs/<story>/tests.md` — with the criterion-to-test table |
| build | the story, `plan.md`, `tests.md` and the files they name | `.dca-factory/runs/<story>/build.md` |
| tidy | the story, `plan.md`, `build.md`, the files the story changed | `.dca-factory/runs/<story>/tidy.md` |
| judge | the story, all predecessors, the story's diff, the product and the technical description | `.dca-factory/runs/<story>/judge.md` — with a verdict |
| document | the story, all predecessors, the story's diff, the project's documents | `.dca-factory/runs/<story>/document.md` |

**After the last gate, the integration.** Where the factory runs a story on its own branch, the last gate
does not deliver it: the main line is merged in, the story becomes one commit, and an integrate gate holds
that tree to the tidy gate's checks once more before the main line takes it. Where git stops on a conflict,
an integrate step resolves it in the story's worktree and writes `.dca-factory/runs/<story>/integrate.md`.
A story that resumes after waiting takes the main line in the same way before its next stage. Where such a
merge changes one of the story's own tests, the record of it failing is about the earlier version: the story
goes back to its test stage, which records the merged test as it now is, before build and tidy run again —
never as a question to a person.

**The builder stages share one context, the judge never the builder's.** By default plan, test and
build run one after another in a single context, each still writing its own file and each still gated.
After the build gate one review reads the built change in a context of its own; then tidy starts a fresh
session, told what to read — the change, the list of changed files and the review's kept findings — and fixes
the findings of its change. Resuming the builder's context for tidy re-read the whole build for a small change,
so tidy does not. Sharing the builder stages still costs less, because each stage builds on what the one before
read instead of reading it again. What it gives up is that the build stage knows how the tests were written. The gate compensates
for that: it binds the red proof to the tests as they were seen failing, and a check outside the shared
context confirms that the red proof exists and runs the build and tidy gates again. The judge starts in
a context of its own, because a review by the context that wrote the code is the self-assessment the
gates exist to replace; the document stage may follow it in that context, since it writes no code. A
project that wants one context per stage says so once, and every run starts them separately.

**A stage works from its brief, and its file says which.** What a stage is told is not a prompt somebody
wrote once and tuned since. Every instruction is a rule of its own, with an id, the stages and the kinds of
story it holds for and its words; a frame per stage places the rules among the text around them — the file's
form, the examples — and one frame holds what every stage is told. For one story and one stage, the factory
puts these together into the stage's brief: the rules that hold for that story's kind and no others, the gate
rules the stage will be measured by, the skills it loads for its craft. The same story and stage give the same
brief, so a run can be repeated and two runs compared. The stage's file begins with the brief's digest, and the
gate after the stage refuses a file that names another brief or none: what a stage was told and what it did are
then one record, not two that may differ. What a stage hears and what its gate checks stand in one rulebook,
side by side, so where the two say different things, it shows.

**A running stage can be followed.** Every stage writes its tool's output as it happens, one event per
line, so a person sees which files a stage reads and writes and which commands it runs while it runs —
not only the hand-over file at its end. A stage runs without a person to grant a permission: a command its
allow-list does not cover is refused, and the stage spends a turn on another way. Those refusals are
counted per stage, so a stage that keeps reaching past its allow-list shows, and its prompt is the place to fix.

**What a story changed is recorded, not reconstructed.** Around every stage the pipeline records
which files changed, and after it the whole story's diff. The diff is taken against a snapshot of the
working tree at the story's first stage, so a repository without a single commit gets one too.
Every hand-over names its files: what the plan expects to change and what a later stage should read,
the tests written, and the files build and tidy touched, which a gate checks against what actually
changed. The next stage opens those files first. A stage that has to rebuild the diff itself
explores the repository, and that exploration is paid again on every turn of the stage.

The **plan** names the elements that change — aggregates, value objects, use cases with their ports,
adapters — in the project's own vocabulary, and gives every criterion its test level from what the
project can run *today*: the one scenario the story marks as its **happy path** end to end, every other
scenario integrated — a business outcome through the use case's input port, a text or status only an
incoming adapter produces through that adapter against a stubbed port — `browser-only` with a reason where
only a browser observes the outcome ([Test Levels](/guide/testing-levels.md)). It names the invariants of
every domain type it changes, the guards included, or says why a type has none. It backs every statement
about the code with a file and a line. It writes no code.

The **test** stage writes one test per acceptance criterion at the level the plan gave it — an external
system stubbed at the protocol, never mocked at the port — plus a unit test for every invariant the plan
names, and records the mapping:

```markdown
| criterion | test |
| --- | --- |
| shows-empty-state | com.example.reporting.MonthlyReportPageTest#showsEmptyState |
```

Four habits make such a test prove what it names, and the reviews of many runs found each missing again and
again. A test starts from a state it sets itself — the suite empties what its tests write before each one, or
"the list is empty" can never be the start. It asserts the element it is about, never the page's whole text,
where "disabled" is true as soon as anything is. And a criterion's test above the unit level runs through the
real use case: a test that replaces the input port it is about proves the replacement. The last one a check
can count, and does — only a test of an adapter's translation stubs the port, by design. And every assertion
could fail: with the behaviour absent, it turns red. An assertion on a mechanism the code does not use, a count of
something nothing writes, an absence that held before the story began — each is green whatever the code does, and
a judge that reads it as proof passes a criterion nobody tested.

An invariant's unit test has to show that it guards its rule, too. Where the rule is new, its test is red
before the build, and that run is the proof. Where the rule exists already, its test is green from the start and
proves nothing by being green: the stage writes a **break** beside it — the smallest change to the production code
that turns exactly that test red — and the gate applies every break to one scratch copy of the project, running
only the test it is for. A test that stays green under its break does not guard the rule it names, and the gate
refuses it.

It adds only the stubs the test sources need to compile, and a stub **refuses to answer** — it
throws rather than returning a value, even an empty one. A stub that returns the answer a criterion
expects makes the test green before any code exists, and a green test at this point proves nothing.

The **build** stage makes those tests pass with the smallest change that works, following the plan's
change list. An element the plan did not name is a sign the plan was wrong: it is noted, not quietly
added — a guard in a domain type the plan did not name as an invariant included, since no test asked for it.
It never changes a test to make it pass.

The **tidy** stage is the refactor half of red–green–refactor, which the build stage deliberately
leaves undone. It works only inside the story's footprint, changes no test and changes no behaviour.
A tidy stage that changes nothing and says why is finished, not skipped.

The **judge** stage decides whether the story goes on, and returns one of three verdicts (below). It does
not review the change a second time: the one review before tidy checked it against the rule sets — by default
Domain-Driven Design (the model and its language), hexagonal architecture (the boundaries and the direction of
the dependencies) and clean code (the craft), the outside view that names no method. A project adds further rule
sets, the most common one being the conformance to its own architecture — for a domain-centric one, its
conventions, building blocks and rules. The judge checks every finding tidy marks fixed against the code and
confirms the open ones, each with its anchor behind it.

The **document** stage brings the glossary, the context map and the project's reader documentation
in line with what the story changed, and it carries the same duty of proof as the code: every path,
file, class and command it names must exist, checked rather than remembered, and written as it
resolves from the project root.
