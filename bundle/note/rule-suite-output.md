---
type: Note
title: A rule suite's output — what CI and a delivery pipeline read
tags: [note, governance, archunit, testing]
review: draft
owner: Christoph Bloemer
evidence: [/guide/archunit-governance/the-rule-suite-s-output.md, /guide/archunit-governance/tuning-the-rule-catalog.md, /guide/archunit-governance/ci-cd-integration.md]
---

## Read the run, not the report

Every implementation of the DCA rule suite — Java, .NET, Rust, Python — answers two questions in a file,
with one meaning in every language (the contract is [the rule suite's output](/guide/archunit-governance/the-rule-suite-s-output.md); the dials that decide a rule's state are in [tuning the rule catalog](/guide/archunit-governance/tuning-the-rule-catalog.md)):

- **What the rules are:** `rules.json`, shipped with the library — each rule's `id`, `set`, `title`,
  `status` (`enforced` · `informational` · `n/a`) and `maturity` (`released` · `experimental`).
- **What this run checked and found:** one SARIF 2.1.0 file written after every run, green or red.
  `tool.driver.rules` lists every rule of the catalog with `properties.state` — `enabled`, `disabled`
  (left out by the configuration), `experimental-off` (in scope, not opted in) or `not-applicable`.
  Each violation is one result: `ruleId` (the DCA id), `level` (`error` fails the run, `warning` was
  lowered by the configuration, `note` an informational observation), `message.text`, and the source
  file relative to the project root with `/`, plus `region.startLine` where the suite knows the line.

A tool that needs to know which rules ran, or where a violation is, reads these two files. It never
parses a test report, a console line or a build file for rule ids: those carry no file, no line and no
state, and change with the message text.

## Where the file is

| Suite | Default |
|-------|---------|
| Java, Gradle | `build/dca/rules.sarif` |
| Java, Maven | `target/dca/rules.sarif` |
| .NET | `TestResults/dca/rules.sarif` in the test project |
| Rust | `target/dca/rules.sarif` in the workspace |
| Python | `.dca/rules.sarif` beside `pyproject.toml` |

`DCA_SARIF` (a path, or `off`) and `DCA_SARIF_ROOT` override the configuration in every language.

## Pitfalls

- **Counting a missing result as a pass.** A rule with no result passed only when its state is
  `enabled`; a `disabled` or `experimental-off` rule did not run at all.
- **Reading a location from the message.** Some suites keep the place in the text as the console
  prints it; the place a reader uses is `locations`.
- **Expecting zero results on a green run.** Informational rules leave `note` results; green means no
  `error` result.
