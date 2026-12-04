---
type: Section
title: The Rule Suite's Output
chapter: ArchUnit Governance for Domain-Centric Architecture
source: guide
resource: dca-guide/topics/archunit-governance.md
tags: [guide, section]
---

A test report says that a rule failed; it does not say, in a form a tool can rely on, which rule,
in which file, on which line, nor which rules ran at all. Every implementation of the rule suite
therefore writes two documents with one meaning in every language: `rules.json`, the catalog
(what the rules are), and a SARIF file after each run (what this run checked and found). A reader
— a CI step, a code-scanning view, a delivery pipeline — reads these two and never parses a test
report, a build file or a message text.

### `rules.json` — the catalog

Generated from the rule code and shipped beside the library. One object:

| Field | Meaning |
|-------|---------|
| `library` | the implementation's name, the same string as `tool.driver.name` in its SARIF |
| `version` | the release the rule texts belong to |
| `rules[]` | every rule of the catalog, in catalog order |
| `retired[]` | identities no longer in use: `id`, `reason`, `replacement`, `since` |
| `layout` | where present: the layout vocabulary the implementation reads (layers, modules, suffixes) |

Each entry of `rules[]`:

| Field | Values | Meaning |
|-------|--------|---------|
| `id` | `DCA-<SET>-<NNN>` | the identity, the same in every language; never reused |
| `set` | `layered`, `hexagonal`, `tactical`, … | the rule set it belongs to |
| `title`, `rationale`, `selects`, `checks` | text | what it demands, why, what it looks at, what it requires |
| `status` | `enforced` · `informational` · `n/a` | a violation fails the run · an observation that never fails · not applicable in this language |
| `maturity` | `released` · `experimental` | runs by default · runs only where the configuration opts in |
| `freezable` | boolean, where present | whether today's violations can be accepted as a baseline |
| `implementation` | language name, where present | which implementation the texts describe |
| `category`, `enforcement`, `implemented` | where present | how a language without a class model checks the rule |

Fields beyond these may appear; a reader ignores what it does not know.

### SARIF — one run, every rule, every violation

After it has evaluated the rules — on a green run as well, because which rules ran is part of the
answer — the suite writes one [SARIF 2.1.0](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)
file with exactly one run:

```json
{
  "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
  "version": "2.1.0",
  "runs": [{
    "tool": { "driver": {
      "name": "dca-archunit", "version": "0.15.0",
      "rules": [{
        "id": "DCA-HEX-006",
        "shortDescription": { "text": "Output ports must be interfaces" },
        "fullDescription": { "text": "…the rationale…" },
        "defaultConfiguration": { "enabled": true, "level": "error" },
        "properties": { "set": "hexagonal", "maturity": "released", "status": "enforced", "state": "enabled" }
      }]
    }},
    "originalUriBaseIds": { "PROJECTROOT": { "uri": "file:///work/shop/" } },
    "invocations": [{
      "executionSuccessful": true,
      "ruleConfigurationOverrides": [{
        "descriptor": { "id": "DCA-TAC-009", "index": 41 },
        "configuration": { "enabled": true, "level": "warning" }
      }]
    }],
    "results": [{
      "ruleId": "DCA-HEX-006", "ruleIndex": 12, "level": "error",
      "message": { "text": "Class <com.acme.order.application.port.out.OrderStore> is not an interface" },
      "locations": [{ "physicalLocation": {
        "artifactLocation": { "uri": "src/main/java/com/acme/order/application/port/out/OrderStore.java", "uriBaseId": "PROJECTROOT" },
        "region": { "startLine": 7 }
      }}]
    }]
  }]
}
```

**`tool.driver`** — `name` and `version` are those of `rules.json`. `rules` lists *every* rule of
the catalog, whether it ran or not, in catalog order, so `ruleIndex` is a rule's position there.
Each descriptor carries `id` (the DCA id), `shortDescription.text` (the title),
`fullDescription.text` (the rationale), and `properties.set`, `properties.maturity` and
`properties.status` with the meanings of `rules.json`; a not-applicable rule has no maturity, so its
descriptor carries none.

