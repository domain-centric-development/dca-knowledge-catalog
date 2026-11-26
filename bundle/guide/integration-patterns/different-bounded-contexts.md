---
type: Section
title: Different Bounded Contexts
chapter: Integration Patterns
source: guide
resource: dca-guide/architecture/integration-patterns.md
tags: [guide, section]
---

- Anti-Corruption Layer for external models
- Open Host Service for synchronous queries — read-only; where contexts must keep running apart, only for a model
  that changes seldom (a profile, a published specification); what changes often travels as events
- Domain events via message broker
- REST API with DTOs
- Shared Kernel (minimal, coordinated)
