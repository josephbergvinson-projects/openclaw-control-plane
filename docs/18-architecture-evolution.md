# Where a change belongs

Trace a failure to the first place the system loses something it needs. For a reply sent to the wrong channel, compare the destination at intake, delegation, resumption and delivery. If the scheduler dropped the thread ID, another reminder in the writing guide cannot repair it.

## Choose an owner

| What needs to change | Edit here | Check for regressions |
| --- | --- | --- |
| The assistant's judgment about when to investigate further | [Workspace policy](05-policy-and-authority.md) | Try a similar task in a different domain. A short, clear question should still get a short answer. |
| Which organization a service belongs to | [Registry and resolver](11-integrations-and-capability-routing.md) | Use similarly named resources in two accounts. Verify which provider answered. |
| Which decisions survive a long session | [Memory sources](08-memory-and-context.md) for durable facts, [runtime](20-runtime-source-changes.md) for compaction and retrieval | Test both a fresh session and a continuation after compaction. |
| Who hears about a worker's progress | [Session and delivery code](06-execution-and-durable-lanes.md) | Try a spawned worker, a private fork and an explicit watch. |
| How the application performs a click | [Device provider](20-runtime-source-changes.md#browser-and-desktop) | Observe a window, act on it and verify the result on the same device. |
| When a job runs | [Existing scheduler](12-scheduling-and-background-work.md) | Change the saved definition and inspect its next execution. |
| Which executable is running | [Release and service bindings](10-runtime-releases-and-promotion.md) | Compare a normal launch and a restart with the release seal. |

## Keep instructions short

A useful instruction generalizes beyond its example. Ask the assistant to check the source that can settle the question, keep the user's full scope and complete independent work before reporting a blocker. Put service-specific steps in the route's runbook. Put deterministic checks, such as comparing a workspace ID, where the value is available.

## Review an upstream change

1. Identify the upstream component that owns the behavior. Reproduce the issue on the selected base using a small case.
2. Apply the same check to the reconstructed release. Compare results, resource use and failure handling.
3. If upstream covers the behavior, remove the redundant override and keep the regression case. If a difference remains, isolate it in the smallest component that can fix it.
4. Update the [source map](20-runtime-source-changes.md) and the affected guide. Keep reconstruction inputs together in the [runtime package](../runtime/README.md). Git records how the implementation evolved.

[Evaluation](22-evaluation-and-future-work.md) · [Contributing](../CONTRIBUTING.md)