**A rule's state in this run** is `properties.state` on its descriptor — the one field a reader
needs to tell what ran:

| `state` | Meaning |
|---------|---------|
| `enabled` | the rule was evaluated in this run (at error or lowered to a warning) |
| `disabled` | the configuration left it out: a set or id outside the scope, or switched off |
| `experimental-off` | an experimental rule in scope that ran only with the opt-in, which this run did not give |
| `not-applicable` | the rule has no implementation in this language (`status: n/a`) |

The same is expressed the way SARIF itself does it, for tools that know nothing of DCA:
`defaultConfiguration` is the catalog's default (`enabled` false for experimental and
not-applicable rules; `level` `note` for an informational rule, `error` otherwise), and
`invocations[0].ruleConfigurationOverrides` holds one entry for every rule whose configuration in
this run differs from that default — `enabled` for a rule switched on or off, `level` for a rule
lowered to a warning. `properties.reason` carries the reason the configuration recorded for a
disabled or lowered rule, where there is one.

**`results`** — one per violation, never one per rule:

- `ruleId` is the DCA id and `ruleIndex` its descriptor's position.
- `level` says what the violation did to this run: `error` — it fails the run (a rule at its
  default severity, an opted-in experimental rule included); `warning` — reported, the run stays
  green (a rule the configuration lowered to a warning); `note` — an observation of an
  informational rule. The rule's maturity is on its descriptor, not in the level.
- `message.text` is the violation as the suite reports it, one violation per message, without the
  `[DCA-…]` prefix the console report adds — the id is in `ruleId`. Where the console line begins
  with its place (`src/…/order.py:30: …`), the text keeps it; a reader takes the place from
  `locations`, never from the text.
- A rule that could not be evaluated as configured — a selection that matched nothing where the
  configuration forbids it, a rule that crashed — is one `error` result without `locations`, so a
  red run is explained in the file.
- `locations[0].physicalLocation.artifactLocation.uri` is the source file, relative to the project
  root and written with `/`, with `uriBaseId: "PROJECTROOT"`; `run.originalUriBaseIds.PROJECTROOT`
  names the root as an absolute `file:` URI. `region.startLine` is given where the implementation
  knows the line (an access, a call, a member, a declaration in source); where it knows only the
  type, the location names the file without a region. A violation that belongs to no file — a
  missing module declaration, a configuration error — has no `locations`.
- `invocations[0].executionSuccessful` is `true` whenever the suite ran to the end; violations do
  not make it `false`.

**The project root** is, in this order: the configured root; the nearest directory at or above the
run's start directory that holds `.git`; the start directory itself. The start directory is the
build's working directory for Java and Python, the test project's directory for .NET and the
workspace directory for Rust.

### Where the file goes

| Implementation | Default path | Configured by |
|----------------|--------------|---------------|
| Java, Gradle | `build/dca/rules.sarif`, relative to the module | `dca.sarif.path`, `dca.sarif.root`, `dca.sarif.enabled` in `dca-archunit.properties` |
| Java, Maven | `target/dca/rules.sarif` (chosen when the module has a `pom.xml` and no Gradle build) | the same |
| .NET | `TestResults/dca/rules.sarif`, relative to the test project | `dca.sarif.path`, `dca.sarif.root`, `dca.sarif.enabled` in the rule selection file beside the tests |
| Rust | `target/dca/rules.sarif` in the workspace (`CARGO_TARGET_DIR` respected) | `sarif-path`, `sarif-root`, `sarif` in the workspace's `[workspace.metadata.dca]` |
| Python | `.dca/rules.sarif`, relative to the directory of `pyproject.toml` | `sarif-path`, `sarif-root`, `sarif` in `[tool.dca]` |

A relative configured path resolves against the start directory. Writing is on by default; `false`
switches it off. Two environment variables beat any file, in every language: `DCA_SARIF` — a path
to write to, or `off` to write nothing — and `DCA_SARIF_ROOT`. The file is replaced on every run,
and the directory is created when it is missing.

Because the shape is SARIF, any tool that writes SARIF — a compiler's analyzers, a linter — is a
rule suite to the same reader, and a code-scanning service shows the DCA violations in place.

---
