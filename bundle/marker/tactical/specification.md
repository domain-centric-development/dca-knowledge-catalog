---
type: Marker
title: "Specification<T>"
category: tactical
kind: interface
signature: "public interface Specification<T>"
package: dev.domaincentric.dca.buildingblocks.ddd.tactical
generics: T
methods: ["boolean isSatisfiedBy(T candidate)", "default Specification<T> and(Specification<T> other)", "default Specification<T> or(Specification<T> other)", "default Specification<T> not()", "static <T> Specification<T> allOf(List<? extends Specification<T>> operands)", "static <T> Specification<T> anyOf(List<? extends Specification<T>> operands)"]
resource: dca-java/dca-building-blocks/src/main/java/dev/domaincentric/dca/buildingblocks/ddd/tactical/Specification.java
tags: [tactical, marker]
---

Marker interface for Specifications.

Specifications express business rules as first-class objects. They test whether an object
satisfies certain criteria and can be combined to create complex business rules.

**Use Cases:**

- Validating whether an object meets certain criteria
- Selecting objects from a collection
- Specifying how to create objects that fulfill requirements

**Characteristics:**

- Immutable value objects
- Combinable (AND, OR, NOT operations)
- Express business rules in the Ubiquitous Language
- Carries no container stereotype - a specification is a value object
- Part of the domain model

**Example:**

```java
public final class ProductAvailabilitySpecification implements Specification<Product> {
  @Override
  public boolean isSatisfiedBy(Product product) {
    return product.isAvailable();
  }
}

Specification<Product> sellable =
    new ProductAvailabilitySpecification().and(new PricedSpecification().not());
```

**Combinators:** `and(Specification)`, `or(Specification)`, `not()`,
`allOf(List)` and `anyOf(List)` build the `CompositeSpecification` types
`AndSpecification`, `OrSpecification`, `NotSpecification`, `AllOfSpecification` and `AnyOfSpecification`. They are generic, carry no domain meaning and
are inspectable data, so a domain model never declares its own.

**Translation:** a specification exists so an outgoing adapter can translate it into a
query. The adapter walks the tree — the composites generically, each leaf type by a mapping it
owns — and refuses a leaf it cannot translate. A leaf is therefore a domain type whose state is
values (value objects, ids), never a lambda: a lambda cannot reach the database. The building
blocks offer no lambda-based factory.

**Pattern:** the interface is generic in the candidate type; `isSatisfiedBy(Object)`
evaluates the specification for one candidate.

**References:**

- Eric Evans' Domain-Driven Design (2003), Chapter 9: "Specification"
- Martin Fowler's Specifications
Pattern

## Related mentions in guides (heuristic)

- [Cutting the domain model](/guide/package-structure/cutting-the-domain-model.md)
- [A specification as a query](/guide/repository-vs-store/a-specification-as-a-query.md)
