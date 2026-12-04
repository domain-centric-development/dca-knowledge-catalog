---
type: Reference
title: An output port that serves unrelated concepts is two ports — Overview
tags: [reference]
evidence_for: /rule/hexagonal/dca-hex-022.md
---

[Full node and context](/rule/hexagonal/dca-hex-022.md). This is an evidence excerpt; retain the parent selection and caveats.

# An output port that serves unrelated concepts is two ports

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Every interface anywhere under scan assignable to the output-port role - repositories, stores, gateways, event publishers and every other output port alike - with its methods, inherited ones included, generic type parameters of its supertypes resolved; static methods and the vocabulary's own interfaces are not selected. The domain types of a method are the types its parameters and its return type name, unwrapped from generic containers and arrays, that sit in the domain layer or carry an aggregate-root, owned, entity, value, id, domain-event or specification role; primitives, strings, JDK and framework types and the vocabulary's own types are none.

## Check

The methods of each port, linked when their signatures share a domain type, form at most one connected group. A port with one method passes; a method whose signature names no domain type is in no group, it neither links nor splits; overloads naming the same type are linked; a parameterless method naming identities only - the implementation's own identity - is in no group; a first-class collection (a type whose fields hold exactly one other domain type, in a collection or an array) names its element type too. Whether the one group is one purpose, and whether the port mirrors one implementation, is not checked - that is for the review.

## .NET reading

**Selection.** Every interface in the loaded assemblies assignable to the output-port role - repositories, stores, gateways, event publishers and every other output port alike - with its methods, the methods of the interfaces it extends included with their type arguments; property getters count as methods by their return type. The vocabulary's own interfaces are not selected. The domain types of a method are the types its parameters and its return type name, unwrapped from generic containers such as Task, IEnumerable or a result type, arrays and nullables, that sit in the domain layer or carry an aggregate-root, owned, entity, value, id, domain-event or specification role; primitives, strings, BCL and framework types and the vocabulary's own types are none.

**Check.** The methods of each port, linked when their signatures share a domain type, form at most one connected group. A port with one method passes; a method whose signature names no domain type is in no group, it neither links nor splits; overloads naming the same type are linked; a parameterless method naming identities only - the implementation's own identity - is in no group; a first-class collection (a type whose fields hold exactly one other domain type, in a collection or an array) names its element type too. Whether the one group is one purpose, and whether the port mirrors one implementation, is not checked - that is for the review.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Every trait of the workspace that carries the output-port role, the building blocks' own excluded, with the methods it declares. The domain types of a method are the structs and enums its parameters and its return type name - through Option, Result, Vec, references and every other generic argument - that sit in a domain crate or carry the AggregateRoot, Owned, Entity, Value, Id, DomainEvent or Specification role; primitives, String, std and other external types and the building blocks' types are none. A method of a supertrait is not read. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** The methods of each trait, linked when their signatures share a domain type, form at most one connected group. A port with one method passes; a method whose signature names no domain type is in no group, it neither links nor splits, nor does a method without parameters whose signature names identities only - the Id role, the implementation's own identity. A first-class collection - a type whose fields name exactly one other domain type, held in a Vec, VecDeque, LinkedList, BTreeSet, HashSet, BinaryHeap, slice or array - names its element type too. Rust has no overloads. Whether the one group is one purpose, and whether the port mirrors one implementation, is not checked - that is for the review.

## Implementation

```java
DcaRule.check(
        "DCA-HEX-022",
        "An output port that serves unrelated concepts is two ports",
        "An output port is one conversation the application holds with the outside - one"
            + " aggregate's persistence or one external capability. When its methods fall into"
            + " groups whose signatures share no domain type, the port serves unrelated"
            + " concepts: each group changes for its own concept, every adapter implements"
            + " both, and every caller depends on a concept it does not use. The size of the"
            + " port is not the signal; the concepts its signatures name are",
        arch -> {
          DescribedPredicate<JavaClass> outputPort = arch.layout().markers().is("outputPort");
          DescribedPredicate<JavaClass> domainType = domainType(arch);
          java.util.Set<String> vocabulary = vocabularyPackages(arch.layout().markers());
          List<String> violations = new ArrayList<>();
          arch.classes().stream()
              .filter(c -> c.isInterface() && outputPort.test(c))
              .filter(c -> !vocabulary.contains(c.getPackageName()))
              .sorted(java.util.Comparator.comparing(JavaClass::getName))
              .forEach(
                  port -> {
                    List<String> groups =
                        conceptGroups(
                            signatureTypes(
                                port,
                                domainType,
                                arch.layout().markers().is("id"),
                                vocabulary));
                    if (groups.size() > 1) {
                      violations.add(
                          port.getName()
                              + " has "
                              + groups.size()
                              + " method groups that share no domain type: "
                              + String.join("; ", groups));
                    }
                  });
          if (!violations.isEmpty()) {
            throw new DcaRuleViolation(
                "An output port that serves unrelated concepts is two ports. Fix: split the"
                    + " port along the groups, one port per concept, each named for it.",
                violations);
          }
        })
    .experimental()
    .selecting(
        "Every interface anywhere under scan assignable to the output-port role -"
            + " repositories, stores, gateways, event publishers and every other output port"
            + " alike - with its methods, inherited ones included, generic type parameters of"
            + " its supertypes resolved; static methods and the vocabulary's own interfaces"
            + " are not selected. The domain types of a method are the types its parameters"
            + " and its return type name, unwrapped from generic containers and arrays, that"
            + " sit in the domain layer or carry an aggregate-root, owned, entity, value, id,"
            + " domain-event or specification role; primitives, strings, JDK and framework"
            + " types and the vocabulary's own types are none.")
    .checking(
        "The methods of each port, linked when their signatures share a domain type, form at"
            + " most one connected group. A port with one method passes; a method whose"
            + " signature names no domain type is in no group, it neither links nor splits;"
            + " overloads naming the same type are linked; a parameterless method naming"
            + " identities only - the implementation's own identity - is in no group; a"
            + " first-class collection (a type whose fields hold exactly one other domain"
            + " type, in a collection or an array) names its element type too. Whether the one group is one"
            + " purpose, and whether the port mirrors one implementation, is not checked -"
            + " that is for the review.",
        "split the port along the groups, one port per concept, each named for it")
```

## Helpers
