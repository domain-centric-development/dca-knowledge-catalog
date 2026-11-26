---
type: Reference
title: DcaLayout
subject: layout
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/DcaLayout.java
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/DcaLayout.cs
tags: [reference, archunit, archunitnet]
---

Describes how a Domain-Centric Architecture code base is laid out in packages, so that the DCA
rules can be applied to any project regardless of its base package or naming conventions.

Obtain the DCA defaults with `forBasePackage(String)` and override individual settings
through the fluent `with*` methods:

```java
DcaLayout layout = DcaLayout.forBasePackage("com.acme.shop")
    .withIncomingSubpackage("in")
    .withOutgoingSubpackage("out")
    .withApiSubpackage("contract");
```

All package patterns returned by this class use ArchUnit's package-matching syntax (`..`
for any number of sub-packages, `*` for exactly one segment).

**Wildcard patterns versus discovered contexts.** The no-argument accessors (`domainPattern()` and its siblings) build `base.*.domain..`, where `*` is exactly one
segment — they therefore only ever match a bounded context that is a direct child of the base
package. They are kept for projects that have not declared their contexts yet, and for tooling
that needs a pattern without an imported class graph. **The rules do not use them.** Every
rule selects through `DcaArchitecture`'s discovery accessors (`contextDomainPatterns()`, `allDomainPatternsWithSharedKernel()`, …), which are built from
the packages that actually carry `@BoundedContext` and so work at any depth: `base.sales.order` and a single-context application that annotates its base package are both
governed.

The wildcard is deliberately not loosened to `base..domain..`: that would also match any
package merely *named* `domain` further down, such as an outgoing adapter mapping to a
foreign model. A module is instead found structurally by `DcaArchitecture.moduleRoots()` —
the shortest prefix that owns a layer — which needs no annotation and is not fooled by such a
package.

## Settings and defaults (Java)

Create the default layout with `DcaLayout.forBasePackage(String)`; every setting has a fluent override.

