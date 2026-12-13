# Schedule and resume work

Use the gateway scheduler for work that needs a conversation, agent context or native delivery. Use the host scheduler for work that must still run when the gateway is offline. Give each recurring effect one scheduler.

```mermaid
flowchart TB
    C["Conversation follow-up"] --> G["Gateway scheduler"]
    H["Host maintenance"] --> L["Operating system scheduler"]
    G --> A["Resume the session or run an isolated job"]
    L --> B["Run a host helper"]
    A --> V["Check the intended effect"]
    B --> V
    V --> Q{"Where does the result belong?"}
    Q -->|Task| O["Originating conversation"]
    Q -->|Maintenance| R["Configured report or local record"]
```

[Diagram source](../diagrams/scheduling-layers.mmd)

## Choose a job

| Work | Mechanism | Inspect |
| --- | --- | --- |
| Continue an existing request | Session follow-up | Original session, requester, tools, stopping condition and reply destination |
| Research or consolidate project changes | Agent turn with an explicit project scope | Source coverage, checkpoint and updated document |
| Run a deterministic helper | Native command job | Interpreter, arguments, working directory, timeout and observed effect |
| Recover an unavailable service | Independent host job | Installed service definition, state root, bounded repair and health readback |

The [maintenance job template](../workspace/scheduler/maintenance-jobs.template.json) contains disabled examples. [Host templates](../workspace/host-templates.json) describe a separate rendering step. Review the rendered values against the installation before enabling a job.

## Preserve the original request

A follow-up needs a way to determine what has already happened. Save the goal, remaining step, original destination and condition for completion. An automatic turn may need the same paired device or account as the original task. Check the actual requester and tool bindings at dispatch. If a device was busy, observe its current state before resuming.

A current-session follow-up uses the relevant conversation's effort setting. An isolated job should have its own model and reasoning settings when these are intentional. Check both explicit configuration and the resolved run. A command-only job requires no model selection.

## Set the execution environment

Pin the interpreter, absolute helper path, working directory and state root. For a helper that invokes OpenClaw, check which CLI and Node.js binary it resolves under the scheduler. A command working in the operator's interactive shell can still fail with the service's environment.

Record the time zone and any stagger. For command payloads, an explicit `timeoutSeconds` of zero disables the wall-clock limit. Use that value only for work with an appropriate termination path. Decide how overlaps, interrupted runs and one-shot failures are handled.

## Route the result

A task update belongs in its originating conversation. Keep a runtime changelog for changes to the runtime or control plane. Scheduling a reminder or retry for a particular task belongs with that task. For a source publication, distinguish the published commit from the version actually serving requests.

Make the report reflect the real effect. A cleanup report can compare free space on each volume before and after. A project refresh can name the decisions that changed, the sources covered and any source still behind. Avoid separate notifications for every intermediate check.

## Verify one complete cycle

1. Read the saved definition, including the job ID, next run, payload and destination.
2. Observe a natural invocation under the scheduled identity. Compare its inputs with a manual test.
3. Check the resulting state directly. A completed process can still produce incomplete work.
4. Verify the user-visible report where one is expected. Confirm a completed one-shot will not fire again.
5. Exercise a delayed dependency and an interrupted run. Reconcile completed effects before retrying.

[Continuation](06-execution-and-durable-lanes.md) · [Maintenance](19-host-operations-and-backups.md)
