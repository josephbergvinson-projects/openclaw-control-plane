# System architecture

OpenClaw runs the gateway and the agent. The workspace tells the agent whose work it is doing, where the relevant sources live and how to recognize a finished task. Host services keep that installation available.

```mermaid
flowchart TB
    U["Chat, voice or app"] --> G["Gateway · requester and session"]
    G --> A["Agent · choose a source and an action"]
    W["Workspace · policy, memory and routes"] --> A
    A --> T["Tool or paired device"]
    T --> S["Service or local state"]
    S -->|Read back| V["Agent · compare with the request"]
    V --> D["Deliver to the originating conversation"]
```

[Diagram source](../diagrams/system-context.mmd)

## Ownership

| Question | Owner | Where to look |
| --- | --- | --- |
| Who sent the request and where should the reply go? | Channel adapter and gateway | [Delivery](13-delivery-and-control-surface.md) |
| Which project, account and operation fit the task? | Agent using workspace bindings and the resolver | [Routing](11-integrations-and-capability-routing.md) |
| Which settings apply to this turn? | Runtime configuration, selected profile and session overrides | [Configuration](../config/README.md) |
| What remains after a pause? | Session history, native goals and worker state | [Continuation](06-execution-and-durable-lanes.md) |
| What changed in the outside world? | Provider, device or filesystem that owns the object | [Verification](15-evidence-audit-and-verification.md) |
| Which code is serving requests? | Installed release, service definition and running process | [Release verification](10-runtime-releases-and-promotion.md) |

## Separate state by lifetime

A release contains executable code and dependencies. The workspace contains editable policy, project records, helpers and runbooks. Private state contains sessions, account grants, jobs and other mutable records. A release switch must preserve access to the intended workspace and state. A clean checkout alone cannot reproduce a running installation.

For a concrete storage layout, see [source, state and outputs](09-source-layout-and-artifacts.md).

## Extend the right layer

A preference for shorter replies belongs in the workspace. A second work account belongs in the registry and its provider binding. A reply sent to the wrong thread after a restart belongs in the runtime path that restores the destination. Repeating the preference or adding a second scheduler would leave that defect in place.

Use the [runtime source map](20-runtime-source-changes.md) to trace a change through its tests. The [evidence labels](03-capability-provenance.md) explain what each kind of verification establishes.
