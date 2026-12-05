---
type: Section
title: Domain Gateway
chapter: Repository vs. Store
source: guide
resource: dca-guide/architecture/repository-vs-store.md
tags: [guide, section]
---

Neither a repository nor a store, and not an output port: a read-only interface in the domain layer, implemented by an outgoing adapter. By default the use case reads facts through output ports and passes them as parameters; a domain service receives a gateway only when the facts are too many to load up front or which facts are needed is known only during the computation. Its adapter may read through output ports — a repository, a neighbour context's `api/`. It is the read-only alternative to a repository in the domain, so no write happens there unnoticed.
