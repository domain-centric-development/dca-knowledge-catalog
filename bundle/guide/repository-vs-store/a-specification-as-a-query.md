---
type: Section
title: A specification as a query
chapter: Repository vs. Store
source: guide
resource: dca-guide/architecture/repository-vs-store.md
tags: [guide, section]
---

A specification exists so a port can be asked for what matches it. A repository or store method may take a
`Specification<T>` parameter (`findAll(Specification<Order> spec)`); the use case builds the specification in the
language of the domain and never sees a query.

- **The domain declares the specifications.** Each leaf is a type of its own whose state is values — value objects,
  ids, amounts — never a lambda: a lambda carries no data an adapter can read, so it cannot reach the database.
- **The building blocks combine them.** `and`, `or`, `not`, `allOf` and `anyOf` build immutable composite types that
  hold their operands as data. A project writes no combinators of its own.
- **The outgoing adapter translates the tree.** It walks the composites generically and maps each leaf type to a
  predicate through a mapping it owns — the SQL, the criteria, the filter document live there and nowhere else.
- **A leaf it cannot translate is refused by name.** The adapter raises a named failure; it never falls back to
  loading every entry and filtering in memory. `isSatisfiedBy` stays for the candidate already in hand — a guard in
  the aggregate, a check in a use case, an in-memory adapter in a test.

```java
// domain: a leaf is data
public record OverdueSince(LocalDate date) implements Specification<Invoice> {
    public boolean isSatisfiedBy(Invoice invoice) { return invoice.dueDate().isBefore(date); }
}

// adapter: composites generically, each leaf by its own mapping
String toWhere(Specification<Invoice> spec) {
    if (spec instanceof AndSpecification<Invoice> s) return "(" + toWhere(s.left()) + " AND " + toWhere(s.right()) + ")";
    if (spec instanceof NotSpecification<Invoice> s) return "NOT " + toWhere(s.negated());
    // … OrSpecification, AllOfSpecification, AnyOfSpecification
    if (spec instanceof OverdueSince s) return "due_date < '" + s.date() + "'";
    throw new UntranslatableSpecificationException(spec);
}
```

## Related mentions (heuristic)

- [Specification<T>](/marker/tactical/specification.md)