| Setting | Default | Override | Meaning |
|---|---|---|---|
| `basePackage` | the argument of `forBasePackage(...)` | constructor only | Root package of the application; everything the rules govern lies below it. |
| `sharedKernelSubpackage` | `sharedkernel` | `withSharedKernelSubpackage(...)` |  |
| `domainSubpackage` | `domain` | `withDomainSubpackage(...)` |  |
| `modelSubpackage` | `model` | `withModelSubpackage(...)` | Sub-package of the domain layer that holds the domain model — aggregates, entities, value objects — e.g. `"model"` (default) or `"entities"`. The domain-model rules and the domain cycle rule select `.domain...`. |
| `applicationSubpackage` | `application` | `withApplicationSubpackage(...)` |  |
| `sharedSubpackage` | `shared` | `withSharedSubpackage(...)` | Sub-package of the application layer that holds the output ports shared by the use cases of one context - e.g. `"shared"` (default), `"ports"` or `"spi"`. The name is reserved: it may not be used as an operation container. |
| `adapterSubpackage` | `adapter` | `withAdapterSubpackage(...)` |  |
| `incomingSubpackage` | `incoming` | `withIncomingSubpackage(...)` | Name of the incoming (driving/primary) adapter sub-package — `"in"` in some projects. |
| `incomingEventSubpackage` | `event` | `withIncomingEventSubpackage(...)` | Sub-package of the incoming adapters that holds the event consumers — the adapters that react to other modules' integration events — e.g. `"event"` (default) or `"listener"`. Classes below `.adapter.incoming...` are the one kind of incoming adapter the adapter-isolation rules exempt. |
| `webSubpackage` | `web` | `withWebSubpackage(...)` | Sub-package of the incoming adapters that holds the web adapter - e.g. `"web"` (default), `"ui"` or `"mvc"`. Only `DCA-NAM-011` reads it: a ViewModel belongs below `.adapter.incoming...`. |
| `outgoingSubpackage` | `outgoing` | `withOutgoingSubpackage(...)` | Name of the outgoing (driven/secondary) adapter sub-package — `"out"` in some projects. |
| `infrastructureSubpackage` | `infrastructure` | `withInfrastructureSubpackage(...)` |  |
| `apiSubpackage` | `api` | `withApiSubpackage(...)` | Sub-package of a module's *synchronous* published contract, e.g. `"api"` (default) or `"contract"`. Together with `withEventsSubpackage(String)` it is the only part of a module another module's adapters may depend on; the context-map rules and renderer use the same name for the channel. |
| `eventsSubpackage` | `events` | `withEventsSubpackage(...)` | Sub-package of a module's *asynchronous* published contract — its integration events — e.g. `"events"` (default) or `"published"`. |
| `useCaseSuffix` | `UseCase` | `withUseCaseSuffix(...)` | Suffix of use-case implementations, e.g. `"UseCase"` or `"ApplicationService"`. |
| `inputPortSuffix` | `InputPort` | `withInputPortSuffix(...)` | Suffix of input-port interfaces, `"InputPort"` by default - read by `DCA-NAM-003`. A project that names its input ports `*UseCase` and their implementations `*ApplicationService` sets this to `"UseCase"` and `withUseCaseSuffix(String)` to `"ApplicationService"`. |
| `controllerSuffix` | `Controller` | `withControllerSuffix(...)` | Suffix of MVC (server-rendered) controllers, e.g. `"Controller"` (default) or `"Page"`. Read by the naming rule for classes carrying the configured `@Controller` annotation and by the rule that keeps controllers away from repositories; the REST suffix is configured separately. |
| `restControllerSuffix` | `Resource` | `withRestControllerSuffix(...)` | Suffix of REST controllers, e.g. `"Resource"` or `"Controller"`. |
| `aggregateRootSuffix` | `AggregateRoot` | `withAggregateRootSuffix(...)` | Suffix by which `DCA-TAC-001` finds a project's aggregate roots by name - `"AggregateRoot"` by default. Only the suffix selects: an aggregate root named otherwise is never reported by that rule, and the role is what every other tactical rule selects on. |
| `repositorySuffix` | `Repository` | `withRepositorySuffix(...)` | Suffix of a repository port, `"Repository"` by default - read by `DCA-TAC-013` and `DCA-TAC-016`, which also requires the name to be the bound aggregate plus this suffix. |
| `storeSuffix` | `Store` | `withStoreSuffix(...)` | Suffix of a store port, `"Store"` by default - read by `DCA-TAC-018`. |
| `factorySuffix` | `Factory` | `withFactorySuffix(...)` | Suffix of a factory, `"Factory"` by default - read by `DCA-ADV-013`. |
| `specificationSuffix` | `Specification` | `withSpecificationSuffix(...)` | Suffix by which a specification is found when it carries no marker, `"Specification"` by default - read by `DCA-ADV-017` and `DCA-ADV-018` alongside the specification role. |
| `timestampTypes` | `DEFAULT_TIMESTAMP_TYPES` | `withTimestampTypes(...)` | Types a domain event may store its occurrence time in, by fully qualified name. Replaces the default list (`java.time.Instant`, `OffsetDateTime`, `ZonedDateTime`, `LocalDateTime`) - a project whose own event vocabulary wraps the timestamp in a value object names that type here instead of excluding `DCA-ADV-008`. At least one name is required: an empty list would report every event. |
| `reconstitutingFactories` | `DEFAULT_RECONSTITUTING_FACTORIES` | `withReconstitutingFactories(...)` | Names of the static factory method that rebuilds a stored domain object, matched ignoring case. Replaces the default list (`reconstitute`, `restore`). `DCA-TAC-025` lets such a factory take a boolean parameter: it hands a stored yes/no fact back to the object that holds it, which is no flag argument. An empty list exempts no factory. |
| `asynchronousTypes` | `DEFAULT_ASYNCHRONOUS_TYPES` | `withAsynchronousTypes(...)` | Types the domain layer may not depend on because they make it asynchronous, by fully qualified name; a type nested in one of them counts as well. Replaces the default list (`java.util.concurrent.CompletableFuture`, `CompletionStage`, `Future` and `Flow` with its publisher and subscriber types), read by `DCA-ONI-004`. A project that uses a reactive library names that library's types here. An empty list checks nothing. |
| `persistenceApiPrefixes` | `DEFAULT_PERSISTENCE_API_PREFIXES` | `withPersistenceApiPrefixes(...)` | Name prefixes of the persistence and transaction APIs the application layer may not depend on - a type whose fully qualified name starts with one of them is reported by `DCA-LAY-008`. Replaces the default list (`jakarta.persistence.`, `javax.persistence.`, `java.sql.`, `javax.sql.`, `jakarta.transaction.`, `javax.transaction.`). A project on another persistence library names its packages here. An empty list checks nothing. |
| `markers` | `DcaMarkers.dca()` | `withMarkers(...)` | The building-block types the rules select on, by role — `dca()` by default, or a vocabulary pointed at the project's own markers. The rules then select what carries those types instead of the library's, so a code base with an established vocabulary needs no rule exclusions. |
| `frameworkCandidates` | `detection.candidates()` | constructor only |  |
| `Domain` | see declaration | `withDomain(...)` | How the domain layer is recognised: `DcaMarker.ofPackage("domain")` (the default), a project's layer annotation (`ofAnnotation(String)`), or both (`anyOf(DcaMarker...)`). The package names one segment below a module root. |
| `Application` | see declaration | `withApplication(...)` | How the application layer is recognised — see `withDomain(DcaMarker)`. |
| `IncomingAdapter` | see declaration | `withIncomingAdapter(...)` | How the incoming adapters are recognised — see `withDomain(DcaMarker)`. The package is `.` below a module root, e.g. `"adapter.in"`; the adapter segment itself is `withAdapterSubpackage(String)`'s. |
| `OutgoingAdapter` | see declaration | `withOutgoingAdapter(...)` | How the outgoing adapters are recognised — see `withIncomingAdapter(DcaMarker)`. |
| `Infrastructure` | see declaration | `withInfrastructure(...)` | How the infrastructure is recognised — see `withDomain(DcaMarker)`. The package is one segment, below the base package and below each module root. |
| `OperationContainers` | see declaration | `withOperationContainers(...)` | Organisational package segments ignored when measuring operation depth; empty by default. |
| `ExcludedPackages` | see declaration | `withExcludedPackages(...)` | Packages below the base package whose classes are not part of the architecture under test - each package with everything below it. Meant for a module that only assembles the application (the entry point, the wiring) and is named like a layer: a boot module in `.application` would otherwise make the base package itself a module root, and every context would count as a neighbour of every other. `load(DcaLayout)` and `of(DcaLayout,` leave the classes out; a dependency on them is still a dependency. |
| `LocalOutputPorts` | see declaration | `withLocalOutputPorts(...)` | Output ports that never leave the process - a hasher, a clock, an id source, a metrics counter. Each name is a type matched by assignability: a single port, or a project's own supertype that all its local ports extend. `DCA-USE-013` counts them with the transactional resources instead of reporting them as remote-capable. |
| `FrameworkPreset` | see declaration | `withFrameworkPreset(...)` | The preset registered under the given name — built-in (`spring`, `jakarta`, `quarkus`, `micronaut`, `none`) or contributed by a library through `FrameworkAnnotationsProvider`. This is what `dca.framework=` in `dca-archunit.properties` applies; an unknown name fails, a typo must not fall back silently. |

## Third-party packages the domain may depend on (Java default)

- `java..`
- `lombok..`
- `org.apache.commons.lang3..`
- `org.apache.commons.collections4..`
- `org.jspecify.annotations..`

