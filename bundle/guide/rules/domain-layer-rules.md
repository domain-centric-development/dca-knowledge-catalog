---
type: Section
title: DOMAIN LAYER RULES
chapter: Rules
source: guide
resource: dca-guide/architecture/rules.md
tags: [guide, section]
---

### Entity Rules
- Entity has unique identity
- Identity remains constant throughout lifecycle
- Entities compared by identity only
- Entity can change attributes while keeping identity
- Entity equality based on ID only
- Entity validates its own invariants

### Value Object Rules
- Value Objects are immutable
- Value Objects have no identity
- Value Objects compared by all attributes
- Replace entire Value Object instead of modifying
- Value Objects can be shared freely
- Value Objects validate themselves; state the numeric range and rounding of every monetary value object. Reconstitution, deserialisation and default struct construction must not bypass invalid-state checks.
- **A rule is checked once — in the value object.** A value object built from input refuses everything its rule
  refuses, null included, with the rule's named failure. The incoming adapter hands it the raw value and does not
  check the rule again: no annotation that repeats it, no default that turns an absent value into an empty one.
  A second copy at the edge drifts from the first, and when the rule changes — null becomes valid, the limit grows —
  two places change instead of one. Bean Validation or DataAnnotations belong only where no value object carries the
  rule
- Side-effect-free methods only
- A value from a fixed set — a role, a status, a kind — is a type whose instances are the set. An enum when the
  members are names and nothing more; a value object with one instance per member as soon as a member carries data
  of its own — a code, a label, a rule — so the type reads the same in every language. A string compared against a
  literal in several places is a typo the compiler cannot see, and a class of string constants still lets every
  other string through
- A value object's operations take and return its own kind: a quantity is reduced by a quantity, an amount added
  to an amount. A bare number crossing the method leaves the check of its unit to every caller
- One factory per origin. A value built from input and a value rebuilt from storage are two origins with
  different checks — validated and derived on the way in, taken as given on the way back — and each has its own
  named factory (`fromInput(...)`, `fromStored(...)`). A neutral `of(...)` beside them leaves the caller to guess
  which checks run. A value with one origin keeps its one factory
- **A string, a number or a moment that means something is a value object.** A postal code, a quantity, an
  opening date each carry rules of their own — a format, a range, a meaning — and held as a bare `String`, `int` or
  `Instant` those rules are repeated at every use, or missing. A value of several components holds values too: an
  address holds a `Street`, a `PostalCode` and a `City`, not three strings. Only a wrapper — a value of exactly one
  component — holds the primitive it wraps. An identifier is a typed id, never a bare `UUID`: the type says whose it
  is. What a building block prescribes keeps its type: a domain event's `occurredOn()` and `eventId()` describe the
  event, not the domain, and carry no rules of their own — a business moment such as an opening date or a date of
  birth does, and is a value (`DCA-TAC-025`, experimental)
- **A single yes/no fact is a `boolean` field; a `boolean` parameter is a flag argument.** The aggregate keeps the
  fact to itself, is told to change it and answers when asked:

  ```java
  private boolean completed;

  public void complete() { this.completed = true; }

  public boolean isCompleted() { return completed; }
  ```

  `setCompleted(true)` would let the caller set the state instead of triggering the behaviour, so no domain method
  takes a `boolean`, and nothing outside sets the field. The one exception is the factory that rebuilds a stored
  aggregate — `reconstitute(...)`, or `restore(...)`: it hands the stored fact back to the type that holds it and
  triggers nothing, so it takes the `boolean` as it was stored. The rule recognises that factory by its name; a
  project that names it otherwise configures its own. A `boolean` returned is a question to the object and fine,
  though an aggregate is told what to do rather than asked and then decided about from outside. Three or more
  states, or transitions with rules of their own, are an enum or a value. Facts that hold independently — completed,
  archived, deleted — are separate fields, never one status. A project's glossary may decide otherwise; then the
  glossary applies (`DCA-TAC-025`)

