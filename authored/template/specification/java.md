---
type: Template
title: "Specification skeleton (business rule as a first-class object) — Java"
parent: /template/specification.md
tags: [template, domain, specification]
review: draft
owner: DCA catalog maintainers
evidence: [/marker/tactical/specification.md, /rule/advanced/dca-adv-017.md, /rule/advanced/dca-adv-018.md, /guide/elements.md, /guide/quick-reference/framework-annotations.md, /guide/spring-modulith/shared-kernel-in-spring-modulith.md]
applies_to: [java]
framework: [framework-neutral]
---

The Java code of [Specification skeleton (business rule as a first-class object)](/template/specification.md). The prose, the evidence and what
governs it stay in that node; this file carries the skeleton only.

## `{Name}Specification.java` — specification (domain layer)

```java
package {basePackage}.{context}.domain.model.{aggregate};

import dev.domaincentric.dca.buildingblocks.ddd.tactical.Specification;

/**
 * {Business rule phrased in the ubiquitous language}, e.g. "an order is eligible
 * for express shipping". Immutable and framework-free.
 */
public final class {Name}Specification implements Specification<{T}> {

    private final {Criterion} criterion;

    public {Name}Specification(final {Criterion} criterion) {
        this.criterion = criterion;
    }

    @Override
    public boolean isSatisfiedBy(final {T} candidate) {
        // express the business rule against the candidate's domain state
        return /* rule */;
    }
}
```

The class is `final`, immutable (only `final` fields set in the constructor), and
holds no framework dependency. It phrases the rule in domain terms — a reader
knows *what* it checks from the name alone.

## Combining specifications

The combinators come from the building blocks — never write `AndSpecification` and friends yourself. They are
immutable records holding their operands, so an adapter can walk them:

```java
Specification<{T}> rule = new {Name}Specification(criterion)
        .and(new {Other}Specification(value).not())
        .or(Specification.anyOf(List.of(first, second)));
```

## Translating in the outgoing adapter

A port method may take the specification (`List<{T}> findAll(Specification<{T}> spec)`); its adapter translates the
tree — the composites generically, each leaf type by a mapping it owns — and refuses a leaf it cannot translate:

```java
private String toPredicate(final Specification<{T}> spec) {
    if (spec instanceof AndSpecification<{T}> s) return "(" + toPredicate(s.left()) + " AND " + toPredicate(s.right()) + ")";
    if (spec instanceof OrSpecification<{T}> s) return "(" + toPredicate(s.left()) + " OR " + toPredicate(s.right()) + ")";
    if (spec instanceof NotSpecification<{T}> s) return "NOT " + toPredicate(s.negated());
    // AllOfSpecification / AnyOfSpecification: join s.operands() with AND / OR; empty → TRUE / FALSE
    if (spec instanceof {Name}Specification s) return /* the leaf's predicate from its values */;
    throw new {Untranslatable}Exception(spec); // never load everything and filter in memory
}
```

`isSatisfiedBy` stays for a candidate already in hand. When the question is only "which stored objects match" and
the rule has no domain name, that is a plain repository query, not a specification — see the decision link.
