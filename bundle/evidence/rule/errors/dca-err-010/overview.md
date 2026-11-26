---
type: Reference
title: A port call is never wrapped in a catch of every failure — Overview
tags: [reference]
evidence_for: /rule/errors/dca-err-010.md
---

[Full node and context](/rule/errors/dca-err-010.md). This is an evidence excerpt; retain the parent selection and caveats.

# A port call is never wrapped in a catch of every failure

**Experimental.** This rule is binding only in a project that opted in to experimental rules - the architecture test calls `withExperimental()` (.NET: `WithExperimental()`) on its rule selection, or `dca-archunit.properties` sets `dca.rules.experimental = true`; without that opt-in the rule does not run and is information only, never a finding and never a reason to change code.

## Selection

Every try block in a class of <module>.adapter.incoming.. or <module>.application.. of every module root whose try part calls a method of an interface assignable to the configured input-port or output-port role, lambdas and nested classes included.

## Check

No catch clause of such a try block names the platform's catch-all exception or its unchecked root (Exception, RuntimeException), nor the configured port-exception or input-port-exception role itself; a subtype - a use case's own failure, an output port's failure, a named domain failure - passes. The compiler's own catch of every throwable for try-with-resources and finally is not a catch clause of the source and is not reported, so a catch of Throwable is not seen either. A handler that rethrows the caught exception unchanged, after cleaning up, passes: it does not answer the failure. Read from the method's byte code, that is a handler whose every path, following jumps and switches, ends in a throw of the very object it caught - kept on the stack or held in a local variable - and none reaches a return or runs on after the try statement; the paths a failure of the clean-up itself would take are not followed. A handler that returns, swallows, wraps (throw new X(e)) or throws anything else is reported, and so is a rethrow whose object passes through a field, an array or a method call, and every handler of a class file that cannot be read. A try block without a port call - a call of the class's own method that reaches a port included, which is not followed -, a handler method that receives the failure as a parameter, and a catch outside the selected layers pass. An empty selection passes.

## .NET reading

**Selection.** Every try block in a type under <Module>.Adapter.Incoming or <Module>.Application of every module root whose try part calls a method of an interface assignable to the configured input-port or output-port role, the compiler's async state machines, lambda closures and nested types included.

**Check.** No catch clause of such a try block names the platform's catch-all exception (Exception, SystemException, or a catch without a type), nor the configured port-exception or input-port-exception role itself; a subtype - a use case's own failure, an output port's failure, a named domain failure - passes. The compiler's own catch of an async or iterator state machine, which hands the failure to the task, is not a catch clause of the source and is not reported; a filtered catch (when) is read as narrower and passes, and so does a clause that rethrows the caught failure unchanged and has no other way out - it cleans up and hands the failure on, it does not answer it. Unchanged is the bare throw; (the rethrow instruction, which keeps the stack trace); throw e;, which starts a new stack trace, a wrapping throw new X(e), a throw of anything else, a return or a fall-through out of the clause on any path is still reported. With an await in the clause the compiler moves its body behind the try and the clause passes when the failure it keeps is handed to ExceptionDispatchInfo.Capture(...).Throw(); the paths of the moved body are not followed one by one. A try block without a port call - a call of the type's own method that reaches a port included, which is not followed -, a handler that receives the failure as a parameter, and a catch outside the selected layers pass. An empty selection passes.

## Rust reading

Unpublished (dca-rust); the suite implements it. **Held by** a test, reformulated for Rust (source-test).

**Selection.** Every function body - free functions, methods of impl blocks, default methods of traits, closures included - in every application crate and in the incoming module of every adapters crate, and in it every call of a method on a port: a parameter, a local binding whose type is written out, or a field of self, whose type names a trait that carries the input-port or output-port role or a type that implements one, and a field of a parameter whose type is a struct of the workspace holding such a field (ports.add, State(ports): State<Ports> included - a one-field tuple-struct pattern binds its parameter), and what an accessor of a transaction unit hands out inside the closure passed to in_transaction (unit.things()). A field's type is read with the bounds of its struct and of the impl block. A call whose method the receiver's type declares in the workspace - its trait, the traits that trait extends, its own impls - only with an answer other than a Result (a type named ...Result, looked through impl Future, Pin<Box<dyn Future>> and BoxFuture) is no failing call and is not selected (an Option a port answers); a method the workspace does not declare, a building block's included, is selected. A local bound by a straight-line let to a port (let things = unit.things();, let repo = &self.things;) counts as that port in its block and the blocks inside, until a later let of the same name shadows it; bindings of if let, while let, match arms, closure parameters and for loops are not followed, and inside their scope they suspend an alias of the same name. Rust has no try block; a Result is answered where it is consumed. Layers are read from crates with a layer (one crate per layer); in the two-crate form - a context crate without a layer whose layers are top-level modules - this rule reads no layer.

