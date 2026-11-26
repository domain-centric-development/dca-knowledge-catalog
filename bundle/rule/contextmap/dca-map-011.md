---
type: Rule
id: DCA-MAP-011
title: Cross-context dependencies on published interfaces require an Upstream declaration
rule: Every real dependency on a foreign api/ or events/ package is a context-map edge and must be declared as such.
constraint: Cross-context dependencies on published interfaces require an Upstream declaration.
selects: "Every ordered pair of two distinct packages carrying @BoundedContext, combined with each published sub-package of the layout (api, events), for which the source context declares no @Upstream with context() naming the target and via() containing that channel. PLANNED declarations count as declared."
checks: "No class below the source context's package depends on a class in the target context's channel sub-package or below. Dependencies on a foreign context's other packages (domain, application, adapter) are not reported by this rule."
enforced_by: "ContextMapRules#DCA-MAP-011"
status: enforced
maturity: released
rule_set: contextmap
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/ContextMapRules.java
tags: [contextmap, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/ContextMapRules.cs
---

# Cross-context dependencies on published interfaces require an Upstream declaration

## Selection

Every ordered pair of two distinct packages carrying @BoundedContext, combined with each published sub-package of the layout (api, events), for which the source context declares no @Upstream with context() naming the target and via() containing that channel. PLANNED declarations count as declared.

## Check

No class below the source context's package depends on a class in the target context's channel sub-package or below. Dependencies on a foreign context's other packages (domain, application, adapter) are not reported by this rule.

## .NET reading

**Selection.** Every ordered pair of two distinct namespaces carrying [BoundedContext], combined with each published segment of the layout (Api, Events), for which the source context declares no [Upstream] with Context naming the target and Via containing that channel. Planned declarations count as declared.

**Check.** No type below the source context's namespace depends on a type in the target context's channel namespace or below. Dependencies on a foreign context's other namespaces (Domain, Application, Adapter) are not reported by this rule.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a test, reformulated for Rust (graph-test, source-test).

**Selection.** Every normal Cargo dependency of a context's crate on another context's api or events crate, and every path its modules name into such a crate, with the channel the path lies in (the events crate: events; the api crate: api).

**Check.** The declaring crate of the source context carries an upstreams entry for the target context - for a path, one whose via names that channel. Planned entries count as declared. Dependencies on a foreign context's other crates are not reported by this rule. Paths are read from use declarations - those inside function bodies and blocks too, whose scope is approximated by the whole module - and from every other item, the arguments of vec!, matches!, assert!, assert_eq!, assert_ne!, debug_assert!, debug_assert_eq!, debug_assert_ne!, format!, write!, writeln!, print!, println!, eprint!, eprintln! and panic! parsed as expressions (and the pattern of matches!). Not seen: paths inside any other macro invocation, and arguments of those macros that do not parse as expressions.

## Implementation

```java
DcaRule.check(
        "DCA-MAP-011",
        "Cross-context dependencies on published interfaces require an Upstream declaration",
        "Every real dependency on a foreign api/ or events/ package is a context-map edge and must"
            + " be declared as such",
        arch -> {
          CollectedViolations violations = CollectedViolations.withoutHeader();
          List<String> contexts = arch.boundedContextPackages();
          for (String srcPkg : contexts) {
            String source = arch.contextName(srcPkg);
            Set<String> declared = declaredEdges(arch, srcPkg);
            for (String tgtPkg : contexts) {
              if (tgtPkg.equals(srcPkg)) {
                continue;
              }
              String target = arch.contextName(tgtPkg);
              for (String channel : arch.layout().publishedSubpackages()) {
                if (declared.contains(target + " :: " + channel)) {
                  continue;
                }
                violations.addAll(
                    noClasses()
                        .that()
                        .resideInAPackage(srcPkg + "..")
                        .should()
                        .dependOnClassesThat()
                        .resideInAPackage(tgtPkg + "." + channel + "..")
                        .allowEmptyShould(true),
                    arch.classes(),
                    "Context '"
                        + source
                        + "' depends on '"
                        + target
                        + " :: "
                        + channel
                        + "' without declaring it — add @Upstream(context = \""
                        + target
                        + "\", translation = ..., via = ...) to its package-info");
              }
            }
          }
          violations.throwIfAny();
        })
    .selecting(
        "Every ordered pair of two distinct packages carrying @BoundedContext,"
            + " combined with each published sub-package of the layout (api, events), for"
            + " which the source context declares no @Upstream with context() naming the"
            + " target and via() containing that channel. PLANNED declarations count as"
            + " declared.")
    .checking(
        "No class below the source context's package depends on a class in the"
            + " target context's channel sub-package or below. Dependencies on a foreign"
            + " context's other packages (domain, application, adapter) are not reported by"
            + " this rule.")
```

## Helpers

### `declaredEdges`

```java
/** All declared upstream edges of a context as "target :: channel" strings. */
  private static Set<String> declaredEdges(DcaArchitecture arch, String contextPackage) {
    Set<String> edges = new LinkedHashSet<>();
    for (Upstream u : arch.packageAnnotations(contextPackage, Upstream.class)) {
      for (Upstream.Consumes channel : u.via()) {
        edges.add(u.context() + " :: " + channelName(arch, channel));
      }
    }
    return edges;
  }
```

### `CollectedViolations.check`

```java
/** Evaluates every rule, then throws all their violations at once. */
  static void check(List<ArchRule> rules, JavaClasses classes) {
    CollectedViolations collected = withoutHeader();
    rules.forEach(rule -> collected.addAll(rule, classes));
    collected.throwIfAny();
  }
```

### `CollectedViolations.withoutHeader`

```java
/** A collector whose report is the bare list of violations. */
  static CollectedViolations withoutHeader() {
    return new CollectedViolations("");
  }
```

### `CollectedViolations.addAll`

```java
/**
   * Evaluates one ArchUnit rule and records each of its violation details, suffixed with the
   * explanation of what the rule was checking — the detail alone ({@code Class A depends on B})
   * does not say why that dependency is wrong.
   */
  void addAll(ArchRule rule, JavaClasses classes, String explanation) {
    for (String detail : rule.evaluate(classes).getFailureReport().getDetails()) {
      add(explanation.isEmpty() ? detail : detail + " - " + explanation);
    }
  }

/** Evaluates one ArchUnit rule and records its violation details as they are. */
  void addAll(ArchRule rule, JavaClasses classes) {
    addAll(rule, classes, "");
  }
```

### `CollectedViolations.throwIfAny`

```java
/**
   * Throws the collected violations as one {@link DcaRuleViolation}; nothing when there are none.
   */
  void throwIfAny() {
    if (!violations.isEmpty()) {
      throw new DcaRuleViolation(header, violations);
    }
  }
```

### `channelName`

```java
private static String channelName(DcaArchitecture arch, Upstream.Consumes channel) {
  return arch.layout().channelSubpackage(channel);
}
```

### `CollectedViolations.add`

```java
/** Records one violation. */
  void add(String violation) {
    violations.add(Objects.requireNonNull(violation, "violation"));
  }
```

### `CollectedViolations.isEmpty`

```java
boolean isEmpty() {
  return violations.isEmpty();
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `boundedContextPackages()`, `classes()`, `contextName()`, `layout()`, `packageAnnotations()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Check(
        "DCA-MAP-011",
        "Cross-context dependencies on published interfaces require an Upstream declaration",
        "Every real dependency on a foreign Api/ or Events/ namespace is a context-map edge and must be declared as such",
        arch =>
        {
            var violations = new List<string>();
            var contexts = arch.BoundedContextNamespaces;
            foreach (var srcNs in contexts)
            {
                var source = ShortName(arch, srcNs);
                var declared = DeclaredEdges(arch, srcNs);
                var sourceTypes = TypesBelow(arch, srcNs).ToList();
                foreach (var tgtNs in contexts)
                {
                    if (tgtNs == srcNs)
                    {
                        continue;
                    }
                    var target = ShortName(arch, tgtNs);
                    foreach (var channel in arch.Layout.PublishedSegments)
                    {
                        if (declared.Contains(target + " :: " + channel))
                        {
                            continue;
                        }
                        var channelNs = tgtNs + "." + channel;
                        foreach (var type in sourceTypes.Where(t => DependsOnNamespace(t, channelNs)))
                        {
                            violations.Add("Context '" + source + "' depends on '" + target + " :: " + channel
                                + "' without declaring it (" + type.FullName + ") — add [Upstream(\"" + target
                                + "\", Translation..., Consumes...)] to its context marker class");
                        }
                    }
                }
            }
            DcaRule.Fail("Cross-context dependencies on published interfaces require an Upstream declaration", violations);
        })
    .Selecting(
        "Every ordered pair of two distinct namespaces carrying [BoundedContext],"
            + " combined with each published segment of the layout (Api, Events), for"
            + " which the source context declares no [Upstream] with Context naming the"
            + " target and Via containing that channel. Planned declarations count as"
            + " declared.")
    .Checking(
        "No type below the source context's namespace depends on a type in the"
            + " target context's channel namespace or below. Dependencies on a foreign"
            + " context's other namespaces (Domain, Application, Adapter) are not reported by"
            + " this rule.")
```

## Related mentions (heuristic)

- [@BoundedContext](/marker/strategic/boundedcontext.md)
- [@Upstream](/marker/strategic/upstream.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
