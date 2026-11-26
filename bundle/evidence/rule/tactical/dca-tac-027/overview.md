---
type: Reference
title: "Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter — Overview"
tags: [reference]
evidence_for: /rule/tactical/dca-tac-027.md
---

[Full node and context](/rule/tactical/dca-tac-027.md). This is an evidence excerpt; retain the parent selection and caveats.

# Aggregates, entities, values, factories and specifications receive a domain gateway only as a parameter

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Non-interface classes anywhere under scan assignable to the aggregate-root, entity, value, factory or specification role, abstract ones included; a class that is itself assignable to the domain-gateway role is not selected.

## Check

A type assignable to the domain-gateway role (by default DomainGateway of the building blocks) appears in none of these places: a field the class declares, static ones included, through its type, arrays or generic arguments; the return type of a method the class declares, generic arguments included; a method the class calls on another type whose raw return type is a gateway - a registry or locator lookup; a field of another type the class reads whose raw type is a gateway; a constructor of a gateway implementation the class calls. A gateway taken as a constructor or method parameter and the calls made on it pass - a constructor that keeps it in a field is reported for the field. Inherited fields are reported on the class that declares them. A domain service and the application may use the gateway freely. An empty selection passes.

## .NET reading

**Selection.** Non-interface types below the root namespace - classes, records and structs, abstract ones included - assignable to the aggregate-root, entity, value, factory or specification role, with their runtime type in the loaded assemblies; a type that is itself assignable to the domain-gateway role is not selected.

**Check.** A type assignable to the domain-gateway role (by default IDomainGateway of the building blocks) appears in none of these places: a field or property the type declares, static ones included, through its type, arrays or generic arguments; the return type of a method the type declares, generic arguments included; a method or property getter the type calls on another type whose return type is a gateway - a registry or locator lookup; a field of another type the type reads whose type is a gateway; a constructor of a gateway implementation the type calls. The compiler-generated types nested in it - a lambda's closure, an async method's state machine - count as the type. A gateway taken as a constructor or method parameter and the calls made on it pass - a constructor that keeps it in a field or property is reported for the member. Inherited members are reported on the type that declares them. A domain service and the application may use the gateway freely. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement AggregateRoot, Entity, Value or Factory, and specifications (types that implement Specification or whose name ends with Specification); a type that itself implements DomainGateway is not selected. Read: their fields, through generic arguments and the type's bounds, the return types of their methods, and the paths their method bodies use as values - expression paths, called functions, struct literals - a name the body binds (a parameter, a let, a closure or match binding) shadowing an item of the same name.

