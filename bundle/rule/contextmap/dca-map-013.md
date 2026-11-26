---
type: Rule
id: DCA-MAP-013
title: "Diagnostic: Display declared context map"
rule: Printing the declared edges makes the executable context map reviewable at a glance.
constraint: "Diagnostic: Display declared context map."
selects: "Every @Upstream, @ExternalUpstream and @Partnership declaration on the package-info of every package carrying @BoundedContext, reading context() or name(), translation(), and via() or interaction()."
checks: "Informational - reports every declared edge in the rule's own outcome and never fails; it carries no assertion. status() is not printed, so a PLANNED edge is listed like an implemented one."
enforced_by: "ContextMapRules#DCA-MAP-013"
status: informational
maturity: released
rule_set: contextmap
implementations: [java, dotnet, rust]
resource: dca-java/dca-archunit/src/main/java/dev/domaincentric/dca/archunit/rules/ContextMapRules.java
tags: [contextmap, archunit]
resource_dotnet: dca-dotnet/src/DomainCentric.ArchRules/Rules/ContextMapRules.cs
---

# Diagnostic: Display declared context map

## Selection

Every @Upstream, @ExternalUpstream and @Partnership declaration on the package-info of every package carrying @BoundedContext, reading context() or name(), translation(), and via() or interaction().

## Check

Informational - reports every declared edge in the rule's own outcome and never fails; it carries no assertion. status() is not printed, so a PLANNED edge is listed like an implemented one.

## .NET reading

**Selection.** Every [Upstream], [ExternalUpstream] and [Partnership] declaration on the marker class of every namespace carrying [BoundedContext], reading Context or Name, Translation, and Via or Interaction.

**Check.** Informational - reports every declared edge in the rule's own outcome and never fails; it carries no assertion. Status is not printed, so a Planned edge is listed like an implemented one.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a lint or a test (graph-test).

**Selection.** Every upstreams, external-upstreams and partnerships entry of every declaring crate.

**Check.** Informational - lists every declared edge with its channels or interaction and its translation, and the protocol, exchanges and rationale where declared, and never fails. The status is not printed.

## Implementation

```java
DcaRule.informational(
        "DCA-MAP-013",
        "Diagnostic: Display declared context map",
        "Printing the declared edges makes the executable context map reviewable at a glance",
        arch -> {
          List<String> observed = new ArrayList<>();
          for (String pkg : arch.boundedContextPackages()) {
            String source = arch.contextName(pkg);
            for (Upstream u : arch.packageAnnotations(pkg, Upstream.class)) {
              for (Upstream.Consumes channel : u.via()) {
                observed.add(
                    source
                        + " --["
                        + u.translation()
                        + " / "
                        + channelName(arch, channel)
                        + "]--> "
                        + u.context());
              }
            }
            for (ExternalUpstream e : arch.packageAnnotations(pkg, ExternalUpstream.class)) {
              observed.add(
                  source
                      + " --["
                      + e.translation()
                      + " / "
                      + e.interaction()
                      + "]--> (external) "
                      + e.name());
            }
            for (Partnership p : arch.packageAnnotations(pkg, Partnership.class)) {
              observed.add(source + " <--[PARTNERSHIP]--> " + p.context());
            }
          }
          return observed;
        })
    .selecting(
        "Every @Upstream, @ExternalUpstream and @Partnership declaration on the"
            + " package-info of every package carrying @BoundedContext, reading context()"
            + " or name(), translation(), and via() or interaction().")
    .checking(
        "Informational - reports every declared edge in the rule's own outcome and never"
            + " fails; it carries no assertion. status() is not printed, so a PLANNED edge"
            + " is listed like an implemented one.")
```

## Helpers

### `channelName`

```java
private static String channelName(DcaArchitecture arch, Upstream.Consumes channel) {
  return arch.layout().channelSubpackage(channel);
}
```

### `name`

```java
public String name() {
  return "contextmap";
}
```

## Architecture queries

[DcaArchitecture](/reference/architecture.md) methods the rule relies on: `boundedContextPackages()`, `contextName()`, `layout()`, `packageAnnotations()` - how they resolve packages is described there and in [DcaLayout](/reference/layout.md).
### C# expression

```csharp
DcaRule.Informational(
        "DCA-MAP-013",
        "Diagnostic: Display declared context map",
        "Printing the declared edges makes the executable context map reviewable at a glance",
        arch =>
        {
            var observed = new List<string>();
            foreach (var ns in arch.BoundedContextNamespaces)
            {
                var source = ShortName(arch, ns);
                foreach (var u in arch.NamespaceAttributes<UpstreamAttribute>(ns))
                {
                    foreach (var channel in u.Via)
                    {
                        observed.Add(source + " --[" + u.Translation + " / " + ChannelName(arch, channel) + "]--> " + u.Context);
                    }
                }
                foreach (var e in arch.NamespaceAttributes<ExternalUpstreamAttribute>(ns))
                {
                    observed.Add(source + " --[" + e.Translation + " / " + e.Interaction + "]--> (external) " + e.Name);
                }
                foreach (var p in arch.NamespaceAttributes<PartnershipAttribute>(ns))
                {
                    observed.Add(source + " <--[Partnership]--> " + p.Context);
                }
            }
            return observed;
        })
    .Selecting(
        "Every [Upstream], [ExternalUpstream] and [Partnership] declaration on the"
            + " marker class of every namespace carrying [BoundedContext], reading Context"
            + " or Name, Translation, and Via or Interaction.")
    .Checking(
        "Informational - reports every declared edge in the rule's own outcome and never"
            + " fails; it carries no assertion. Status is not printed, so a Planned edge"
            + " is listed like an implemented one.")
```

## Related mentions (heuristic)

- [@BoundedContext](/marker/strategic/boundedcontext.md)
- [@ExternalUpstream](/marker/strategic/externalupstream.md)
- [@Partnership](/marker/strategic/partnership.md)
- [@Upstream](/marker/strategic/upstream.md)

## Configured by

- [DcaArchitecture](/reference/architecture.md)
- [DcaLayout](/reference/layout.md)
