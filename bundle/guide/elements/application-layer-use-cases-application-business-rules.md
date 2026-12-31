---
type: Section
title: "Application Layer (Use Cases / Application Business Rules)"
chapter: Elements
source: guide
resource: dca-guide/architecture/elements.md
tags: [guide, section]
---

### Use Case Pattern with Input Ports

The application layer organizes business operations using a structured **Use Case pattern** where each use case is isolated in its own folder with dedicated Input/Output models:

**Pattern Structure:**
- **Use Case** - Implements business operation (orchestrates domain objects)
- **Input Port** - Interface defining use case contract (`extends UseCase<INPUT, OUTPUT>`)
- **Command/Query** - Input model (Command for writes, Query for reads)
- **Result** - Output model (standardized return type); where the context returns its refusals, sealed, with a success case and one case per expected refusal, when the operation can be refused
- **Use-Case Exception** - A failure a use case throws (`UseCaseException`, under `InputPortException`): an expected refusal where the context throws its refusals
- **Output-Port Exception** - A failure an output port's contract declares (`OutputPortException`), thrown by its adapter and caught by the use case — an expected conflict the store sees, or a foreign system or a neighbouring context behind the port that refused or did not answer, whatever the transport; never a failure of the context's own store or broker
- **Output Port** - Interface for a capability the application needs but does not own (repositories, other contexts, external systems, publishers, the caller's identity)

**Organization:**
```text
application/
├── {usecasename}/          # e.g., createorder, findorder, cancelorder (lowercase)
│   ├── *InputPort.java     # Interface: public interface CreateOrderInputPort extends UseCase<CreateOrderCommand, CreateOrderResult>
│   ├── *UseCase.java       # Implementation: @Service public class CreateOrderUseCase implements CreateOrderInputPort
│   ├── *Command.java       # Input model (for write operations)
│   │   OR *Query.java      # Input model (for read operations)
│   └── *Result.java      # Output model
└── shared/                 # Shared output ports
    └── *Repository.java    # Repository interfaces, DomainEventPublisher, etc.
```

> **Note:** Use case folder names are **lowercase** (e.g., `createorder`, `additemtocart`, `getproductbyid`), while the files inside use **PascalCase** (e.g., `CreateOrderInputPort.java`, `CreateOrderUseCase.java`).

**Benefits:**
- ✅ **Single Responsibility** - One use case class per business operation
- ✅ **Explicit Contracts** - Clear input/output via InputPort interface
- ✅ **Self-Contained** - All related files grouped together
- ✅ **Interface Segregation** - Adapters inject only the specific ports they need
- ✅ **Better Hexagonal Alignment** - Input Ports define the application's external API

**Example:**
```java
// Input Port Interface (defines contract)
public interface CreateOrderInputPort extends UseCase<CreateOrderCommand, CreateOrderResult> {
    CreateOrderResult execute(CreateOrderCommand command);
}

// Use Case Implementation (orchestrates domain)
@Service
public class CreateOrderUseCase implements CreateOrderInputPort {

    private final OrderRepository orderRepository;  // Output Port
    private final DomainEventPublisher eventPublisher;  // Output Port

    @Override
    public CreateOrderResult execute(CreateOrderCommand command) {
        // 1. Convert DTO to domain
        Order order = Order.create(command.customerId(), command.items());

        // 2. Business logic (in domain)
        order.validate();

        // 3. Persist via output port
        orderRepository.save(order);

        // 4. Publish events via output port
        eventPublisher.publish(order.getDomainEvents());

        // 5. Convert domain to DTO
        return CreateOrderResult.from(order);
    }
}

// Input Model (Command)
public record CreateOrderCommand(CustomerId customerId, List<OrderItemDto> items) {}

// Output Model (Result)
public record CreateOrderResult(OrderId orderId, Money total, OrderStatus status) {
    public static CreateOrderResult from(Order order) {
        return new CreateOrderResult(order.getId(), order.getTotal(), order.getStatus());
    }
}
```

### What is a port, and what is not

An **input port** is what the application offers to its drivers: one interface per use case, called
by an incoming adapter. An **output port** is a capability the application needs but does not own:
persistence, another bounded context, an external system, messaging, the identity of the caller. The
application declares it in its own language; an adapter fulfils it, whether that adapter talks to a
database, a broker, a sibling module or a `HashMap`. What makes it a port is responsibility and
dependency direction, not distance: an in-memory adapter in the same process fulfils an output port
as well as a remote one. Both port kinds are declared in the application layer. A use case calls
output ports; an incoming adapter may use one port too — the identity port, which translates request
context into the project's language before the caller becomes a field of the Command or Query.

**This is narrower than Cockburn's.** In *Hexagonal Architecture Explained* (Cockburn & Garrido de
Paz, 2024) a port is a conversation the application has with the outside — an application may have
very few, and a single driving port can carry every use case. DCA cuts one input port per use case
instead, so that the application's offer is readable from the type list and a use case's contract
has a name the ubiquitous language can hold. What DCA keeps is the part that carries the pattern:
the direction of dependency, the adapter as the replaceable side, and the port owned by the
application rather than by the technology. The cost is more interfaces; the gain is that
`DCA-USE-017` can check that a class exposes nothing beyond its port, which a god-port makes
meaningless.

