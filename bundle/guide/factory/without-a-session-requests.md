---
type: Section
title: "Without a session: requests"
chapter: "Delivering a story: backlog, stages, gates"
source: guide
resource: dca-guide/process/factory.md
tags: [guide, section]
---

A person acts on the factory in one of two ways. In a session they talk to an agent, which runs the skill at once
and asks back in the chat. Without one — from a browser, a terminal, a tool that has no view of its own — they
write a **request**: one file that says what they want, checked when it is written, and worked by the factory at
once. The factory then is a process of its own: a page on the same machine shows its views, turns every press into
a request and keeps the factory working them while it is open — a story that runs never holds a request up, and a
story asked to run now takes the next free place before the backlog. Working the backlog off on its own is
separate, and stopping is a verb, never a signal. `up` turns it on. `drain` turns it off and keeps the factory
up: it takes no new story, and the stories that run finish. `drain --down` then ends the factory once the last of
them is done. `down` ends it after its running stage. Each verb writes one record the factory reads between stages,
between stories and while it waits, so the same word stops it on every system; the page's stop button is `drain`.

The page opens on where the factory stands: the cycle's four steps side by side, each with its count, the one item
that matters most there and the one thing to do about it — which item, the factory decides. Under them sits the
wish, and under the wish what became of each: written, asking back, failed, or the draft it became — a story, a
task, a finding settled —, until that draft is released.

A wish through the page is one thread, as it is one conversation in a session. Each wish opens a place of its own
under the backlog: the person's words and the files beside them, the draft as it was written, what each fresh reader
did with it — the comprehension reader's paraphrase, the critic's and the scout's rows, each corrected from a source
or asked —, the questions they left, answered right there, the second reading, and the release. Beside the thread
stands the draft as it is now. A wish's questions are answered in its thread, not under decide; decide keeps what a
run asks and what waits for a look. Every step, its words and its order come from the factory's view of the wish
(`factory.sh requests --wish <id>`), read from the request, the draft, the readers' record beside it and the decision
records that name the request — so the page and any other view show the same thread.

| | In a session | Through a request |
|---|---|---|
| who acts | the session's agent, in the chat | the factory, headless, with the tool the project names |
| when | at once | at once, beside any story that runs |
| asking back | in the chat | as a decision record |
| needs | an open session | the page open, or the backlog on (`up`) |

A request runs the skill a session would run, with the same words: a wish, a release, an answer, an acceptance, a
correction, a change to the description, a discovery. What the session gets from the person — the confirmation of
what they asked for — the request carries by being written; nothing is asked again. What the session would ask
and the files do not settle is not guessed: the skill writes it as a decision record, beside the story it
concerns or, where there is no story yet, as a record of the project's own, and ends. The request waits until a
person answers the record — on the page or in any session — and then runs again with the answer.

Three rules keep this deterministic. A request is checked when it is written and again when it is worked — an
answer to a record that has one, an option the record does not offer, a story that does not exist are refused with
the reason. The factory works requests in the order they were written, and never one about a story while that
story's stage runs. And what a request wrote is committed on its own, only the backlog and the description it
changed; a file a person had changed before stays as it was. The page decides nothing: which request a press
writes stands in the factory's own views, beside the session command the same press sends from a view in a
session. It is bound to the machine it runs on and opened with a token of its start, so no other web page can read
the factory or write to it.