### Aggregate Rules
- Access external objects only through Aggregate Root
- Aggregate Root is an Entity
- Aggregate defines transactional boundary
- Aggregate maintains invariants at all times
- Small aggregates preferred
- Reference other aggregates by ID only, not object reference
- One transaction modifies one aggregate only
- Eventual consistency between aggregates
- Delete aggregate deletes all contained entities
- Never inject repositories or remote services into aggregates, and never hold a domain gateway there — a gateway reaches the aggregate only as a parameter of the method that needs it. Use cases retrieve facts; domain services calculate over supplied snapshots. A callback parameter does not make external-data responsibility belong on the aggregate.
- Every change of state is a method of the root, named after what it means (`complete()`, `reopen()`). No adapter
  writes a lifecycle field — a status, a delivered flag, an applied mark — straight into storage: such a change has no
  guard and raises no event, and the state now has two ways in. The repository's adapter writes only what the
  aggregate holds. A store whose port takes a status to set is the same lifecycle without its aggregate
- A decision asks the aggregate. A copy of its state — a read model, a list of accepted words, a prefix check on a
  stored field — answers for display only and never decides: it decides the same thing a second time and drifts
  from the aggregate the first time a rule changes
- Two factories, two purposes: `create(...)` enforces creation invariants and registers the creation event; `reconstitute(...)` rebuilds a stored aggregate from persisted state and registers nothing. Persistence adapters use only the latter — rebuilding through `create` publishes a phantom creation on the next save
- Domain events leave the aggregate through one call, `DomainEventPublisher.publishAndClearEvents(aggregate)`, after the save: dispatch everything, clear only when every listener returned. Iterating `domainEvents()` and calling `publish` per event is not the sanctioned form
- Protect against lost updates with optimistic concurrency: version field on the root, incremented per state change; persistence rejects saves with a stale expected version. The refusal is a conflict of the repository's save, not a failure of the domain: nothing was written, the caller loads the aggregate again and decides (in Rust a `PortError` of the kind `Conflict`)

