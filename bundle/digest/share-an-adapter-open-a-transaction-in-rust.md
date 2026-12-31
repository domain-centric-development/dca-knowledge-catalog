# Share an adapter, open a transaction (Rust) — digest

Node: `/recipe/share-an-adapter-open-a-transaction-in-rust.md` — cite it by that path; read it in full only for a decision this digest leaves open.

In Rust, build every adapter once and lend it to each call; only the transaction is opened per call.

## Steps (first sentence each)

1. **Declare the unit beside the use case.** It names exactly the repositories, stores and event publisher the use case works with; each port is an associated type over a lifetime, handed out by value.
2. **Hold the boundary, not the ports.** The use case's fields are the transaction boundary and what answers through `&self`: a clock, an id source, a domain service, a gateway.
3. **Choose the adapter's shape by what lies behind it.** A store with transactions of its own takes shape A, an adapter that keeps nothing between calls takes shape B.
4. **Build each adapter once, in the composition root.** Clone handles there, never in a use case: an `Arc` or a pool handle shares what it points to.
5. **Test that it is shared.** At the use case, run two calls against one adapter and assert that both see its state.
6. **Verify** — `cargo test`, which runs the architecture suite's test crate with it.