Replace the list with `withThirdPartyPackagesAllowedInDomain(List)` or extend it with `allowingInDomain(String...)`.

## Building-block package constants (Java)

| Constant | Pattern |
|---|---|
| `BUILDING_BLOCKS_PORT_IN_PACKAGE` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.in..` |
| `BUILDING_BLOCKS_PORT_OUT_PACKAGE` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.out..` |

## Derived package names and patterns (Java)

ArchUnit pattern syntax: `..` any number of sub-packages, `*` exactly one segment. The no-argument wildcard accessors match direct children of the base package only; the rules select through [DcaArchitecture](/reference/architecture.md) instead, which works at any depth.

| Accessor | Yields |
|---|---|
| `String sharedKernelPackage()` | `base.sharedkernel` (no pattern suffix). |
| `String sharedKernelPattern()` | `base.sharedkernel..` |
| `String sharedKernelDomainPattern()` | `base.sharedkernel.domain..` |
| `String sharedKernelDomainModelPattern()` | `base.sharedkernel.domain.model..` |
| `String infrastructurePackage()` | `base.infrastructure` (no pattern suffix). |
| `String infrastructurePattern()` | `base.infrastructure..` |
| `String infrastructurePackage(String modulePackage)` | `base.cart.infrastructure` — a module's own infrastructure package (no suffix). |
| `String channelSubpackage(Upstream.Consumes channel)` | The sub-package a consumed channel maps to: `apiSubpackage()` for `API`, `eventsSubpackage()` for `EVENTS`. The context-map rules and the renderer name channels through this one method. |
| `String domainPattern()` | `base.*.domain..` — the domain layer of every *direct* sub-package. Matches a bounded context only when it is a direct child of the base package; prefer `DcaArchitecture.contextDomainPatterns()`, which is derived from the declared contexts and holds at any depth. |
| `String domainModelPattern()` | `base.*.domain.model..` |
| `String applicationPattern()` | `base.*.application..` |
| `String sharedOutputPortPattern()` | `base.*.application...` — output ports shared by the use cases of one context. |
| `String adapterPattern()` | `base.*.adapter..` |
| `String incomingAdapterPattern()` | `base.*.adapter.incoming..` |
| `String outgoingAdapterPattern()` | `base.*.adapter.outgoing..` |
| `String domainPattern(String contextPackage)` | `<contextPackage>.domain..` - the same pattern below the given context or module package. |
| `String domainModelPattern(String contextPackage)` | `<contextPackage>.domain.model..` - the same pattern below the given context or module package. |
| `String domainModelPackage(String contextPackage)` | `base.cart.domain.model` — a module's domain-model package (no pattern suffix). |
| `String applicationPattern(String contextPackage)` | `<contextPackage>.application..` - the same pattern below the given context or module package. |
| `String sharedOutputPortPattern(String contextPackage)` | `<contextPackage>.application...` - the same pattern below the given context or module package. |
| `String adapterPattern(String contextPackage)` | `<contextPackage>.adapter..` - the same pattern below the given context or module package. |
| `String incomingAdapterPattern(String contextPackage)` | `<contextPackage>.adapter.incoming..` - the same pattern below the given context or module package. |
| `String incomingEventAdapterPattern()` | `..adapter.incoming.event..` — the event consumers of any module, at any depth; the segment names come from this layout. |
| `String outgoingAdapterPattern(String contextPackage)` | `<contextPackage>.adapter.outgoing..` - the same pattern below the given context or module package. |
| `String markersReport()` | One line for the report: `dca (library default)` while every role names the building blocks' own marker, or the vocabulary's name and the roles that differ, so a reader sees which types the rules actually selected on — `company (aggregateRoot=com.company.ddd.Root, repository=com.company.ddd.Store)`. |

## Framework annotations the rules look for (Java, `FrameworkAnnotations`)

Annotations are matched by fully qualified name and grouped by *role*; the rule library has no framework dependency. `DcaLayout.forBasePackage` detects the preset from the framework on the test class path (Spring when nothing is found) and the report names the choice; `withFrameworkPreset(name)` or `dca.framework=<name>` in the properties selects one by name, `withFrameworkAnnotations(...)` sets one in code and always wins. A library contributes a preset through the `FrameworkAnnotationsProvider` SPI (`ServiceLoader`). Start from a preset — `spring()`, `jakarta()`, `quarkus()`, `micronaut()`, `none()` — and adjust single roles with `withInjectable(...)`, `withTransactional(...)` and their siblings; `none()` leaves every role empty, so rules that forbid a role have nothing to forbid and rules that require one select nothing. A rule that forbids a role treats every listed annotation as forbidden; a rule that requires a role accepts any of them. The preset in use is named in the test report.

