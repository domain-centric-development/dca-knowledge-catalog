---
type: Reference
title: DOMAIN LAYER RULES — Domain Model Cut Rules
tags: [reference]
evidence_for: "/guide/rules/domain-layer-rules.md#domain-model-cut-rules"
---

[Full node and context](/guide/rules/domain-layer-rules.md#domain-model-cut-rules). This is an evidence excerpt; retain the parent selection and caveats.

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
