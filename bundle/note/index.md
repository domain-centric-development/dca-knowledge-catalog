# note

- [Domain vs integration events in an outbox / event store](outbox-domain-vs-integration-events.md) — Events are optional: an aggregate that never registers a fact needs no publisher dependency. `DCA-USE-009`
- [A rule suite's output — what CI and a delivery pipeline read](rule-suite-output.md) — Every implementation of the DCA rule suite — Java, .NET, Rust, Python — answers two questions in a file,

**Extensible zone — authored, not generated from sources.** `note/` nodes are written by a human or an LLM and **survive** `generate` (only this `index.md` is regenerated). Add one as `note/<slug>.md` with frontmatter `type: Note`, `title:`, `tags: [note]`, then link into the skeleton with bundle-relative links (e.g. `[UseCase](/marker/port-in/usecase.md)`).
