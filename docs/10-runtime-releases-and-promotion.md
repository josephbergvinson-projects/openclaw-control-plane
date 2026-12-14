# Promote and verify a release

This chapter covers upgrades on a configured macOS host. For an empty machine, use [first installation](17-adoption-guide.md) to establish a working predecessor. For a source review, stop after [reconstruction](../runtime/README.md).

```mermaid
flowchart TB
    S["Pinned source and dependencies"] --> C["Build and seal a candidate"]
    C --> R["Rehearse migration and recovery on a copy"]
    R --> P{"Ready and idle?"}
    P -->|No| H["Keep the serving release"]
    P -->|Yes| Q["Drain, stop and capture state"]
    Q --> A["Activate the selected release"]
    A --> V{"Loaded build and ordinary task agree?"}
    V -->|Yes| D["Record acceptance and retain rollback"]
    V -->|No| F["Reconcile effects and restore the verified predecessor"]
```

[Diagram source](../diagrams/runtime-promotion.mmd)

## Prepare the candidate

1. Select a release package. Compare the upstream tag, commit and tree with its manifest. Reconstruct the source and any platform overlay you intend to ship.
2. Build with the package's tool versions. Use [the staging helper](../workspace/scripts/stage_runtime_release.py) to create a separate candidate. Inspect the packaged dependencies and build identity.
3. Seal the candidate with [the activation helper](../workspace/scripts/openclaw_runtime_activate.py). Record the seal, source commit, platform, toolchain and target installation together. Rebuild and reseal if any input changes.
4. Rehearse the upgrade and restoration on a copy. Compare the configuration, service definitions, expected authentication order, account availability and persisted permissions. Read the [native state prerequisites](../workspace/runbooks/runtime-activation.md#native-state-prerequisites) before the first rehearsal.

For a package or schema change, capture what the candidate's native Doctor actually migrates. Inspect the resulting schema and configuration, including any change in where the local socket credential is stored. A compatible migration can preserve effective permissions while moving the underlying record.

## Switch under one owner

Use the [activation runbook](../workspace/runbooks/runtime-activation.md#promotion-and-recovery) for the exact sequence and required inputs.

| Stage | Required observation |
| --- | --- |
| Drain | Active requests have settled. Scheduled work and competing supervisors cannot restart the services mid-switch. |
| Snapshot | Gateway and node are stopped. The snapshot identifies the selected predecessor, configuration, state and service definitions. |
| Activate | The helper binds a single start attempt to the seal and snapshot. It verifies the selected target before an applicable migration and before start. |
| Verify | The gateway starts first, then the node. Check the activation result, actual process and loaded release. |
| Accept | An ordinary request through the intended client completes with the correct account, tools and reply route. |

If the candidate changes persisted state, check the native migration receipt and the observed post-migration bindings. A zero exit status alone cannot establish that the write happened.

### Explicit Node security transition

A managed Node.js change also affects the executable that receives macOS permissions. Include the managed selector, two compatibility links and CLI wrapper alongside the base snapshot. Review the pinned executable hashes, previous targets and candidate permissions with the [managed Node procedure](../workspace/runbooks/runtime-activation.md#managed-node-transitions).

After activation, perform a fresh capture and inspect a recognizable, harmless screen element through the intended provider. An installed permission record cannot establish the content of a captured image. Keep private screen material out of published build evidence.

## If activation fails

Read the terminal record and determine whether the start was consumed. Inspect the live selector, service processes and any externally visible effects before taking action. Use the same helper's `restore` path with the original bindings when recovery is required. A second blind start can obscure the original state.

Verify the predecessor's process, state, authenticated channel and one real capability. Keep failed-attempt evidence separate from restoration evidence. Retire obsolete releases only after resolving the [active and rollback dependencies](19-host-operations-and-backups.md).

[Source layout](09-source-layout-and-artifacts.md) · [Health and recovery](14-guards-health-and-restoration.md)