**Check.** A type that names a trait carrying the DomainGateway role, or a type that implements one, appears in none of these places: a field; the return type of a method; a function or an associated function the body calls whose declared return type names a gateway - a registry or locator - an associated function of a trait included, called through the trait's path, <T as Trait>::f or a generic parameter bounded by the trait; a field the body reads from another value (ctx.rates, self.context.rates) whose type is known - a parameter or a local with its type written out, or a field of self - when that value's struct holds a gateway in the field; a static or a const the body reads whose type names a gateway; an implementation the body constructs (a struct literal, a unit or tuple struct, an associated function of the implementation). A gateway taken as a method parameter and the calls made on it pass. A domain service and the application may use the gateway freely. The model is synchronous (DCA-ONI-004): it can call only a gateway whose methods are synchronous - a hasher, a converter; an asynchronous gateway is awaited by a domain service, which hands the model the answer. Not seen: a method called on a value that returns a gateway, a field read from a value whose type is not written out (an unannotated local, a return value, a closure parameter) or from a generic parameter, a trait function whose return type names the gateway only through an associated type, and a gateway hidden behind a type alias.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-027",
        "Aggregates, entities, values, factories and specifications receive a domain gateway"
            + " only as a parameter",
        "A domain gateway only reads: it supplies a fact the model does not hold or a"
            + " computation bound to a technology. A model method that needs it takes it as a"
            + " parameter, so the dependency stands in the signature and the caller - a domain"
            + " service or the use case - decides which implementation answers. A gateway held"
            + " in a field makes the model stateful towards the outside and survives into every"
            + " later call; a gateway looked up from a registry or built in place is a hidden"
            + " dependency no signature shows. The service-locator form - a static registry the"
            + " model asks for its services - is the one this rule rejects",
        arch -> {
          DcaMarkers markers = arch.layout().markers();
          DescribedPredicate<JavaClass> gateway = markers.is("domainGateway");
          Predicate<JavaClass> isGateway = c -> gateway.test(c.getBaseComponentType());
          List<String> violations = new ArrayList<>();
          for (JavaClass type :
              classesMatching(
                  arch,
                  c ->
                      !c.isInterface()
                          && !gateway.test(c)
                          && GATEWAY_FREE_ROLES.stream()
                              .anyMatch(role -> markers.is(role).test(c)))) {
            for (JavaField field : type.getFields()) {
              TypeInspection.involvedTypes(field, type).stream()
                  .filter(isGateway)
                  .findFirst()
                  .ifPresent(
                      involved ->
                          violations.add(
                              fieldDescription(type, field, involved)
                                  + " - a held domain gateway"));
            }
            for (JavaMethod method : type.getMethods()) {
              if (TypeInspection.involvedTypes(method.getReturnType()).stream()
                  .anyMatch(isGateway)) {
                violations.add(
                    type.getName()
                        + "."
                        + method.getName()
                        + "() returns a domain gateway - a locator for its callers");
              }
            }
            type.getMethodCallsFromSelf().stream()
                .filter(call -> !isGateway.test(call.getTargetOwner()))
                .filter(call -> isGateway.test(call.getTarget().getRawReturnType()))
                .map(
                    call ->
                        call.getOrigin().getFullName()
                            + " obtains a domain gateway from "
                            + call.getTargetOwner().getName()
                            + "."
                            + call.getName()
                            + "()")
                .forEach(violations::add);
            type.getFieldAccessesFromSelf().stream()
                .filter(access -> !access.getTargetOwner().equals(type))
                .filter(access -> isGateway.test(access.getTarget().getRawType()))
                .map(
                    access ->
                        access.getOrigin().getFullName()
                            + " obtains a domain gateway from the field "
                            + access.getTargetOwner().getName()
                            + "."
                            + access.getName())
                .forEach(violations::add);
            type.getConstructorCallsFromSelf().stream()
                .filter(call -> gateway.test(call.getTargetOwner()))
                .map(
                    call ->
                        call.getOrigin().getFullName()
                            + " constructs the domain gateway "
                            + call.getTargetOwner().getName())
                .forEach(violations::add);
          }
          fail(
              "Aggregates, entities, values, factories and specifications must receive a"
                  + " domain gateway only as a method parameter - never hold it, look it up or"
                  + " build it.",
              violations.stream().distinct().sorted().toList());
        })
    .experimental()
    .selecting(
        "Non-interface classes anywhere under scan assignable to the aggregate-root, entity,"
            + " value, factory or specification role, abstract ones included; a class that is"
            + " itself assignable to the domain-gateway role is not selected.")
    .checking(
        "A type assignable to the domain-gateway role (by default DomainGateway of the"
            + " building blocks) appears in none of these places: a field the class declares,"
            + " static ones included, through its type, arrays or generic arguments; the"
            + " return type of a method the class declares, generic arguments included; a"
            + " method the class calls on another type whose raw return type is a gateway - a"
            + " registry or locator lookup; a field of another type the class reads whose raw"
            + " type is a gateway; a constructor of a gateway implementation the class calls. A"
            + " gateway taken as a constructor or method parameter and the calls made on it"
            + " pass - a constructor that keeps it in a field is reported for the field."
            + " Inherited fields are reported on the class that declares them. A domain service"
            + " and the application may use the gateway freely. An empty selection passes.",
        "take the gateway as a parameter of the method that needs it, and let the domain"
            + " service or the use case pass it in")
```

## Helpers
