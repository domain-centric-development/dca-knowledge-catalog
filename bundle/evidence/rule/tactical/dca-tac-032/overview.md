---
type: Reference
title: A domain event lives in the package of the aggregate that raises it — Overview
tags: [reference]
evidence_for: /rule/tactical/dca-tac-032.md
---

[Full node and context](/rule/tactical/dca-tac-032.md). This is an evidence excerpt; retain the parent selection and caveats.

# A domain event lives in the package of the aggregate that raises it

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Concrete classes assignable to the domain-event role that the layout places in a domain layer, wherever in that layer they sit.

## Check

An aggregate package raises an event when one of its classes - nested classes included - calls a constructor of the event or a static method of the event that returns it; calls inside the event itself do not count, and only aggregate packages of the event's own model package count. Raised by one aggregate package, the event sits in it or below it; raised by two or more, it is reported; raised by none - built only by a domain service, say - it is not checked. An empty selection passes.

## .NET reading

**Selection.** Concrete types assignable to the domain-event role that the layout places in a domain layer, with their runtime type in the loaded assemblies.

**Check.** An event is raised by an aggregate package when a type there - its nested types, closures and state machines included - constructs it: a newobj of one of its constructors in the IL, or a call of a static method of the event that returns it. Constructions inside the event type itself do not count, and only aggregate packages of the event's own model package count. Raised by one aggregate package, the event sits in that package or below it; raised by two or more, it is reported; raised by none - only a domain service builds it, say - it is not checked and left to review. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement DomainEvent at the model level of a domain crate or below it (see DCA-TAC-028). The raisers are the items of the aggregate modules of the same crate: an item raises an event it constructs - a struct literal, a unit or tuple struct or a tuple-variant constructor (Event(..), Event::Variant(..), Event::Variant), or a call of an associated function of the event (Event::f(..)), read through resolved paths, the arguments of the std macros the suite reads included. Constructions in the event's own declaration and impl blocks do not count.

**Check.** An event raised by the items of exactly one aggregate module is declared in that module or below it; an event raised by the items of two or more aggregate modules is reported ("raised by the aggregates of several packages"); an event no aggregate module raises - only a domain service builds it, say - is not checked and left to review. Not seen: an event built through a generic parameter, a function outside the workspace or a macro the suite does not read. An empty selection passes.

## Implementation

```java
DcaRule.check(
        "DCA-TAC-032",
        "A domain event lives in the package of the aggregate that raises it",
        "The aggregate whose state change the event records owns it; the event sits beside the"
            + " root that raises it, so the aggregate package shows what the aggregate does and"
            + " what it announces. An event raised by two aggregates is two facts under one name",
        arch -> {
          ModelPackages cut = new ModelPackages(arch);
          DcaMarkers markers = arch.layout().markers();
          List<String> violations = new ArrayList<>();
          for (JavaClass event :
              classesMatching(
                  arch,
                  c ->
                      markers.is("domainEvent").test(c)
                          && !c.isInterface()
                          && !c.getModifiers().contains(JavaModifier.ABSTRACT)
                          && cut.modelPackageOfLayer(c).isPresent())) {
            String model = cut.modelPackageOfLayer(event).orElseThrow();
            java.util.Set<String> raisers = new java.util.TreeSet<>();
            java.util.stream.Stream.concat(
                    event.getConstructorCallsToSelf().stream().map(c -> c.getOriginOwner()),
                    event.getMethodCallsToSelf().stream()
                        .filter(
                            c ->
                                c.getTarget()
                                    .resolveMember()
                                    .map(
                                        m ->
                                            m.getModifiers().contains(JavaModifier.STATIC)
                                                && m.getRawReturnType().equals(event))
                                    .orElse(false))
                        .map(c -> c.getOriginOwner()))
                .filter(origin -> !origin.equals(event))
                .forEach(
                    origin ->
                        cut.aggregatePackage(origin)
                            .filter(p -> p.startsWith(model + "."))
                            .ifPresent(raisers::add));
            if (raisers.size() > 1) {
              violations.add(
                  event.getName()
                      + " is raised by the aggregates of several packages: "
                      + String.join(", ", raisers));
            } else if (raisers.size() == 1) {
              String raiser = raisers.iterator().next();
              if (!ModelPackages.sitsIn(event, raiser)) {
                violations.add(
                    event.getName()
                        + " is raised by the aggregate in "
                        + raiser
                        + " but sits in "
                        + event.getPackageName());
              }
            }
          }
          fail(
              "Every domain event must live in the package of the aggregate that raises it.",
              violations.stream().sorted().toList());
        })
    .experimental()
    .selecting(
        "Concrete classes assignable to the domain-event role that the layout places in a"
            + " domain layer, wherever in that layer they sit.")
    .checking(
        "An aggregate package raises an event when one of its classes - nested classes"
            + " included - calls a constructor of the event or a static method of the event"
            + " that returns it; calls inside the event itself do"
            + " not count, and only aggregate packages of the event's own model package count."
            + " Raised by one aggregate package, the event sits in it or below it; raised by"
            + " two or more, it is reported; raised by none - built only by a domain service,"
            + " say - it is not checked. An empty selection passes.",
        "move the event into the package of the aggregate that raises it; an event two"
            + " aggregates raise is two events")
```

## Helpers
