---
type: Reference
title: DOMAIN LAYER RULES — Domain Gateway Rules
tags: [reference]
evidence_for: "/guide/rules/domain-layer-rules.md#domain-gateway-rules"
---

[Full node and context](/guide/rules/domain-layer-rules.md#domain-gateway-rules). This is an evidence excerpt; retain the parent selection and caveats.

### Domain Gateway Rules
- A domain gateway is an interface in the domain layer, implemented by an outgoing adapter. It supplies a fact the
  model does not hold or a computation bound to a technology, and never writes to the outside
- **The model receives a domain gateway only as a parameter.** A domain service or the use case calls the gateway,
  or passes it to the model method that needs it — `Account.register(..., hasher)`. An aggregate, an entity, a value,
  a factory or a specification never holds one in a field, never looks one up from a registry and never builds an
  implementation: the dependency stays in the signature, and the model keeps no reference to the outside between
  two calls. A registry the model asks for its services is the service-locator form DCA leaves out (`DCA-TAC-027`,
  experimental)
