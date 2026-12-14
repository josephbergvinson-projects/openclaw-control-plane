# Goals, workers and continuation

Keep the objective, the running task and its reply destination distinct. One objective can span several runs. Only one run should own a particular external change.

```mermaid
flowchart TB
    R["Request in a session"] --> P["Parent keeps the objective and reply route"]
    P --> Q{"Independent work?"}
    Q -->|Yes| C["Workers return findings to the parent"]
    Q -->|No| L["Parent works directly"]
    C --> J["Reconcile progress and check for cancellation"]
    L --> J
    J --> V["Verify the outcome or identify the remaining blocker"]
    V --> D["One result to the requester"]
```

[Diagram source](../diagrams/durable-lane.mmd)

## Choose how to proceed

- **Direct work** fits an ordinary lookup or a sequence where the next step depends on the previous one.
- **A worker** fits an independent question. Give it the relevant sources, precise output and a return destination. Keep shared writes with one owner.
- **A goal** preserves the objective across turns. In Discord, use the registered `/goal` command and choose its start action. Record the expected outcome in language the requester can verify.
- **A scheduled follow-up** fits a known future condition. Carry the original session, task and destination into the [job definition](12-scheduling-and-background-work.md).

A goal can use each of the other mechanisms. A thread's [thinking setting](13-delivery-and-control-surface.md) is a separate choice.

## Follow the return path

A parent can yield while a worker continues. Record the native run identifier and use the existing worker registry to inspect, wait for or cancel that run. A wait ending tells you how long the caller waited. Check the worker's own status to determine whether it is still executing.

A private fork can retain navigation back to its parent without sending the parent every completion. For a supported `sessions_send` request with `watch: true`, inspect the `watched` result separately from the send result. Spawned workers have a requester return path.

If a user corrects the task during a run, keep the correction's message identity. A late acknowledgment must not cause a second copy of an already accepted correction to enter the queue.

## Recover an interruption

| Observation | Action |
| --- | --- |
| Parent connection lost | Locate the run and reconcile its current state before starting another one. |
| Worker completed, parent idle | Check completion delivery and whether a return subscription was requested. |
| Task stopped during a write | Read the destination. Record what landed and withdraw outstanding work for the stopped task. |
| Another request arrived during cancellation | Check both run IDs. Preserve the successor and its reply route. |
| Context compacted | Recover the objective, corrections, outstanding steps and completed effects from the [original records](08-memory-and-context.md). |

Goal usage can include several accepted requests. A cumulative usage total cannot tell you how full the current context window is.

## Test continuation

Start a request with two independent reads. Interrupt one, then resume. Check that the first result survives and the parent sends one answer combining both. Repeat with cancellation and a second, unrelated request. Verify the visible conversation as well as the worker records.

[Runtime source map](20-runtime-source-changes.md) · [Delivery](13-delivery-and-control-surface.md)
