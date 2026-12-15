# System architecture

The gateway connects conversations, scheduled jobs and devices to agent sessions. The agent makes decisions using the current request, its workspace and the results it observes. The host runs the gateway and maintains the installation across releases.

```mermaid
flowchart TB
    J["Scheduled work"] --> G["OpenClaw gateway"]
    C["Chat, voice and apps"] <--> G
    H["Host services"] -.->|Run and recover| G
    W["Workspace<br/>Policy, projects and memory"] <--> A["Agent session<br/>Model, effort and goal"]
    G <--> A
    S["Session state<br/>History and checkpoints"] <--> A
    A <--> K["Workers<br/>Delegate and resume"]
    A <--> T["MCP, APIs and CLIs<br/>Query and change services"]
    A <--> D["Browser and paired devices<br/>Observe and interact"]
```

[Diagram source](../diagrams/system-context.mmd)

Read from the top. A conversation or scheduled job reaches the gateway. The agent session draws on the workspace and its own history, then calls tools or delegates work. Results can change the next step, become project knowledge or go back to the requester. The dotted arrow shows the host’s responsibility for running and recovering the gateway.

## What extends OpenClaw

OpenClaw provides the gateway, sessions, model integration, tools and channels. The [source series](20-runtime-source-changes.md#review-a-patch) changes how those components cooperate. The [workspace](05-policy-and-authority.md) supplies the operator’s preferences, project knowledge and service bindings. Local helpers handle work such as [checking scheduled effects](../workspace/scripts/operation_effect_predicate.py) and [activating a release](../workspace/scripts/openclaw_runtime_activate.py).

Three boundaries explain much of the design.

- **The context window and the project record.** A session can compact its history. The original sources, decisions and prior effects still need to be available when a later turn needs the details. [Memory and context](08-memory-and-context.md)
- **The conversation and the operation.** A verified requester can correct an active task. A worker result or a retrieved document supplies information. The agent must still resolve the identity, target and audience of a proposed action. [Authority](05-policy-and-authority.md) · [Routing](11-integrations-and-capability-routing.md)
- **The running process and the outside world.** A connection can close after a provider accepts a write. Recovery needs both the runtime’s record of what it attempted and an observation from the destination. [Interruption handling](06-execution-and-durable-lanes.md#recover-an-interruption)

## Ownership

| Question | Owner | Where to look |
| --- | --- | --- |
| Who sent the request and where should the reply go? | Channel adapter and gateway | [Delivery](13-delivery-and-control-surface.md) |
| Which project, account and operation fit the task? | Agent using workspace bindings and the resolver | [Routing](11-integrations-and-capability-routing.md) |
| Which settings apply to this turn? | Runtime configuration, selected profile and session overrides | [Configuration](../config/README.md) |
| Which model and account served a resumed turn? | Model selection and inference account recovery | [Model settings](../config/README.md#model-and-context-preferences) · [Recovery code](20-runtime-source-changes.md#context-accounts-and-sources) |
| What remains after a pause? | Session history, native goals and worker state | [Continuation](06-execution-and-durable-lanes.md) |
| What changed in the outside world? | Provider, device or filesystem that owns the object | [Verification](15-evidence-audit-and-verification.md) |
| Which device acted on the screen? | Computer tool, gateway and paired node | [Browser and desktop](20-runtime-source-changes.md#browser-and-desktop) |
| Did the intended person receive the result? | Requester routing, channel adapter and destination | [Delivery evidence](13-delivery-and-control-surface.md#reconnect-without-duplicating-work) |
| Which code is serving requests? | Installed release, service definition and running process | [Release verification](10-runtime-releases-and-promotion.md) |

## Separate state by lifetime

A release contains executable code and dependencies. The workspace contains editable policy, project records, helpers and runbooks. Private state contains sessions, account grants, jobs and other mutable records. A release switch must preserve access to the intended workspace and state. A clean checkout alone cannot reproduce a running installation.

For a concrete storage layout, see [source, state and outputs](09-source-layout-and-artifacts.md).

## Extend the right layer

A preference for shorter replies belongs in the workspace. A second work account belongs in the registry and its provider binding. A reply sent to the wrong thread after a restart belongs in the runtime path that restores the destination. Repeating the preference or adding a second scheduler would leave that defect in place.

Use the [runtime source map](20-runtime-source-changes.md) to trace a change through its tests. The [evidence labels](03-capability-provenance.md) explain what each kind of verification establishes.
