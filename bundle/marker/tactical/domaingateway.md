---
type: Marker
title: DomainGateway
category: tactical
kind: interface
signature: public interface DomainGateway
package: dev.domaincentric.dca.buildingblocks.ddd.tactical
resource: dca-java/dca-building-blocks/src/main/java/dev/domaincentric/dca/buildingblocks/ddd/tactical/DomainGateway.java
tags: [tactical, marker]
---

Marker interface for Domain Gateways.

A Domain Gateway is an interface declared in the **domain layer** through which the domain
obtains facts it does not hold, or delegates a technology-bound computation, without coupling the
domain to framework or infrastructure types. The implementation lives outside the domain
(typically in an outgoing adapter), but the contract is owned by the domain and expressed in
domain language.

**Who calls it.** A domain service, the application (a use case), or a model method that
receives the gateway as a parameter. The aggregate, entity, value object, factory or
specification that needs it takes it in the signature of the method that needs it, and the domain
service or the use case passes it in. It never holds a gateway in a field, never looks one up
from a registry and never builds an implementation itself: the dependency stays visible in the
signature, and the model keeps no reference to the outside between two calls.

**It never writes to the outside.** A gateway enriches the model with information so that
the model can decide; it does not change the state of any external system. Persisting, sending,
publishing and calling a remote operation that has an effect are the application's business,
through an output port. A computation that touches nothing outside the process — hashing a
password, converting a currency with a supplied rate — is a gateway, because no external state
changes.

**How it differs from related concepts:**

- **vs Domain Service** — A `DomainService` contains pure domain logic; both
interface and implementation live in the domain layer (framework-free). A Domain Gateway is
a *port* to the outside world; only the interface is in the domain.
- **vs Output Port** — An Output Port (see `OutputPort`) lives in the application
layer and is used by use cases. A Domain Gateway lives in the domain layer and is used by
domain services, by use cases and by the model method it is passed to, to obtain the facts
an invariant needs.
- **vs Repository** — A Repository persists and reconstitutes aggregates. A Domain Gateway
exposes external capability (cryptography, availability check, geocoding, …).

**Characteristics:**

- Interface in the domain layer (`{context`/domain/gateway/})
- No framework dependencies in the interface
- Implementation in the outgoing adapter layer
- Called by a domain service, by the application, or by a model method that receives it as a
parameter; never held in a field or looked up by the model
- Read-only towards the outside: no external state is created, changed or removed

**Example use cases:**

- Password hashing: the use case passes a `PasswordHasher` to `Account.register(..., hasher)`, which hashes the password through it
- Availability check: a domain service asks the gateway and passes the answer to `Order.confirm(...)`
- Tax rate lookup: the use case looks up the rate and hands it to the aggregate that computes
the totals

**Reference:** The pattern starts from Vaughn Vernon's IDDD (2013) sample code (`iddd_identityaccess`, an `EncryptionService` reached via the `DomainRegistry`),
generalized as a typed marker rather than a service locator. Where the sample's `User`
aggregate asks the `DomainRegistry` for the service, DCA passes the gateway in as a
parameter: no registry, no hidden dependency.

## Related mentions in guides (heuristic)

- [Approach 1: DomainGateway Pattern](/guide/domain-services-with-data-dependencies/approach-1-domaingateway-pattern.md)
- [ArchUnit Governance](/guide/domain-services-with-data-dependencies/archunit-governance.md)
- [Domain Gateway](/guide/repository-vs-store/domain-gateway.md)
- [DOMAIN LAYER RULES](/guide/rules/domain-layer-rules.md)