| Role | `spring()` | `jakarta()` | `quarkus()` | `micronaut()` | Used for |
|---|---|---|---|---|---|
| `injectable` | `org.springframework.stereotype.Service`<br>`org.springframework.stereotype.Component` | `jakarta.enterprise.context.ApplicationScoped`<br>`jakarta.enterprise.context.Dependent`<br>`jakarta.enterprise.context.RequestScoped`<br>`jakarta.inject.Singleton` | `jakarta.enterprise.context.ApplicationScoped`<br>`jakarta.enterprise.context.Dependent`<br>`jakarta.enterprise.context.RequestScoped`<br>`jakarta.inject.Singleton` | `jakarta.inject.Singleton`<br>`io.micronaut.context.annotation.Prototype`<br>`io.micronaut.context.annotation.Bean` | stereotypes of container-managed components |
| `webController` | `org.springframework.stereotype.Controller` | `jakarta.mvc.Controller` | — | — | stereotype of server-rendering controllers |
| `restController` | `org.springframework.web.bind.annotation.RestController` | `jakarta.ws.rs.Path` | `jakarta.ws.rs.Path` | `io.micronaut.http.annotation.Controller` | stereotype of REST endpoint classes |
| `transactional` | `org.springframework.transaction.annotation.Transactional`<br>`jakarta.transaction.Transactional` | `jakarta.transaction.Transactional` | `jakarta.transaction.Transactional` | `io.micronaut.transaction.annotation.Transactional`<br>`jakarta.transaction.Transactional` | declarative transaction demarcation |
| `eventListener` | `org.springframework.context.event.EventListener` | `jakarta.enterprise.event.Observes` | `jakarta.enterprise.event.Observes`<br>`io.quarkus.vertx.ConsumeEvent` | `io.micronaut.runtime.event.annotation.EventListener` | in-process event listener |
| `moduleDeclaration` | `org.springframework.modulith.ApplicationModule` | — | — | — | module declaration on `package-info` |
| `publishedInterface` | `org.springframework.modulith.NamedInterface` | — | — | — | published-package declaration on `package-info` |
| `persistenceEntity` | `jakarta.persistence.Entity`<br>`jakarta.persistence.Table` | `jakarta.persistence.Entity`<br>`jakarta.persistence.Table` | `jakarta.persistence.Entity`<br>`jakarta.persistence.Table` | `jakarta.persistence.Entity`<br>`jakarta.persistence.Table`<br>`io.micronaut.data.annotation.MappedEntity` | ORM mapping annotations of a persistent class |
| `injectionSite` | `org.springframework.beans.factory.annotation.Autowired`<br>`jakarta.inject.Inject`<br>`jakarta.annotation.Resource` | `jakarta.inject.Inject` | `jakarta.inject.Inject` | `jakarta.inject.Inject` | constructor, field or setter injection annotations |
| `persistenceMapping` | `jakarta.persistence.Id`<br>`jakarta.persistence.Column`<br>`jakarta.persistence.Embedded`<br>`jakarta.persistence.OneToMany`<br>`jakarta.persistence.ManyToOne`<br>`jakarta.persistence.OneToOne`<br>`jakarta.persistence.ManyToMany`<br>`jakarta.persistence.Transient`<br>`jakarta.persistence.Version` | `jakarta.persistence.Id`<br>`jakarta.persistence.Column`<br>`jakarta.persistence.Embedded`<br>`jakarta.persistence.OneToMany`<br>`jakarta.persistence.ManyToOne`<br>`jakarta.persistence.OneToOne`<br>`jakarta.persistence.ManyToMany`<br>`jakarta.persistence.Transient`<br>`jakarta.persistence.Version` | `jakarta.persistence.Id`<br>`jakarta.persistence.Column`<br>`jakarta.persistence.Embedded`<br>`jakarta.persistence.OneToMany`<br>`jakarta.persistence.ManyToOne`<br>`jakarta.persistence.OneToOne`<br>`jakarta.persistence.ManyToMany`<br>`jakarta.persistence.Transient`<br>`jakarta.persistence.Version` | `jakarta.persistence.Id`<br>`jakarta.persistence.Column`<br>`jakarta.persistence.Embedded`<br>`jakarta.persistence.OneToMany`<br>`jakarta.persistence.ManyToOne`<br>`jakarta.persistence.OneToOne`<br>`jakarta.persistence.ManyToMany`<br>`jakarta.persistence.Transient`<br>`jakarta.persistence.Version`<br>`io.micronaut.data.annotation.Id`<br>`io.micronaut.data.annotation.MappedProperty`<br>`io.micronaut.data.annotation.Relation` | member-level persistence mapping annotations |
| `transactionApi` | `org.springframework.transaction.support.TransactionTemplate`<br>`org.springframework.transaction.support.TransactionOperations`<br>`org.springframework.transaction.reactive.TransactionalOperator`<br>`jakarta.transaction.UserTransaction` | `jakarta.transaction.UserTransaction` | `jakarta.transaction.UserTransaction`<br>`io.quarkus.narayana.jta.QuarkusTransaction` | `io.micronaut.transaction.TransactionOperations`<br>`io.micronaut.transaction.SynchronousTransactionManager`<br>`jakarta.transaction.UserTransaction` | types code uses to run a transaction (templates, user transactions), matched as class dependencies rather than as annotations |
| `transactionManager` | `org.springframework.transaction.PlatformTransactionManager`<br>`org.springframework.transaction.TransactionManager`<br>`org.springframework.transaction.ReactiveTransactionManager`<br>`jakarta.transaction.TransactionManager` | `jakarta.transaction.TransactionManager` | `jakarta.transaction.TransactionManager` | `jakarta.transaction.TransactionManager` | types a composition root declares or wires (transaction managers), matched as class dependencies rather than as annotations |
| `transportStatus` | `org.springframework.web.bind.annotation.ResponseStatus` | — | — | `io.micronaut.http.annotation.Status` | annotations that fix the protocol answer of the type they sit on |
| `getMapping` | `org.springframework.web.bind.annotation.GetMapping`<br>`org.springframework.web.bind.annotation.RequestMapping` with `method=GET`<br>`org.springframework.web.bind.annotation.RequestMapping` without `method` | `jakarta.ws.rs.GET`<br>`jakarta.ws.rs.HttpMethod` with `value=GET` | `jakarta.ws.rs.GET`<br>`jakarta.ws.rs.HttpMethod` with `value=GET` | `io.micronaut.http.annotation.Get` | annotations that bind a handler method to the HTTP method GET, or a general mapping annotation with the attribute value that makes it GET (`<annotation>#<attribute>=<value>`) or with no value (`<annotation>#<attribute>=`, a mapping that names no HTTP method and answers GET too) |
| `transactionalEventListener` | `org.springframework.transaction.event.TransactionalEventListener` | `jakarta.enterprise.event.Observes` with `during=AFTER_SUCCESS` | `jakarta.enterprise.event.Observes` with `during=AFTER_SUCCESS` | `io.micronaut.transaction.annotation.TransactionalEventListener` | annotations that deliver an event to a listener method after the publishing transaction committed |
| `authorizationAnnotation` | `org.springframework.security.access.prepost.PreAuthorize`<br>`org.springframework.security.access.annotation.Secured`<br>`jakarta.annotation.security.RolesAllowed` | `jakarta.annotation.security.RolesAllowed`<br>`jakarta.annotation.security.PermitAll`<br>`jakarta.annotation.security.DenyAll` | `jakarta.annotation.security.RolesAllowed`<br>`jakarta.annotation.security.PermitAll`<br>`jakarta.annotation.security.DenyAll` | `io.micronaut.security.annotation.Secured`<br>`jakarta.annotation.security.RolesAllowed` | annotations that declare a claims-only authorization on a route or a handler class - read by `DCA-HEX-020` |

