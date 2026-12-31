---
type: Recipe
title: "Share an adapter, open a transaction (Rust)"
tags: [recipe, application, adapter, port-out, repository, use-case]
review: draft
owner: DCA catalog maintainers
evidence: [/guide/language-mappings/ports-and-use-cases.md, /guide/rules/application-layer-rules.md, /guide/rules/transaction-rules.md, /marker/application/transactionboundary.md, /marker/port-out/repository.md, /marker/port-out/domaineventpublisher.md, /rule/usecase/dca-use-021.md, /rule/usecase/dca-use-009.md]
---

In Rust, build every adapter once and lend it to each call; only the transaction is opened per call. A Rust port takes `&mut self`, a use case answers through `&self`, so a use case that holds a repository as a field cannot call it — and the nearest way out, `self.{name}s.clone().save(..)`, copies the adapter for every call and writes past the transaction. The way through is the transaction's unit: the boundary opens the transaction, the unit hands out the ports bound to it.

## Steps

1. **Declare the unit beside the use case.** It names exactly the repositories, stores and event publisher the use case works with; each port is an associated type over a lifetime, handed out by value.

   ```rust
   // {context}-application: {operation}
   pub trait {Operation}Unit: TransactionUnit + Send {
       type {Name}s<'a>: {Name}Repository + Send where Self: 'a;
       type Events<'a>: DomainEventPublisher<{Name}Event> + Send where Self: 'a;
       fn {name}s(&mut self) -> Self::{Name}s<'_>;
       fn events(&mut self) -> Self::Events<'_>;
   }
   ```

2. **Hold the boundary, not the ports.** The use case's fields are the transaction boundary and what answers through `&self`: a clock, an id source, a domain service, a gateway. No field is bound by `Clone`. Repositories, stores and the publisher come from the unit on every call, reads included.

   ```rust
   pub struct {Operation}UseCase<T, C, U> {
       transactions: T,
       clock: C,
       unit: PhantomData<fn() -> U>,
   }

   // impl UseCase<{Operation}Command> for {Operation}UseCase<T, C, U>
   // where T: TransactionBoundary<U> + Sync, C: Clock + Sync, U: {Operation}Unit
   fn execute(&self, command: {Operation}Command) -> BoxFuture<'_, Self::Output> {
       Box::pin(self.transactions.in_transaction(move |unit| {
           async move {
               let mut {name} = {Name}::create(command.id, self.clock.now());
               unit.{name}s().save(&{name}).await?;
               unit.events().publish_and_clear_events(&mut {name}).await?;
               Ok(())
           }
           .scope_boxed()
       }))
   }
   ```

3. **Choose the adapter's shape by what lies behind it.** A store with transactions of its own takes shape A, an adapter that keeps nothing between calls takes shape B. The use case is the same for both.

   **Shape A — a pooled database.** The adapter holds the pool and is built once. The boundary opens a transaction per call, the unit owns it, and a repository is a thin view that borrows it. Every port of one unit writes into the same transaction; concurrent calls each have a connection of their own.

   ```rust
   // {context}-adapters: outgoing — Pool and OpenTransaction are the driver's types
   pub struct Database {
       pool: Pool,
   }

   pub struct DatabaseUnit {
       open: OpenTransaction,
   }

   impl TransactionUnit for DatabaseUnit {}

   impl {Operation}Unit for DatabaseUnit {
       type {Name}s<'a> = {Name}Rows<'a>;
       type Events<'a> = OutboxRows<'a>;
       fn {name}s(&mut self) -> {Name}Rows<'_> {
           {Name}Rows { open: &mut self.open }
       }
       fn events(&mut self) -> OutboxRows<'_> {
           OutboxRows { open: &mut self.open }
       }
   }

   /// A borrow of the open transaction: the port, not a second adapter.
   pub struct {Name}Rows<'a> {
       open: &'a mut OpenTransaction,
   }

   // impl OutputPort, Repository<{Name}> and {Name}Repository for {Name}Rows<'_>

   impl TransactionBoundary<DatabaseUnit> for Database {
       async fn in_transaction<'scope, T, E, F>(&self, work: F) -> Result<T, E>
       where
           T: Send + 'scope,
           E: Send + From<PortError> + 'scope,
           F: for<'unit> FnOnce(&'unit mut DatabaseUnit) -> ScopedBoxFuture<'scope, 'unit, Result<T, E>>
               + Send
               + 'scope,
       {
           let open = self.pool.begin().await
               .map_err(|e| PortError::caused_by("no transaction could be opened", e))?;
           let mut unit = DatabaseUnit { open };
           match work(&mut unit).await {
               Ok(done) => {
                   unit.open.commit().await
                       .map_err(|e| PortError::caused_by("the transaction could not be committed", e))?;
                   Ok(done)
               }
               Err(failure) => match unit.open.rollback().await {
                   Ok(()) => Err(failure),
                   Err(e) => Err(E::from(PortError::rollback_failed(e))),
               },
           }
       }
   }
   ```

   **Shape B — an adapter without state between calls**: files, a client. The port is implemented for `&Adapter`, as a database driver implements its executor for a reference to its pool. The unit holds a shared handle and lends `&'a Adapter`, so concurrent transactions neither copy the adapter nor wait for one another.

   ```rust
   pub struct {Name}Files {
       folder: PathBuf,
   }

   impl OutputPort for &{Name}Files {}
   impl {Name}Repository for &{Name}Files {}

   impl Repository<{Name}> for &{Name}Files {
       async fn save(&mut self, {name}: &{Name}) -> Result<(), PortError> {
           self.write({name})      // an own method of {Name}Files that takes &self
       }
       // find_by_id, delete_by_id
   }

   pub struct FilesUnit {
       {name}s: Arc<{Name}Files>,
       events: Arc<EventFiles>,
   }

   impl TransactionUnit for FilesUnit {}

   impl {Operation}Unit for FilesUnit {
       type {Name}s<'a> = &'a {Name}Files;
       type Events<'a> = &'a EventFiles;
       fn {name}s(&mut self) -> &{Name}Files {
           &self.{name}s
       }
       fn events(&mut self) -> &EventFiles {
           &self.events
       }
   }
   ```

   Its boundary holds the same handles, builds the unit from them and runs the work. Sharing the adapter gives no atomicity: a plain file write is not undone by an `Err`. Decide before the first write; refuse a save of a stale version with `PortError::conflict`; and where two writes must stand or fall together, let the unit stage them and the boundary write them out after `Ok` — or take shape A.

