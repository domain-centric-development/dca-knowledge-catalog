---
type: Section
title: Ports and Use Cases
chapter: "Language Mappings: Java/Spring ↔ C#/.NET"
source: guide
resource: dca-guide/topics/language-mappings.md
tags: [guide, section]
---

Java package `hexagonal.port.in` / `.out`, .NET namespace `Hexagonal.Ports.In` / `.Out`. **.NET ports are
async only** — there is no synchronous twin — while the domain layer stays synchronous (a `DCA-NET` rule
enforces both).

In Rust every port that does I/O — a repository, a store, an event publisher — answers with a future
(`async fn`, `impl Future` or the building blocks' `BoxFuture`, std only); an in-process provider such as a
clock may stay synchronous. A synchronous program drives a use case with a small executor in its composition
root, never inside the application (`DCA-RS-008`, experimental).
A Rust port takes `&mut self`, so a use case holds none it would call that way: it holds the transaction boundary
and what answers through `&self` (a clock, an id source, a gateway), and takes its repositories, stores and event
publisher from the transaction's unit on every call, reads included. The use case itself answers through `&self`
only (`DCA-USE-021`).
Over a pooled database the unit hands out a thin view that borrows the open transaction. An adapter that keeps no
state between calls — files, a client — implements the port for a shared reference to itself (`&Adapter`), and the
unit lends that reference: concurrent transactions share the one adapter, neither copying it nor waiting for it.

| Concept | Java | C# |
|---|---|---|
| Input port marker | `InputPort` | `IInputPort` |
| Use case contract | `UseCase<INPUT, OUTPUT>` — `OUTPUT execute(INPUT)` | `IUseCase<TInput, TOutput>` — `Task<TOutput> ExecuteAsync(TInput, CancellationToken)` |
| Use case input port | `PlaceOrderInputPort extends UseCase<PlaceOrderCommand, PlaceOrderResult>` | `IPlaceOrderInputPort : IUseCase<PlaceOrderCommand, PlaceOrderResult>` |
| Use case implementation | `PlaceOrderUseCase implements PlaceOrderInputPort` (`@Service`) | `PlaceOrderUseCase : IPlaceOrderInputPort` (plain class, registered in DI) |
| Command / Query / Result | `record` | `sealed record` |
| Result with expected refusals (a context that returns them) | `sealed interface` with nested `record` cases, each refusal case `implements Refusal`; adapter `switch` without `default` | closed union: OneOf `OneOfBase<…>` (`[GenerateOneOf]`) with nested `sealed record` cases, each refusal case `: IRefusal`, adapter `Match` — exhaustive by arity; C# 15 `union` with `switch` once released |
| Output port marker | `OutputPort` | `IOutputPort` |
| Repository | `Repository<T, ID>` — `findById`, `save`, `deleteById` | `IRepository<TAggregate, TId>` — `FindByIdAsync`, `SaveAsync`, `DeleteByIdAsync` |
| Store | `Store` | `IStore` |
| Domain event publisher | `DomainEventPublisher` — `publish`, `publishAndClearEvents` | `IDomainEventPublisher` — `PublishAsync`, `PublishAndClearEventsAsync` |
| Integration event publisher | `IntegrationEventPublisher` | `IIntegrationEventPublisher` — `PublishAsync` |
| Transaction boundary | `application.TransactionBoundary` — `inTransaction(Supplier<T>)` | `Application.Transactions.ITransactionBoundary` — `InTransactionAsync<T>(Func<Task<T>>)` |
| Context-specific output port | `OrderRepository extends Repository<Order, OrderId>` in `application/shared/` | `IOrderRepository : IRepository<Order, OrderId>` in `Application/Shared/` |

```java
// order/application/placeorder/
public interface PlaceOrderInputPort extends UseCase<PlaceOrderCommand, PlaceOrderResult> {}
public record PlaceOrderCommand(CustomerId customerId, List<LineItemData> items) {}
public record PlaceOrderResult(OrderId orderId, OrderStatus status) {}
```

```csharp
// Order/Application/PlaceOrder/
public interface IPlaceOrderInputPort : IUseCase<PlaceOrderCommand, PlaceOrderResult> { }
public sealed record PlaceOrderCommand(CustomerId CustomerId, IReadOnlyList<LineItemData> Items);
public sealed record PlaceOrderResult(OrderId OrderId, OrderStatus Status);
```

## Related mentions (heuristic)

- [TransactionBoundary](/marker/application/transactionboundary.md)
- [InputPort](/marker/port-in/inputport.md)
- [UseCase<INPUT, OUTPUT>](/marker/port-in/usecase.md)
- [DomainEventPublisher](/marker/port-out/domaineventpublisher.md)
- [IntegrationEventPublisher](/marker/port-out/integrationeventpublisher.md)
- [OutputPort](/marker/port-out/outputport.md)
- [Repository<T, ID>](/marker/port-out/repository.md)