## Building-block types the rules select on (`DcaMarkers`)

The rules never name a building block as a type: every selection asks the layout for a *role*, resolved by fully qualified name. The default vocabulary is this library's own markers, so a project on the building blocks configures nothing. A project that already has its own markers - or another library's - points the roles at its own types and is then governed by the whole catalog, instead of excluding the rule ids that would have selected nothing. The same roles exist in both languages (`withMarkers(DcaMarkers.dca().withAggregateRoot("..."))` in Java, `WithMarkers(DcaMarkers.Dca() with { AggregateRoot = "..." })` in .NET; the .NET defaults are the `I`-prefixed twins).

A role names exactly one type and must not be blank - an empty role would select nothing and report success. Two vocabularies at once are outside this: a migration points the role at one of them. What the roles do **not** cover are the strategic annotations, because the rules read their members (the context a relationship names, the dependencies a module allows) and a type name carries none.

| Role | Default (Java) | Selects |
|---|---|---|
| `aggregateRoot` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.AggregateRoot` | the marker of an aggregate root |
| `owned` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.Owned` | the marker of an aggregate root that belongs to someone, whose type argument names the owner's id type - read by `DCA-TAC-026`, which asks the aggregate's repository for a lookup by the aggregate's id and the owner's id |
| `entity` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.Entity` | the marker of an entity |
| `value` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.Value` | the marker of a value object |
| `id` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.Id` | the marker of an identifier |
| `domainEvent` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.DomainEvent` | the marker of a domain event |
| `integrationEvent` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.IntegrationEvent` | the marker of an integration event |
| `domainService` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.DomainService` | the marker of a domain service |
| `factory` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.Factory` | the marker of a factory |
| `specification` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.Specification` | the marker of a specification — a predicate over a domain object, selected by `DCA-ADV-017` and `DCA-ADV-018` alongside the name suffix |
| `domainGateway` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.DomainGateway` | the marker of a domain gateway — a domain-owned interface that supplies a fact or a technology-bound computation, called by a domain service or the application; read by `DCA-TAC-027`, which keeps it out of aggregates, entities, values, factories and specifications |
| `domainException` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.DomainException` | the base type of a domain failure |
| `useCaseException` | `dev.domaincentric.dca.buildingblocks.application.UseCaseException` | the base type of a use-case failure |
| `portException` | `dev.domaincentric.dca.buildingblocks.application.PortException` | the base type of every failure a port's contract declares - read by `DCA-ERR-002`, which places every subtype in the application layer, and by the rules that tell a project's failures from other exceptions |
| `inputPortException` | `dev.domaincentric.dca.buildingblocks.application.InputPortException` | the base type of a failure an input port declares - read by `DCA-ERR-006`, which lists an incoming adapter that names it |
| `outputPortException` | `dev.domaincentric.dca.buildingblocks.application.OutputPortException` | the base type of a failure an output port declares, raised by its adapter and caught by the use case - read by `DCA-ERR-003` |
| `transactionBoundary` | `dev.domaincentric.dca.buildingblocks.application.TransactionBoundary` | the explicit transaction boundary of the application layer |
| `refusal` | `dev.domaincentric.dca.buildingblocks.application.Refusal` | the marker on a case of a closed use-case result that refuses the request - read by `DCA-ERR-008`, which lists every closed result an input port answers with that has no such case |
| `inputPort` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.in.InputPort` | the base type of every incoming (driving) port |
| `useCase` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.in.UseCase` | the input port that takes a command or query and answers with a result - read only by `DCA-NAM-001`; every other use-case rule selects through `inputPort` or the use-case suffix. A vocabulary with several use-case shapes (one that answers, one that answers nothing) points this role at their common supertype, which may be the input port |
| `outputPort` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.out.OutputPort` | the base type of every outgoing (driven) port |
| `repository` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.out.Repository` | the outgoing port that loads and stores an aggregate |
| `store` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.out.Store` | the outgoing port that holds data no aggregate owns |
| `domainEventPublisher` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.out.DomainEventPublisher` | the outgoing port that publishes an aggregate's domain events |
| `integrationEventPublisher` | `dev.domaincentric.dca.buildingblocks.hexagonal.port.out.IntegrationEventPublisher` | the outgoing port that publishes an integration event — read by `DCA-USE-013`, which separates the output ports that live inside the transaction from those that may leave the process. The .NET twin carries the role without a caller, because that rule is not applicable there |
| `boundedContext` | `dev.domaincentric.dca.buildingblocks.ddd.strategic.BoundedContext` | the annotation that declares a bounded context on a `package-info`; its members `name` and `description` are read by name |
| `sharedKernel` | `dev.domaincentric.dca.buildingblocks.ddd.strategic.relationships.SharedKernel` | the annotation that declares the shared kernel on a `package-info` |
| `integrationEventType` | `dev.domaincentric.dca.buildingblocks.ddd.tactical.IntegrationEventType` | the annotation that gives an integration event its contract identity - `DCA-ADV-005` reads its presence |

## .NET twin: `DcaLayout` in `DomainCentric.ArchRules`