4. **Build each adapter once, in the composition root.** Clone handles there, never in a use case: an `Arc` or a pool handle shares what it points to. A reference, a box and an `Arc` to a boundary are the boundary.

   ```rust
   let database = Arc::new(Database::new(pool));
   let {operation} = {Operation}UseCase::new(Arc::clone(&database), SystemClock);
   let list = List{Name}sUseCase::new(Arc::clone(&database));
   ```

5. **Test that it is shared.** At the use case, run two calls against one adapter and assert that both see its state. At the boundary, fail the work after a save and assert that nothing is kept (shape A), and hold two transactions open at once.
6. **Verify** — `cargo test`, which runs the architecture suite's test crate with it. The Rust rule suite reports a use case that clones itself or a port it holds, or builds an adapter in its body (`DCA-RS-009`, experimental: switch it on).

## Rules to satisfy (build-time checklist)

- [Use cases should be stateless (only final fields for dependencies)](/rule/usecase/dca-use-021.md) — no `&mut self` method, no lock or cell in a field to get around it
- [Use cases that save an aggregate must publish its domain events](/rule/usecase/dca-use-009.md) — through the publisher of the same unit

## Not the answer

- **Cloning a port per call.** The bound `R: {Name}Repository + Clone` is the tell:

  ```rust
  self.repository
      .in_transaction(move |_| {                         // the unit is ignored
          async move {
              self.repository.clone().save(&{name}).await?;   // a second adapter, outside the transaction
              Ok(())
          }
          .scope_boxed()
      })
  ```

  Whether the copy shares anything depends on the adapter: over a pool it writes on a connection of its own, over a map in memory it writes into a copy nobody reads.
- **A lock around the adapter** (`Mutex<R>` in the use case). It compiles, makes every call wait for the one before, and still writes outside the transaction.
- **Ports that take `&self` with a cell inside.** The transaction's connection is then hidden state two calls can meet in.
- **A new adapter in the use case's body.** The composition root no longer knows what exists.
- **`&'a mut` to one adapter shared by all transactions.** Only one transaction can hold it. It fits an adapter the unit owns for the transaction's length.

## Anchors

- Guide: [Ports and use cases](/guide/language-mappings/ports-and-use-cases.md) · [Application layer rules](/guide/rules/application-layer-rules.md) · [Transaction rules](/guide/rules/transaction-rules.md)
- Markers: [TransactionBoundary](/marker/application/transactionboundary.md) · [Repository<T, ID>](/marker/port-out/repository.md) · [DomainEventPublisher](/marker/port-out/domaineventpublisher.md)
- Sibling recipes: [Add a use case](/recipe/add-a-use-case.md) · [Add a repository with adapter](/recipe/add-a-repository-with-adapter.md) · [Move a repository from memory to a database](/recipe/move-a-repository-to-a-database.md)