Not everything a use case calls is a port, and not every interface an adapter implements is one:

- **Execution semantics** are not a port. A transaction boundary defines how several port calls run
  together; it is no capability the application lacks, it is how the application runs.
  `TransactionBoundary` lives in the building blocks' `application` package and does not extend
  `OutputPort`.
- **Adapter-internal mechanics** are not a port. Cookies, tokens, sessions and response headers
  belong to the incoming adapter that owns the protocol. An interface for them may exist, but it
  lives in the adapter package and carries no `OutputPort` marker.
- **An inbound question dressed as an output port** is not one. When a filter or adapter asks its own
  bounded context whether an account exists or an order is open, the call points inward: that is a
  query use case or the context's published API.

The test in one sentence: *does the application need this capability without owning it, and does
the dependency point from the adapter to the port?* If not, drop the `OutputPort` marker and put
the type where its caller lives.

**An output port carries the model, not the medium.** Where the port is cut decides who does the
translation. A port that returns "the files, read as they are" — paths with their text, failing with
the platform's I/O error — leaves the adapter nothing but the reading; the format's grammar moves to
the caller, and the caller is the domain. The aggregate then holds the file's text and parses it,
and every change of the format reaches the model. A port that returns the aggregate puts the
grammar where the medium is: the adapter reads the file, parses it and hands back the aggregate or
its values; its own failure becomes the port's declared failure. The same holds for a stream, a
socket or a response body. `DCA-HEX-023` (experimental) checks the signature: no file, path,
stream, socket or I/O failure in a port's parameters, return types or declared failures.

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

### Application Layer Components

- **Use Case / Application Service** - Orchestrates business operations
- **Input Port** - Interface defining use case entry point
- **Output Port** - Interface for a capability the application needs but does not own
- **Command** - Request to change state
- **Query** - Request to retrieve data
- **Input Data / DTO** - Data structure for use case input
- **Output Data / DTO** - Data structure for use case output
- **Repository Interface** - Aggregate persistence abstraction
- **Domain Event Publisher Interface** - Event dispatching abstraction

## Related mentions (heuristic)

- [InputPortException](/marker/application/inputportexception.md)
- [OutputPortException](/marker/application/outputportexception.md)
- [TransactionBoundary](/marker/application/transactionboundary.md)
- [UseCaseException](/marker/application/usecaseexception.md)
- [InputPort](/marker/port-in/inputport.md)
- [UseCase<INPUT, OUTPUT>](/marker/port-in/usecase.md)
- [DomainEventPublisher](/marker/port-out/domaineventpublisher.md)
- [OutputPort](/marker/port-out/outputport.md)
- [Repository<T, ID>](/marker/port-out/repository.md)
- [AggregateRoot<T, ID>](/marker/tactical/aggregateroot.md)

## Evidence slices

- [Use Case Pattern with Input Ports](/evidence/guide/elements/application-layer-use-cases-application-business-rules/use-case-pattern-with-input-ports.md)
- [What is a port, and what is not](/evidence/guide/elements/application-layer-use-cases-application-business-rules/what-is-a-port-and-what-is-not.md)
- [Shaping the Result](/evidence/guide/elements/application-layer-use-cases-application-business-rules/shaping-the-result.md)
- [Application Layer Components](/evidence/guide/elements/application-layer-use-cases-application-business-rules/application-layer-components.md)
