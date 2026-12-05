---
type: Reference
title: DOMAIN LAYER RULES — Domain Gateway Rules
tags: [reference]
evidence_for: "/guide/rules/domain-layer-rules.md#domain-gateway-rules"
---

[Full node and context](/guide/rules/domain-layer-rules.md#domain-gateway-rules). This is an evidence excerpt; retain the parent selection and caveats.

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
