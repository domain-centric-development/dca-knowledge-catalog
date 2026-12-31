---
type: Reference
title: "Application Layer (Use Cases / Application Business Rules) — Shaping the Result"
tags: [reference]
evidence_for: "/guide/elements/application-layer-use-cases-application-business-rules.md#shaping-the-result"
---

[Full node and context](/guide/elements/application-layer-use-cases-application-business-rules.md#shaping-the-result). This is an evidence excerpt; retain the parent selection and caveats.

### Shaping the Result

The rules above fix the *edges* of a result: its name and place (`*Result`, in the use-case package), its
immutability, and that response DTOs and view models belong to the adapter. The *middle* — what a result may
carry, who assembles it and how big it should be — follows seven sentences.

1. **A result carries values, never identities.** Allowed: primitives, nested records, value objects
   (shared kernel included — `Money`, `ProductId`), enriched domain models and read models (`Value` records
   from `domain/model` and `domain/readmodel`). Forbidden: anything assignable to `AggregateRoot` or `Entity`.
   Identity and behaviour stay behind the port; the adapter gets an answer, not a handle on the model.
   Enforced transitively — through nested records, part records and generic arguments (`List<T>`,
   `Optional<T>`, `Map<K,V>`) — by `DCA-USE-015`.
2. **Command results are small.** A command returns ids, status or outcome, and what the caller needs for its
   next step — not the view. The view comes from a query use case or a read model. Returning a whole read model
   from a command is the documented exception (it saves a remote caller a round trip), and then it returns the
   read-model `Value`, never a parade of primitives.
3. **Part records are named by content; `*Result` is the top level only.** `CartItemSummary`, `LineItemData`,
   `ProfileView` — nested in the result they belong to. A part shared by several use cases moves to
   `application/shared`; there is no feature-level `shared`.
4. **The application layer assembles the result — in order of effort.** (a) A static factory `from(...)` on the
   result, parts as records with their own `from`. (b) A projection that needs several ports is orchestration
   and lives in the use-case body. (c) When it grows or several use cases need it, a dedicated **`*Assembler`**
   in the use-case folder or `application/shared`. Never `*Mapper`, `*Converter` (`DCA-NAM-008`), never
   `Helper`.
5. **Large aggregates hand out a snapshot, not a getter parade.** A `Value` record in `domain/readmodel`, built
   by `Snapshot.from(aggregate)` — a value like any other (`DCA-TAC-008`…`DCA-TAC-012`). The snapshot *is* the result field; the use case does not
   flatten it a second time.
6. **The active-domain restriction is asymmetric.** An incoming adapter may read the domain values and read
   models a `Result` delivers and format them for HTTP, HTML, MCP or another transport. It must not inject or
   invoke a domain service (`DCA-HEX-012`), construct aggregates, entities or domain values, or execute domain
   behaviour: it translates external input into a `Command`/`Query` and calls an input port. Outgoing adapters
   are different: a repository or persistence adapter necessarily maps, constructs and reconstitutes domain
   objects while implementing an output port. That mapping may restore state; it must not make new business
   decisions, and it calls no domain service (`DCA-ADV-021`).
7. **One model for every adapter.** Vernon's Domain Payload Object (handing whole aggregates to the UI) and the
   Mediator/double-dispatch rendering are not taken, also for in-process UIs — see
   [Deviations from the literature](/guide/readme/deviations-from-the-literature.md).

In a context that returns its refusals, an operation that can be refused returns a sealed result: a success case
named for what happened and one case per expected refusal. The sentences above hold for every case of it. A context
that throws its refusals keeps a plain result and raises a use-case exception instead. In either context, an
operation that ends in several successes — `Sent` or `AlreadySent` — may seal its result for those alone; none of
its cases is a refusal, and none carries the marker. The choice and what each form
costs are in [An expected refusal, thrown or returned](/guide/rules/error-handling-rules.md).

**Snapshot as the result field:**
```java
// domain/readmodel — a Value built from the aggregate, no identity of its own
public record CheckoutCartSnapshot(
        CheckoutSessionId sessionId, CheckoutStep step, CheckoutSessionStatus status,
        List<LineItemSnapshot> lineItems, Money subtotal, @Nullable CheckoutTotals totals,
        @Nullable BuyerInfo buyerInfo, @Nullable DeliveryAddress deliveryAddress)
        implements Value {
    public static CheckoutCartSnapshot from(CheckoutSession session) { /* copies state, no behaviour */ }
}

// application — the query result wraps the snapshot; nothing is flattened again
public record GetCheckoutSessionResult(boolean found, @Nullable CheckoutCartSnapshot session) {
    public static GetCheckoutSessionResult found(CheckoutCartSnapshot session) {
        return new GetCheckoutSessionResult(true, session);
    }
}
```

**Command vs. query sizing:**
```java
// Command: what the caller needs next — the next page asks the query
public record SubmitDeliveryResult(String sessionId, String currentStep, String status) {
    public static SubmitDeliveryResult from(CheckoutSession session) {
        return new SubmitDeliveryResult(
                session.id().value().toString(), session.currentStep().name(), session.status().name());
    }
}

// Query: the read model the page renders
public record GetCheckoutSessionResult(boolean found, @Nullable CheckoutCartSnapshot session) { ... }
```

What an incoming adapter may do with a delivered value or read model: call its **own, parameterless queries**
— `lineTotal()`, `priceDifference()`, `isValidForCheckout()` on an enriched cart are derivations of the
value's own state, and a read model that could not answer them would be no read model. What it must not do:
obtain or invoke a domain service, construct aggregates, entities or domain values, combine values from
several sources into a new business fact, or trigger behaviour with side effects. When a page needs a fact the
read model does not know — the tax contained in a subtotal, whether a checkout step may be opened — that fact
is computed in the use case and delivered in the result. A decision the domain makes about one aggregate for one
input is asked through the query of that aggregate: the input is a field of that query, the use case invokes the
domain service, and the result delivers the decision. A finder that only locates the aggregate — the active one,
the caller's — answers *which*, not *whether*, and a use case of its own for the decision splits one question in
two. The result is too poor when an adapter has to import
a domain service to render: a page controller that has to decide whether a checkout step may be opened asks
the query for that decision (the use case invokes the domain service and delivers a `StepAccess` value) and
maps the answer to a route.