**Check.** No port call has its failure answered without naming it: not an Err(_) arm, nor a _ or a bare lower-case binding arm the failure reaches (an upper-case identifier is a unit variant or a constant: None), of a match over the call; not if let Ok(..) (which drops the failure) or if let Err(_) over it, nor let Ok(..) = .. else; not let _ = on it; not .ok(), .unwrap_or(..), .unwrap_or_default(), .or(..), .map_or(..), .is_ok() or .is_err() on it, nor .unwrap_or_else, .map_err, .or_else or .map_or_else with a closure that discards its (first) argument (|_| ..); and no port call inside std::panic::catch_unwind, the catch of every panic. The call is seen through parentheses and .await. Propagation with ?, an arm that matches a named failure or takes it in hand (Err(e)), and a map_err whose closure uses the failure pass. A bare binding arm that only cleans up and passes the caught failure on unchanged does not answer it and passes: every exit of its body - the tail and each return, closures and async blocks left out - is the binding itself (other => { undo(); return other; }); one exit that converts, wraps or replaces it (other.map_err(..), .into(), Ok(..)) is reported. A Result bound by a straight-line let to a name (let r = port.run().await;) and answered later - matched, if let, let _ =, or one of the methods above - is checked like the direct form, until a later let shadows the name. Not seen: a Result moved on into another name (let s = r;), a call through a helper of the type's own, and a call on a receiver whose type the suite cannot resolve (an unannotated local initialised otherwise, a return value).

## Implementation

```java
DcaRule.check(
        "DCA-ERR-010",
        "A port call is never wrapped in a catch of every failure",
        "A failure has a type, and the code that answers it names that type. A catch of the"
            + " platform's catch-all or of the port failures' common base around a port call"
            + " answers every failure alike: a broken rule, an output port's refusal and a"
            + " defect end in the same branch, and a failure nobody expected is swallowed"
            + " instead of reaching the one handler that reports it",
        arch -> {
          DcaMarkers markers = arch.layout().markers();
          DescribedPredicate<JavaClass> port =
              DescribedPredicate.or(markers.is("inputPort"), markers.is("outputPort"));
          DescribedPredicate<JavaClass> commonBase =
              DescribedPredicate.or(
                  markers.is("portException"), markers.is("inputPortException"));
          DescribedPredicate<JavaClass> selected =
              DescribedPredicate.or(arch.inIncomingAdapter(), arch.inApplication());
          DescribedPredicate<JavaClass> outputPortFailure = markers.is("outputPortException");
          DescribedPredicate<JavaClass> useCaseFailure = markers.is("useCaseException");
          CollectedViolations collected =
              CollectedViolations.withHeader(
                  "A port call is wrapped in a catch of every failure");
          Set<String> seen = new LinkedHashSet<>();
          RethrowingHandlers handlers = new RethrowingHandlers();
          for (JavaClass origin : arch.classes()) {
            if (!selected.test(origin)) {
              continue;
            }
            for (JavaCodeUnit unit : origin.getCodeUnits()) {
              for (TryCatchBlock block : unit.getTryCatchBlocks()) {
                JavaAccess<?> call = portCall(block, port);
                if (call == null) {
                  continue;
                }
                for (JavaClass caught : block.getCaughtThrowables()) {
                  boolean catchAll = CATCH_ALL.contains(caught.getName());
                  boolean base =
                      commonBase.test(caught)
                          && !outputPortFailure.test(caught)
                          && !useCaseFailure.test(caught);
                  if ((!catchAll && !base) || handlers.rethrowsUnchanged(unit, call, caught)) {
                    continue;
                  }
                  String finding =
                      unit.getFullName()
                          + " catches "
                          + caught.getName()
                          + " around "
                          + call.getTarget().getFullName()
                          + " "
                          + block.getSourceCodeLocation()
                          + " - catch the failure the port declares by its own type";
                  if (seen.add(finding)) {
                    collected.add(finding);
                  }
                }
              }
            }
          }
          collected.throwIfAny();
        })
    .experimental()
    .selecting(
        "Every try block in a class of <module>.adapter.incoming.. or <module>.application.."
            + " of every module root whose try part calls a method of an interface assignable to the"
            + " configured input-port or output-port role, lambdas and nested classes"
            + " included.")
    .checking(
        "No catch clause of such a try block names the platform's catch-all exception or"
            + " its unchecked root (Exception, RuntimeException), nor the configured"
            + " port-exception or input-port-exception role itself; a subtype - a use case's"
            + " own failure, an output port's failure, a named domain failure - passes. The"
            + " compiler's own catch of every throwable for try-with-resources and finally is"
            + " not a catch clause of the source and is not reported, so a catch of Throwable"
            + " is not seen either. A handler that rethrows the caught exception unchanged, after"
            + " cleaning up, passes: it does not answer the failure. Read from the method's"
            + " byte code, that is a handler whose every path, following jumps and switches,"
            + " ends in a throw of the very object it caught - kept on the stack or held in a"
            + " local variable - and none reaches a return or runs on after the try statement;"
            + " the paths a failure of the clean-up itself would take are not followed. A"
            + " handler that returns, swallows, wraps (throw new X(e)) or throws anything"
            + " else is reported, and so is a rethrow whose object passes through a field, an"
            + " array or a method call, and every handler of a class file that cannot be read."
            + " A try block without a port call - a call of the class's"
            + " own method that reaches a port included, which is not followed -, a handler"
            + " method that receives the failure as a parameter, and a catch outside the"
            + " selected layers pass. An empty selection passes.",
        "catch the failure the port declares by its own type - the use case's own exception,"
            + " the output port's exception, the domain exception of the rule - and let every"
            + " other failure reach the one handler of the context")
```

## Helpers
