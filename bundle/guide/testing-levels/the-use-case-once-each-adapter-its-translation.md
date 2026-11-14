---
type: Section
title: "The use case once, each adapter its translation"
chapter: Test Levels in Domain-Centric Architecture
source: guide
resource: dca-guide/topics/testing-levels.md
tags: [guide, section]
---

**Rule: a use case is tested once, through its input port. An incoming adapter is tested for its translation.**

A use case is often called from more than one place: a page, an API, a message consumer, a tool an agent calls.
A scenario tested through each of them tests the same use case once per adapter — the same outcome, the same
persistence, the same stubs — and every one of those tests breaks when the use case changes. So the level has two
shapes:

- **The port test** runs the use case through its input port in the wired application: real outgoing adapters,
  persistence as the project runs it in tests, an external system stubbed at the protocol. It asserts the
  scenario's business outcome — what is stored, refused, published, returned. It is the test of the use case,
  whichever adapter calls it.
- **The adapter test** runs one incoming adapter against a stubbed input port: the request it turns into a
  command, and the page, status or payload it makes of the result and of each refusal. It asserts what only the
  adapter produces — a text on the page, a status code, a redirect, a message's payload. Where the framework
  offers a slice for the adapter alone (a web slice in Spring, a test host in ASP.NET Core), it runs in that.

A scenario's test is the one whose shape observes its `Then`: a business outcome goes to the port test, a text or
status only the page or the API shows goes to that adapter's test, with the stubbed port answering the outcome.
The happy path's end-to-end test is what proves the two fit together.

**Rule: a scenario gets an adapter test only where the adapter itself produces what its `Then` says.** A quoted
text, a status, a redirect, a mark on the page — these exist only in the adapter, and only an adapter test
observes them below the browser. A value the use case computes — a trimmed title, a count, a sorted list — is
proven by the port test; the page merely shows it. An adapter test for such a value has nothing left to prove: its
stub returns the computed value, so the test either repeats the port test's claim without proving it, or claims a
computation it never ran, whatever its name. Such a scenario gets the port test alone.

A refusal the page shows needs both: the port test proves the use case refuses, and with which refusal; the adapter
test proves the text, its stub answering with that same refusal. Where the context returns its refusals, the port
test asserts the case the use case returns, with its values, and the adapter's stub returns the case, never throws
it. The two tests meet at the result type, and the compiler holds the seam: a renamed case, or a new one, breaks the
adapter's switch before any test runs. Where the context throws its refusals, the failure type is the seam: the stub
throws the very type the port test asserts — never a parent, never a generic one — so a use case that starts to
throw another turns the port test red instead of leaving the page answering a refusal that no longer comes.

Stubbing the input port in an adapter test is not the mistake the next section warns about: there the adapter
under test is replaced by a stub of its own port; here the adapter is the unit under test, and the use case behind
the port has a test of its own.

The outgoing side has no second shape, because the reason for it is missing: an output port usually has one adapter
in production, so the port test that runs it proves the use case and that adapter's translation in one pass. A
mocked output port would prove the mock, and the adapter would need a test of its own anyway. Where a port does have
several adapters — two payment providers, a cache in front of a store — the port test runs one, and every adapter
gets a **contract test**: one test of what the port promises, run against each adapter.