Describes how a Domain-Centric Architecture code base is laid out in namespaces, so that the DCA
rules can be applied to any project regardless of its root namespace or naming conventions.

Obtain the DCA defaults with `ForRootNamespace` and override individual settings
through the fluent `With*` methods:

```csharp
var layout = DcaLayout.ForRootNamespace("Acme.Shop")
.WithIncomingSegment("In")
.WithOutgoingSegment("Out");
```

Every `*Pattern` member returns a .NET regular expression over full namespace names,
ready for ArchUnitNET's `ResideInNamespaceMatching(pattern)`. Layout segments are matched
case-sensitively, exactly as written.

The layout assumes one root namespace per application. A namespace at any depth below it
that carries a `[BoundedContext]` marker class is a bounded context (`Acme.Shop.Cart`,
`Acme.Shop.Sales.Order`, or the root itself for a single-context application); the one carrying
`[SharedKernel]` is the shared kernel. Bounded contexts may live in one assembly or in one
assembly each — the rules work on namespaces, so both layouts are supported.

**Wildcard patterns versus discovered modules.** The parameterless `*Pattern`
properties (`DomainPattern` and siblings) build `Root.[^.]+.Domain`, where the
wildcard is exactly one segment — they only ever match a module that is a direct child of the root
namespace. They are kept for tooling that needs a pattern without a loaded type graph. **The rules
do not use them.** Every rule selects through `DcaArchitecture`'s discovery accessors
(`AllDomainPatterns()`, `ContextDomainPatterns()`, …), built from the module roots and
declared contexts actually present, and so works at any depth. The wildcard is deliberately not
loosened to `.*`: that would also match any namespace merely *named* `Domain` further
down, such as an outgoing adapter mapping to a foreign model.

### Settings and defaults (.NET)

Create the default layout with `DcaLayout.ForRootNamespace(string)`.

| Setting | Default | Override |
|---|---|---|
| `SharedKernelSegment` | `SharedKernel` | `WithSharedKernelSegment(...)` |
| `DomainSegment` | `Domain` | `WithDomainSegment(...)` |
| `ApplicationSegment` | `Application` | `WithApplicationSegment(...)` |
| `AdapterSegment` | `Adapter` | `WithAdapterSegment(...)` |
| `IncomingSegment` | `Incoming` | `WithIncomingSegment(...)` |
| `OutgoingSegment` | `Outgoing` | `WithOutgoingSegment(...)` |
| `InfrastructureSegment` | `Infrastructure` | `WithInfrastructureSegment(...)` |
| `ApiSegment` | `Api` | `WithApiSegment(...)` |
| `EventsSegment` | `Events` | `WithEventsSegment(...)` |
| `UseCaseSuffix` | `UseCase` | `WithUseCaseSuffix(...)` |
| `ControllerSuffix` | `Controller` | `WithControllerSuffix(...)` |
| `RestControllerSuffix` | `// The REST endpoint class is *Resource` | `WithRestControllerSuffix(...)` |
| `OperationContainers` | `FrameworkTypes.AspNetCore()` | `WithOperationContainers(...)` |
| `ModelSegment` | `Model` | `WithModelSegment(...)` |
| `IncomingEventSegment` | `Event` | `WithIncomingEventSegment(...)` |
| `WebSegment` | `Web` | `WithWebSegment(...)` |
| `SharedSegment` | `Shared` | `WithSharedSegment(...)` |
| `AggregateRootSuffix` | `AggregateRoot` | `WithAggregateRootSuffix(...)` |
| `RepositorySuffix` | `Repository` | `WithRepositorySuffix(...)` |
| `StoreSuffix` | `Store` | `WithStoreSuffix(...)` |
| `FactorySuffix` | `Factory` | `WithFactorySuffix(...)` |
| `SpecificationSuffix` | `Specification` | `WithSpecificationSuffix(...)` |
| `InputPortSuffix` | `InputPort` | `WithInputPortSuffix(...)` |

### Third-party namespaces the domain may depend on (.NET default)

- `System`
- `DomainCentric.BuildingBlocks`

Note the difference to Java: the whole `DomainCentric.BuildingBlocks` namespace is allowed, strategic and `Ports.In` markers included.

### Building-block namespace constants (.NET)

| Constant | Namespace |
|---|---|
| `BuildingBlocksNamespace` | `DomainCentric.BuildingBlocks` |
| `BuildingBlocksPortsInNamespace` | `DomainCentric.BuildingBlocks.Hexagonal.Ports.In` |
| `BuildingBlocksPortsOutNamespace` | `DomainCentric.BuildingBlocks.Hexagonal.Ports.Out` |

### Derived namespaces and patterns (.NET)

Patterns are .NET regular expressions over full namespace names for ArchUnitNET's `ResideInNamespaceMatching`.