### Domain Service Rules
- Domain Service is stateless
- Use when operation doesn't belong to Entity or Value Object
- Use when operation involves multiple domain objects
- Domain Service operates in domain language
- Domain Service is part of domain layer
- No dependencies on application or outer layers
- **A domain service is used by the application and by other domain services only.** The use case calls it
  and carries its outcome in the result. An aggregate, an entity or a value does not call it, nor does a read
  model, an adapter of either direction or the composition root — the composition root only constructs it and
  hands it to a use case. A read model computes on query through the aggregate and its values, never through a
  domain service: a decision belongs to the aggregate, or to the use case that asks the service
  (`DCA-ADV-021`, experimental; `DCA-ADV-019` holds the model's part of it, `DCA-HEX-012` the incoming
  adapter's)

### Domain Gateway Rules
- **Facts come as parameters by default.** The use case reads the facts through output ports and passes them as
  parameters to the domain service or the model; the domain stays free of any access to the outside
- **A domain gateway is the exception, for one of two named reasons:** the facts are too many to load up front, or
  which facts are needed is known only during the computation. Then the domain service receives a read-only gateway
  and fetches only what it needs. Record which of the two reasons applies
- A domain gateway is an interface in the domain layer, implemented by an outgoing adapter, and **not an output
  port**. Its adapter may use output ports to read — a repository, a neighbour context's `api/`. It is the read-only
  alternative to putting a repository into the domain: it never writes to the outside, so no write happens in the
  domain unnoticed
- **Who holds it.** A use case or a domain service may receive a gateway by constructor injection — both are stateless
  singletons, wired by the container or the composition root
- **The model receives a domain gateway only as a parameter.** A domain service or the use case calls the gateway,
  or passes it to the model method that needs it — `Account.register(..., hasher)`. An aggregate, an entity, a value,
  a factory or a specification never holds one in a field, never looks one up from a registry and never builds an
  implementation: the dependency stays in the signature, and the model keeps no reference to the outside between
  two calls. A registry the model asks for its services is the service-locator form DCA leaves out (`DCA-TAC-027`,
  experimental)

### Domain Model Cut Rules
- The domain model is cut into one package per aggregate, always: `model/<aggregate>/` holds the root, its entities,
  the values only it uses, its factories, its domain events, the specifications over it and its domain exceptions; a
  value or exception two or more aggregates use lives in `model/` itself; a
  value cluster no aggregate owns is a concept module `model/<concept>/`, named in the ubiquitous language. Whether a
  cluster is an aggregate is decided by the four criteria of an aggregate — identity, lifecycle by commands,
  invariants of the whole, its own transaction — asked of the concept, not of what the code does today — before it is
  filed as a concept module
- **Every aggregate root lives in a package of its own below the model package** — never two roots in one package,
  never a root directly in the model package (`DCA-TAC-028`, experimental)
- **An entity lives in the package of its aggregate root** — the root whose state holds it, directly or through other
  entities; an entity two aggregates hold is reported, an entity no root holds sits in an aggregate package
  (`DCA-TAC-029`, experimental)
- **One aggregate package does not use another.** The other aggregate is referenced by its identity, and an identity
  or value two aggregates need lives in the model package. Domain services, read models, the application and the
  adapters may use any aggregate package (`DCA-TAC-030`, experimental). It is the package-level
  complement of `DCA-TAC-003`/`007`/`008`, which forbid holding another aggregate in a field
- **The model package depends on no sub-package of it** — shared types never point down (`DCA-TAC-031`, experimental)
- **A domain event lives in the package of the aggregate that raises it** — the aggregate package whose types
  construct it; an event two aggregates raise is reported; one only a domain service builds is left to review
  (`DCA-TAC-032`, experimental)
- **A specification over one aggregate lives in that aggregate's package** — the aggregate its methods take or its
  supertype names; one over two aggregates is a domain service (`DCA-TAC-033`, experimental)
- **A factory of an aggregate lives in that aggregate's package** — the aggregate its methods return; one that builds
  from several aggregates is a domain service (`DCA-TAC-034`, experimental)

### Domain Event Rules (Internal to Bounded Context)
- Domain Events are immutable
- Domain Events use past tense naming (e.g., OrderCreated, not CreateOrder)
- A domain event's name is the term plus the past participle of the operation's code word in the
  glossary: the operation *place* on an order gives `OrderPlaced`, never `OrderSubmitted` beside it
- Domain Events represent something that happened in the domain
- Domain Events are part of the domain model: they live in the package of the aggregate that raises them,
  `{context}/domain/model/<aggregate>/` — there is no separate domain `event/` package (`DCA-TAC-032`,
  experimental). `DCA-ADV-002` requires only the domain layer
- Domain Events enable eventual consistency within bounded context
- Domain Events emitted by aggregates during state changes
- Domain Events published by use cases via DomainEventPublisher (Output Port)
- Domain Events handled asynchronously when crossing aggregates: a listener that drives an input port is a
  transactional listener — after the commit, in its own transaction, from a durably captured publication
  ([Reacting to an event](/guide/integration-patterns/reacting-to-an-event.md))
- A synchronous listener runs in the publishing transaction and calls output ports only (the translator,
  a metrics port)
- A stored domain event is read by the next deployment: tolerant reading, two-step renames, no version number
- Domain Events must not contain behavior, only data
- Domain Events belong to the domain layer, not adapters

### Integration Event Rules (Cross-Bounded Context)
- Integration Events are DTOs representing domain events for external systems
- Integration Events defined in `{context}/events/` package
- Integration Events use past tense + "Event" suffix (e.g., OrderCreatedEvent)
- Integration Events must be serializable (JSON, Protobuf, Avro)
- Integration Events include: event ID, timestamp, correlation ID; the schema version and
  stable logical name are a **class property** via `@IntegrationEventType(name, version)` —
  never a `version` data field on the instance
- Integration Events created by Event Mappers in outgoing adapters
- Domain events never cross bounded context boundaries directly
- Event Mapper converts domain event → integration event DTO
- Integration Events must be backward compatible (add fields, don't remove)
- Integration Events contain only primitives and value types, no domain objects

**Integration Event Payload Styles** — choose per event type:

| Style | Payload | When |
|---|---|---|
| **Notification** | IDs only — consumer queries back via Open Host Service | Sensitive or large data; query-back doubles as authorization gate |
| **Event-Carried State Transfer** | Relevant state snapshot | Consumer maintains a local cache/replica, avoids chatty query-backs |
| **Domain Fact** | The business fact and its data | Consumer reacts to what happened, no replica needed |

Invariant in all styles: flat, serializable, versioned — never aggregate references.

**Decision Tree: Domain Event or Integration Event?**
```mermaid
flowchart TD
    START(["Something happened in the domain"]) --> DE["Register a <b>domain event</b> on the aggregate<br>— always, and always first"]
    DE --> Q{"Does the fact have to leave<br>the bounded context?"}
    Q -- no --> DONE["Done. The event stays internal."]
    Q -- yes --> IE["Add an <b>integration event</b>:<br>the contract other contexts consume"]
    IE --> TR["An outgoing adapter translates<br>domain event → contract"]
    TR --> DELIVER{"One deployable,<br>or several?"}
    DELIVER -- one --> INPROC["In-process registry<br><i>Spring Modulith, an own publisher</i>"]
    DELIVER -- several --> BROKER["Message broker<br><i>Kafka, RabbitMQ, …</i>"]
```

**Domain event** — part of the domain model, so it lives beside the aggregate that raises it in
`{context}/domain/model/<aggregate>/`. Named in the past
tense (`OrderCreated`), may carry domain objects, carries a timestamp (`DCA-ADV-008`) and no
schema version (`DCA-ADV-007`).

**Integration event** — the published contract. It lives in the context's `events/` segment
(`DCA-STR-007`), carries the `Event` suffix and `@IntegrationEventType(name, version)`
(`DCA-ADV-005`), holds only primitives and serializable types, and is immutable (`DCA-STR-008`).
The schema version belongs to that type metadata, never to the payload (`DCA-ADV-006`).

**The translator** is an outgoing adapter in `adapter/outgoing/event/`: it listens for the domain
event and publishes the contract. Transport and storage are separate adapters again.

**Delivery follows the deployment, not the boundary.** Inside one deployable, an in-process registry
carries the contract across a context boundary — that is what the reference implementation does, and
the boundary is no less real for it. Once the contexts are deployed separately, the same contract
goes over a broker: Kafka, RabbitMQ, whatever the operation runs. The contract does not change, the
adapter behind it does. Nothing above this line depends on the answer.

### Event Publishing Rules
- Use cases call DomainEventPublisher (Output Port) to publish events
- `DomainEventPublisher` is the library port (`hexagonal.port.out`); the application implements it once, in the shared kernel
- DomainEventPublisherAdapter in adapter/outgoing/messaging
- Adapter converts domain events to integration events via mapper
- Message broker (Kafka, RabbitMQ) used for async delivery
- One topic per bounded context or per event type
- Order inside the use case: `save`, then `publishAndClearEvents` — same transaction, never before the save
- The publisher dispatches first and clears the aggregate afterwards; the clear is the acknowledgement that every listener saw the event. A throwing listener fails the use case and leaves the events on the aggregate
- Integration events go through a **transactional outbox**: the publication is written *inside* the aggregate's transaction (Spring Modulith's event publication registry, an outbox table, an in-process stand-in), made eligible atomically with commit and followed by an after-commit wakeup, discarded on rollback. Registering only after commit leaves a crash window between commit and outbox entry
- Delivery is asynchronous and at least once: failures are retried with backoff, permanently failing publications stay visible (`Failed`), outstanding ones are replayed on restart

### Event Consumption Rules
- Event Consumer in adapter/incoming/messaging receives integration events
- Anti-Corruption Layer (ACL) protects domain from external formats
- ACL converts events to domain commands; it belongs to the incoming adapter, and an own
  `acl/` package there is a convention, not a rule
- Event Consumer calls Input Port, never domain directly
- A request is not an event. A press, a request file or a message that asks for something can be refused, can wait
  and can fail, so it is a command: it gets a lifecycle — an aggregate, or a process manager — and its outcomes raise
  the events. An event is a fact nobody refuses. A file or a queue as an inbox is a legitimate transport for
  commands; the port does not change with the transport
- Consuming bounded context maintains its own model
- Eventual consistency between bounded contexts via events
- Assume at-least-once delivery: consumers deduplicate per effect (the effect and the event ID, recorded in the effect's transaction) or make the operation naturally idempotent
- Consumers tolerate out-of-order arrival (check event version/timestamp, never assume sequence)
- Permanently failing events go to a dead-letter queue — never dropped silently
- An event handler modifies at most one aggregate, in its own transaction

### General Domain Rules
- Domain contains business logic only
- Domain is framework-agnostic
- Domain is persistence-agnostic
- Domain is UI-agnostic
- Domain uses pure language features
- Domain can be tested without infrastructure
- Domain reaches nothing outside the process: no file, path, socket, process, environment variable or system
  clock (`DCA-ONI-005`, experimental). The platform library is allowed in the domain (`DCA-ONI-002`), and the
  platform library is where all of these live. Time and the outside reach the domain through a port or as a value:
  the use case hands in the current instant, an adapter hands back what it read
- Domain does not split text into lines (`DCA-ONI-006`, experimental, a heuristic over the calls). Splitting lines is
  reading a document, the grammar of a file format, and that is the adapter's work. A value object that parses its
  own short notation splits nothing into lines and passes
- Domain reflects business, not database structure
- Ubiquitous Language used throughout domain code
- The context's glossary names the terms **and the operations**, each with the word the code uses; an
  operation's code word is decided by the people who own the domain, not by whoever translates it. A
  read is an operation too: the verb for looking at a read model (`ListEntries` or `ShowEntryList`) is
  named like any other, though no event carries it
- A domain word that can name more than one operation is decided by its effect: what exists before the
  step and after it, and whose state changes. *Create* brings a thing into existence, *add* puts an
  existing one into a collection; *delete* removes it, *cancel* and *archive* keep it with a state. The
  effect decides which aggregate holds the invariants

## Related mentions (heuristic)

- [DomainEventPublisher](/marker/port-out/domaineventpublisher.md)
- [@IntegrationEventType](/marker/tactical/integrationeventtype.md)

## Evidence slices

- [Entity Rules](/evidence/guide/rules/domain-layer-rules/entity-rules.md)
- [Value Object Rules](/evidence/guide/rules/domain-layer-rules/value-object-rules.md)
- [Aggregate Rules](/evidence/guide/rules/domain-layer-rules/aggregate-rules.md)
- [Domain Service Rules](/evidence/guide/rules/domain-layer-rules/domain-service-rules.md)
- [Domain Gateway Rules](/evidence/guide/rules/domain-layer-rules/domain-gateway-rules.md)
- [Domain Model Cut Rules](/evidence/guide/rules/domain-layer-rules/domain-model-cut-rules.md)
- [Domain Event Rules (Internal to Bounded Context)](/evidence/guide/rules/domain-layer-rules/domain-event-rules-internal-to-bounded-context.md)
- [Integration Event Rules (Cross-Bounded Context)](/evidence/guide/rules/domain-layer-rules/integration-event-rules-cross-bounded-context.md)
- [Event Publishing Rules](/evidence/guide/rules/domain-layer-rules/event-publishing-rules.md)
- [Event Consumption Rules](/evidence/guide/rules/domain-layer-rules/event-consumption-rules.md)
- [General Domain Rules](/evidence/guide/rules/domain-layer-rules/general-domain-rules.md)
