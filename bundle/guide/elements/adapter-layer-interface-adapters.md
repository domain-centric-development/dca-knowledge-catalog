---
type: Section
title: "Adapter Layer (Interface Adapters)"
chapter: Elements
source: guide
resource: dca-guide/architecture/elements.md
tags: [guide, section]
---

### Input Adapters (Driving/Primary)
- **Controller** - Handles HTTP/framework requests
- **Event Consumer** - Handles external events/messages
- **CLI Handler** - Command-line interface
- **GraphQL Resolver** - GraphQL query/mutation handler
- **Scheduled Job** - Time-triggered operations

### Output Adapters (Driven/Secondary)
- **Repository Adapter** - Persistence implementation
- **Event Publisher Adapter** - Event publishing implementation
- **External API Client** - Third-party service integration
- **Presenter** - Formats use case output for external world
- **Domain Gateway Adapter** - Implements a read-only domain gateway; may read through output ports (a repository, a neighbour context's `api/`)

### Adapter Components
- **Mapper** - Translation between layers
- **DTO** - Data transfer across boundaries
- **View Model** - Presentation data structure
- **Database Entity** - ORM/persistence model
- **Integration Event** - DTO representing domain event for cross-context communication
- **Event Mapper** - Converts domain events to/from integration events
- **Anti-Corruption Layer (ACL)** - Protects domain from external event formats

## Related mentions (heuristic)

- [Repository<T, ID>](/marker/port-out/repository.md)
