---
type: Reference
title: "Diagnostic: failures that carry display data or objects instead of ids and figures — Overview"
tags: [reference]
evidence_for: /rule/errors/dca-err-007.md
---

[Full node and context](/rule/errors/dca-err-007.md). This is an evidence excerpt; retain the parent selection and caveats.

# Diagnostic: failures that carry display data or objects instead of ids and figures

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Concrete project classes assignable to DomainException or PortException - the building blocks' own types excluded - and their instance fields, inherited ones declared in project classes included.

## Check

Informational diagnostic only: lists every field that involves - through its raw type or a type argument - a plain string, an aggregate or entity, or any other type that is neither assignable to the id or value role, nor a number, a primitive, an enum or a date and time type of the platform, and never fails. Container types such as lists are looked through. The message the base type carries is not a field of the project's failure and is not listed. A string that holds a code rather than display text is listed as well: the type does not tell the two apart, and the remedy is a typed value for the code.

## .NET reading

**Selection.** The project's own types below DomainException or PortException, with their runtime type in the loaded assemblies, and the instance fields they and their project base types declare - the backing fields of auto-properties included.

**Check.** Informational diagnostic only: lists a field whose type is a plain string, or is assignable to IAggregateRoot or IEntity - directly, as an array element or as a generic type argument - and never fails. Ids, values, numbers and every other type pass. A string that holds a code rather than display text is listed as well: the type does not tell the two apart, and the remedy is a typed value for the code.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (source-test).

**Selection.** Types that implement DomainFailure or a port failure, their fields and variant fields.

**Check.** Informational - lists every field that involves - through its own type or a generic argument, references, slices, arrays, tuples and std's containers and smart pointers (Option, Vec, VecDeque, LinkedList, HashMap, BTreeMap, HashSet, BTreeSet, Box, Rc, Arc, Cow) looked through - a plain string (String, str), a type that implements AggregateRoot or Entity, or any other type that is neither an Id or Value, a number, bool or char, an enum, a time type [workspace.metadata.dca] timestamp-types lists, nor the cause it wraps (a type with a failure role, an error type, a type named Error such as std::io::Error, a trait object or impl bounded by Error such as Box<dyn std::error::Error + Send + Sync>, the building blocks' PortError), nor a Duration - and never fails. A Vec<u8> passes as Java's list of numbers does; a bare Uuid and any other trait object are listed.

## Implementation

```java
DcaRule.informational(
        "DCA-ERR-007",
        "Diagnostic: failures that carry display data or objects instead of ids and figures",
        "A failure carries ids and figures, never what a page shows. Its fields are the typed"
            + " identities and the values the rule compared; a name or a description of the"
            + " thing an id refers to is resolved by the translation site through the queries"
            + " it already has. A failure that carries the name decides for every surface what"
            + " it shows, and one that carries an aggregate or an entity hands the model out"
            + " through the error path",
        arch -> {
          List<String> observed = new ArrayList<>();
          DcaMarkers markers = arch.layout().markers();
          for (JavaClass failure : arch.classes()) {
            if (failure.isInterface() || !isProjectException(failure, markers)) {
              continue;
            }
            for (JavaField field : TypeInspection.instanceFields(failure)) {
              JavaClass owner = field.getOwner();
              if (field.getModifiers().contains(JavaModifier.SYNTHETIC)
                  || owner.getPackageName().startsWith("java.")
                  || markers.declaresTypesIn(owner.getPackageName())) {
                continue;
              }
              for (JavaClass involved : TypeInspection.involvedTypes(field, failure)) {
                String finding = fieldFinding(involved, arch);
                if (finding != null) {
                  observed.add(
                      failure.getName()
                          + "."
                          + field.getName()
                          + " is "
                          + finding
                          + " ("
                          + involved.getSimpleName()
                          + ") - carry the id or the figure the rule compared");
                }
              }
            }
          }
          return observed;
        })
    .experimental()
    .selecting(
        "Concrete project classes assignable to DomainException or PortException - the"
            + " building blocks' own types excluded - and their instance fields, inherited"
            + " ones declared in project classes included.")
    .checking(
        "Informational diagnostic only: lists every field that involves - through its raw type"
            + " or a type argument - a plain string, an aggregate or entity, or any other type"
            + " that is neither assignable to the id or value role, nor a number, a primitive,"
            + " an enum or a date and time type of the platform, and never fails. Container"
            + " types such as lists are looked through. The message the base type carries is"
            + " not a field of the project's failure and is not listed. A string that holds a"
            + " code rather than display text is listed as well: the type does not tell the"
            + " two apart, and the remedy is a typed value for the code.")
```

## Helpers
