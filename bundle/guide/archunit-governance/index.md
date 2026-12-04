# archunit-governance

- [Additional Resources](additional-resources.md) — 1. Add ArchUnit dependency to your project
- [Adoption Path (Tiers)](adoption-path-tiers.md) — Introduce rules in tiers, ordered by how statically verifiable and how settled each rule is — not all at once.
- [Best Practices](best-practices.md) — Create separate test classes for different rule categories:
- [Catalog kinds and retired identities (2026-09-09)](catalog-kinds-and-retired-identities-2026-09-09.md) — Catalog entries distinguish enforced rules from informational diagnostics: LAY-001, STR-001, STR-010, MAP-013,
- [CI/CD Integration](ci-cd-integration.md) — ArchUnit tests run automatically with:
- [Common Pitfalls and Solutions](common-pitfalls-and-solutions.md) — @AnalyzeClasses(
- [Complete Test Suites](complete-test-suites.md) — package com.company.project.architecture;
- [Context-Specific Rule Sets](context-specific-rule-sets.md) — Not every bounded context warrants the full rule set. A core context with a rich domain model benefits from all tacti...
- [Core Rule Categories](core-rule-categories.md) — Each category below corresponds to one or more rule sets of the library (`layered`/`onion`, `hexagonal`,
- [Introduction](introduction.md) — 1. **Prevents Architectural Drift** - Rules enforced automatically on every build
- [Setup and Configuration](setup-and-configuration.md) — The DCA rules ship as a library — `dev.domaincentric:dca-archunit` — pinned to the building blocks
- [Table of Contents](table-of-contents.md) — 1. Introduction
- [The Rule Suite's Output](the-rule-suite-s-output.md) — A test report says that a rule failed; it does not say, in a form a tool can rely on, which rule,
- [Tuning the Rule Catalog](tuning-the-rule-catalog.md) — Whether the rules are hand-written or come from a rule library, a team adopting them on an existing