| Member | Yields |
|---|---|
| `static string RoleOf(Layer layer)` | The name the layout and the report use for a layer, e.g. `outgoingAdapter` — the same word as in `dca-archunit`. |
| `string SharedKernelPattern` | Pattern for `Root.SharedKernel` and everything below. |
| `string SharedKernelDomainPattern` | Pattern for `Root.SharedKernel.Domain` and below. |
| `string SharedKernelDomainModelPattern` | Pattern for `Root.SharedKernel.Domain.Model` and below. |
| `string InfrastructurePattern` | Pattern for `Root.Infrastructure` and below. |
| `string DomainPattern` | Pattern for `Root.*.Domain` and below — the domain layer of every direct child namespace (context). |
| `string DomainModelPattern` | Pattern for `Root.*.Domain.Model` and below. |
| `string ApplicationPattern` | Pattern for `Root.*.Application` and below. |
| `string SharedOutputPortPattern` | Pattern for `Root.*.Application.<Shared>` and below — output ports shared by the use cases of one context. |
| `string AdapterPattern` | Pattern for `Root.*.Adapter` and below. |
| `string IncomingAdapterPattern` | Pattern for `Root.*.Adapter.Incoming` and below. |
| `string OutgoingAdapterPattern` | Pattern for `Root.*.Adapter.Outgoing` and below. |
| `string DomainPatternOf(string contextNamespace)` |  |
| `string DomainModelPatternOf(string contextNamespace)` |  |
| `string IncomingEventAdapterPattern` | ArchUnit's `..Adapter.Incoming.Event..`: the event consumers of any module, at any depth; every segment from this layout. |
| `string ApplicationPatternOf(string contextNamespace)` |  |
| `string SharedOutputPortPatternOf(string contextNamespace)` |  |
| `string AdapterPatternOf(string contextNamespace)` |  |
| `string IncomingAdapterPatternOf(string contextNamespace)` |  |
| `string OutgoingAdapterPatternOf(string contextNamespace)` |  |
| `static string Below(string ns)` | Regex matching `ns` itself and every namespace below it (ArchUnit's `ns..`). Literal parts are escaped; `Segment` wildcards are kept. |
| `static string AnyOf(IEnumerable<string> patterns)` | Alternation of complete namespace patterns (each already anchored). An empty list yields a pattern that matches nothing — never an empty string, which would match everything. |
| `static string AnySegmentPath(string dottedPath)` | ArchUnit's `..A.B..`: the dotted path appears anywhere on segment boundaries. |
| `static string Exactly(string ns)` | Regex matching exactly `ns` (no sub-namespaces). |

### Framework types the rules look for (.NET, `FrameworkTypes.AspNetCore()`)

Types are matched by full name and grouped by role; `DcaLayout` defaults to the `AspNetCore()` preset, `None()` leaves every role empty (controllers are then recognised by suffix only), and a `with` expression adjusts single roles. The preset in use is part of the layout's `ToString()`.

| Role | `AspNetCore()` | Used for |
|---|---|---|
| `ControllerBase` | `Microsoft.AspNetCore.Mvc.ControllerBase` | Base class of server-rendering and API controllers. |
| `ApiControllerAttribute` | `Microsoft.AspNetCore.Mvc.ApiControllerAttribute` | Attribute marking API controllers. |
| `PageModelBase` | `Microsoft.AspNetCore.Mvc.RazorPages.PageModel` | Base class of page models (server-rendered pages without a controller). |
| `TransactionScope` | `System.Transactions.TransactionScope` | Type used for explicit transaction demarcation. |
| `TransactionalAttribute` | `(empty)` | Optional declarative transaction attribute used to cover publication entry paths. |
| `TransactionApiTypes` | `System.Transactions.CommittableTransaction`, `System.Data.IDbTransaction`, `System.Data.Common.DbTransaction`, `Microsoft.EntityFrameworkCore.Storage.IDbContextTransaction` | Full type names of the APIs code *uses* to run a transaction beside `TransactionScope` — committable transactions, connection transactions, a persistence library's transaction handle. Like the scope they belong to the application layer and the outgoing adapters; any other type that depends on one is reported. |
| `TransactionManagerTypes` | `(empty)` | Full type names a composition root *declares or wires* (a transaction manager). The global and the shared kernel's infrastructure may depend on them; the domain, incoming adapters and a module's own infrastructure may not. Empty by default — the platform has no such type; a project's own manager abstraction is added via a with-expression. |
| `PersistenceAttributeNamespaces` | `System.ComponentModel.DataAnnotations.Schema`, `Microsoft.EntityFrameworkCore` | Attribute namespaces classified as persistence metadata, including derived attributes. |
| `PersistenceAttributeTypes` | `System.ComponentModel.DataAnnotations.KeyAttribute`, `System.ComponentModel.DataAnnotations.TimestampAttribute`, `System.ComponentModel.DataAnnotations.ConcurrencyCheckAttribute` | Full attribute type names classified as persistence metadata (base types included) — for mapping attributes that live in a namespace whose other attributes are harmless, such as the key/concurrency attributes beside the validation attributes of System.ComponentModel.DataAnnotations. Mappings of other persistence libraries are added per project via a with-expression. |
| `InjectionAttributeNamespaces` | `Microsoft.Extensions.DependencyInjection` | Attribute namespaces classified as injection-site metadata. |
| `TransactionAttributeNamespaces` | `(empty)` | Attribute namespaces classified as transaction metadata. |
| `ContainerAttributeNamespaces` | `(empty)` | Attribute namespaces classified as container stereotypes. |
| `WebControllerAttributeNamespaces` | `(empty)` | Attribute namespaces classified as a web-controller stereotype — the counterpart of the Java library's `webController` role. Empty in every preset: ASP.NET Core has no attribute that makes a class a controller, and none that could sit on an exception. The role exists so that `DCA-ERR-004` has the same contract in both languages and a project whose framework does have such an attribute can name it. |
| `RestControllerAttributeNamespaces` | `(empty)` | Attribute namespaces classified as a REST-controller stereotype — the counterpart of the Java library's `restController` role. `[ApiController]` is not classified here: it marks a controller, not a failure, and no exception can carry it. Empty in every preset, for the same reason as `WebControllerAttributeNamespaces`. |
| `ModuleDeclarationAttributeTypes` | `(empty)` | Full type names of a module system's per-package module declaration — the counterpart of the Java library's `moduleDeclaration` role, where Spring Modulith's `@ApplicationModule` fills it. `DCA-MAP-006` reads the declaration's `AllowedDependencies` and compares it with the `[Upstream]` declarations. Empty in every preset: .NET draws module boundaries with projects rather than with an attribute, so a project that has such an attribute names it. |
| `EventListenerAttributeNamespaces` | `(empty)` | Attribute namespaces classified as an event-listener stereotype — the counterpart of the Java library's `eventListener` role. Empty in every preset: .NET subscribes in code, not through an attribute. |
| `EventListenerTypes` | `(empty)` | Full type names - interfaces or base classes - that make a class an in-process event listener, the counterpart of the Java library's `eventListener` role for a platform that subscribes in code. `DCA-HEX-017` selects the classes assignable to one of them. Empty in every preset: the platform has no standard listener type; a project names its own, or its messaging library's, with a with-expression. |
| `TransactionalEventListenerTypes` | `(empty)` | Full type names - interfaces or base classes - that make a listener a transactional listener: delivered after the publishing transaction committed, in a transaction of its own, from an outbox. The counterpart of the Java library's `transactionalEventListener` role. `DCA-HEX-017` demands one of them on a listener that drives an input port. Empty in every preset; the rule then selects nothing. |
| `TransportStatusAttributeTypes` | `(empty)` | Full attribute type names that fix the protocol answer of the type they sit on — the role `DCA-ERR-004` forbids on the exceptions of the domain and application layers, because which status a failure earns is the incoming adapter's decision and a second adapter on another protocol has no use for it. Empty in every preset: the platform answers through a mapper type rather than through an attribute on the failure. A project that defines such an attribute itself adds it via a with-expression, and the Java library's `transportStatus` role is the same setting under the same rule. |
| `ClosedResultBaseTypes` | `(empty)` | Full names of the generic base classes that make a type a closed result - a discriminated union whose cases are the base's generic arguments - without their arity suffix. `DCA-ERR-006` reads it: an incoming adapter that refers to a case of a closed result an input port answers with translates that use case's refusals. Matched by name, so the rule library takes no dependency on the union library. Every preset names the generic base of the OneOf library, `OneOf.OneOfBase`; a project on another union library names its base with a with-expression. The Java library needs no counterpart: a sealed type is closed by the language. |
| `GetMappingAttributeTypes` | `Microsoft.AspNetCore.Mvc.HttpGetAttribute`, `Microsoft.AspNetCore.Mvc.AcceptVerbsAttribute` with `HttpMethods=GET`, `Microsoft.AspNetCore.Mvc.Routing.IActionHttpMethodProvider` without `HttpMethods` | Full attribute type names that map a handler method to an HTTP GET request (derived attributes included) — the counterpart of the Java library's `getMapping` role. `DCA-HEX-014` reads it: a GET handler drives no command. An entry may also name a general verb attribute together with the property value that makes it GET, as `<attribute>#<property>=<value>` (for example `Microsoft.AspNetCore.Mvc.AcceptVerbsAttribute#HttpMethods=GET`): it matches when that property of the attribute holds the value - a string or a member of a sequence, compared ignoring case. An entry without a value, `<attribute>#<property>=` (for example `Microsoft.AspNetCore.Mvc.Routing.IActionHttpMethodProvider#HttpMethods=`), stands for an action that names no HTTP method: such an action answers every method, GET included. It matches a public instance method of a class recognised as a controller - not a page model, which routes by handler name - that carries no `NonActionAttributeTypes` attribute and none of whose attributes of that type holds a value; carrying none counts, because a framework that routes every public controller method needs no attribute to make it an action. Only this role reads such entries. Empty in `None`. |
| `NonActionAttributeTypes` | `Microsoft.AspNetCore.Mvc.NonActionAttribute` | Full attribute type names that take a public method of a controller out of routing, so that it is no action (derived attributes included). `DCA-HEX-014` reads it with a `GetMappingAttributeTypes` entry without a value. The Java library has no counterpart: there a handler is a method that carries a mapping, so nothing has to opt out. Empty in `None`. |
| `GetHandlerNamePrefixes` | `OnGet` | Method-name prefixes by which a framework maps a handler of a controller or page model to an HTTP GET request without an attribute. `DCA-HEX-014` treats such a method like one carrying a `GetMappingAttributeTypes` attribute. Empty in `None`. |
| `AuthorizationAttributeTypes` | `Microsoft.AspNetCore.Authorization.AuthorizeAttribute` | Full attribute type names that declare a claims-only authorization on a route, a controller or a page - a check that reads nothing but the caller's roles or claims (derived attributes included). The counterpart of the Java library's `authorizationAnnotation` role. `DCA-HEX-020` lists an incoming adapter that asks for the caller's roles in its own code instead; no DCA attribute stands beside the framework's own. Empty in `None`; the rule then selects nothing. |
| `PresetNames` | `(empty)` | The names the presets are known under, for `dca.framework` and error messages. |
| `name` | `(empty)` | The preset registered under the given name, or `null` when there is none. This is what `dca.framework=<name>` in `dca-archunit.properties` resolves, matching `dca-archunit`'s `FrameworkAnnotations.preset(name)`. Names are compared case-insensitively.  Unlike the Java library this has no provider SPI yet: a framework without a preset here is configured in code with a `with` expression on `None`. |
| `role` | `(empty)` | Whether a role is configured (non-blank). |
| `ToString` | `(empty)` |  |

.NET has no injectable stereotype attribute; the Java rules that depend on one have no .NET reading and are listed as not applicable in the rule catalog.

## See also

- [DcaArchitecture](/reference/architecture.md)

## Evidence slices

- [Overview](/evidence/reference/layout/overview.md)
- [Settings and defaults (.NET)](/evidence/reference/layout/settings-and-defaults-net.md)
- [Third-party namespaces the domain may depend on (.NET default)](/evidence/reference/layout/third-party-namespaces-the-domain-may-depend-on-net-default.md)
- [Building-block namespace constants (.NET)](/evidence/reference/layout/building-block-namespace-constants-net.md)
- [Derived namespaces and patterns (.NET)](/evidence/reference/layout/derived-namespaces-and-patterns-net.md)
- [Framework types the rules look for (.NET, `FrameworkTypes.AspNetCore()`)](/evidence/reference/layout/framework-types-the-rules-look-for-net-frameworktypes-aspnetcore.md)
