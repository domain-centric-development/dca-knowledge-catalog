---
type: Section
title: "Lessons: what repeats is counted, a person places the correction"
chapter: "Delivering a story: backlog, stages, gates"
source: guide
resource: dca-guide/process/factory.md
tags: [guide, section]
---

A round corrects one story. The same question asked in the third story, the same finding confirmed in
the third, the same correction at acceptance in the second, is no longer a story's problem: it is a gap
in what the stages read, and every later story will meet it again. A pipeline that only corrects the
story in front of it is fast and never gets better.

**Counted, never guessed.** The pipeline already records what it needs: the questions a stage asked,
the findings the judge confirmed with their class, the refusals of a gate, the corrections at
acceptance, the assumptions a person answered, the terms the glossary check flagged. A signal that
repeats in enough stories — three for a question, a finding or a refusal, two for the rest — becomes a
lesson, with the stories it was seen in and, for a finding, the last story of the same kind without it.
No model assigns a kind, a key or a place.

**A person decides where the correction goes.** A lesson offers the places a correction can hold,
the recommended one first: a statement of the project description, a line of the agent instructions,
a criterion the stories of this kind lack, a glossary entry, an architecture rule of the project's own,
a check the profile runs at the gate — or, where the method or the pipeline itself got it wrong, a text
for the people who maintain them. The place decides how strong the correction is: a rule fails the
build, a line of text only tells. The person may also answer *not now* or *never*. The pipeline writes
none of it; the skill that owns the place does.

**A place is held to its effect.** An answered lesson is not asked again — unless its signal comes
back in three more stories. Then the place did not hold, and the lesson returns with the place it was
given. *Not now* returns once the evidence has grown; *never* does not return.

### What is left lying is cleaned up

A lesson stops new findings of a class; it does not remove the old ones. Where the open findings of one class in one
bounded context reach `cleanup.after` (10 by default), the factory drafts one task under the `cleanup` epic that
closes them and names the rule the code should follow — the place the class's lesson chose, the project's
instructions where they already say it. At most `cleanup.open` (3) such drafts wait at a time, the largest class
first; a person releases one like any task. `lessons --cleanup` lists the candidates without writing. The site is
cleaned before an agent copies what lies there.

A row names where its finding was seen; the plan finds it in today's code, and one no longer there is closed with the
rest, listed as already fixed. A row whose fix would change what an actor sees stays open and becomes a story. In a
task that cleans a test class, a helper may move into the test support and a duplicate test may go, as long as every
assertion is still made.

### What the factory knows, it writes itself

The list of files a stage changed is the factory's to know: the gate after the stage writes it into the hand-over,
and the stage writes only why. A refused architecture suite names the rules its failing test cases carry — the same
`DCA-…` ids in every language's report — so a lesson forms per rule. Linters run under `lint:` as a check of their
own, named by their command, never chained into the rule suite; the build and tidy stages run it in their own gate
and correct what it finds.

### Findings that are worth a row

**One review, rule sets by id.** There is one review skill, which holds the procedure and the format, and a
perspective is a rule set: a skill whose every rule carries a stable id, written `{#<skill>/<slug>}` beside the rule.
The rule sets a story is checked against are the carriers its writing stages load — plan, test, build and tidy —
that declare rule ids, so what is checked is by construction what was written with; a rule of a skill no writing
stage carries is dropped as `not-a-stage-carrier`. The runner starts one review process per story with all of them.
A project's own skill with rule ids counts the same way once a person names it as a carrier; the setup check
proposes it and never adds it.

**The review loads each rule set's index.** A rule set reaches the reviewer as its index — the parts of a change it
applies to, then one line per rule, its id and its words — written for the story from the skill as the project
installs it; the skill itself is opened only to understand one rule. The procedure, the examples and the reasons stay
out, so the review pays for the rules alone.

**A rule a check holds is not reviewed.** The review checks only what no machine checks. Where a check holds a rule's
condition in full — a check of the story gate, or a rule of the architecture rule suite — that check is the rule's
judge: the rule is left out of the index, counted at its top, and a finding citing it is dropped as `held-by-check`.
Which check holds which rule is written down where the check lives — the gate beside its checks, the rule suite beside
its skill, each with the set and maturity of its rules — never in the rule set, which stays free of any method. A
rule of the suite counts only where the project runs it: its set selected, not switched off or only warned, an
experimental one opted in. Where the factory cannot tell, the rule stays in the review. A rule a check could hold, or
one held by a check this project does not run, stays and is marked `checkable` with how, a candidate for the next
check; a rule no check could hold needs a reader and carries no mark.

**A finding is anchored or dropped.** The review writes one block per finding: the place, the anchor — a line of
the project's instructions, `rule:<skill>/<slug>`, or `term:<word>` from the glossary —, the severity, `must-fix`
or `should-fix`, and the defect. A deterministic sift keeps only findings whose anchor resolves and whose line the
story changed, writes them into `reviews.md`, the one file tidy and the judge read, and counts the dropped ones
with their reason; a report not in the form goes back to its reviewer once.

The reviewers write only findings anchored in a rule — a line of the project's instructions, a rule of the method, a
glossary word — on the story's own lines; none is a good result, a matter of taste is no finding, and a finding the
project already holds open is referenced, not written again. Tidy marks a review finding of its change `fixed-by-tidy`
or leaves it `open` with a reason; the judge checks the fixed ones, and a claimed fix that was not made is a major.
Lessons count every row, open counts and cleanup only `open` ones; a finding made in a cleanup task feeds no lesson of
the class it cleans. An applied answer leaves a story's review standing, and the gate before a stage ignores that
stage's stale hand-over.
