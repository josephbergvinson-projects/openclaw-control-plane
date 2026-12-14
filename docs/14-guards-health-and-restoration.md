# Diagnose a failing installation

Start with the failing operation. A gateway can answer an RPC probe while a channel is disconnected, a worker has stopped or a scheduled job cannot reach its account. Check the layer that can explain what the operator observed.

## Find the owner

| Symptom | Inspect first | Next check |
| --- | --- | --- |
| A service cannot see its state | [Volume guard](../workspace/scripts/external_volume_guard.py) | Match the mounted filesystem and configured paths before allowing writes. A missing mount can expose an empty directory at the same path. |
| The wrong build runs | [Launch definitions](../workspace/scripts/openclaw_launchagent_integrity_guard.py) | Compare the loaded executable, arguments and working directory with the selected release. |
| Chat is unavailable | [Gateway health](../workspace/scripts/gateway_autoheal_cron.py) | Check process identity, RPC, readiness details and the affected channel separately. |
| A resumed task has no result | [Worker lifecycle](06-execution-and-durable-lanes.md) | Inspect startup recovery, the parent and child records, the last verified effect and the reply destination. |
| A tool fails in one workspace | [Account resolver](11-integrations-and-capability-routing.md) | Compare the actual account and tenant with the task's routing decision. |
| The host is running out of space | [Storage guard](../workspace/scripts/storage_headroom_guard.py) | Measure both filesystems, inspect current users of the paths and [classify the data](19-host-operations-and-backups.md). |
| Files appeared at the workspace root | [Workspace integrity](../workspace/scripts/workspace_integrity_guard.py) | Identify the producer and distinguish generated files from source and private notes. |

On macOS, launchd supervises the process. A gateway job depends on a working scheduler. When the gateway is entirely down, use the host's service controls. A degraded optional channel on a responsive gateway calls for a check of that channel. Release selection belongs to the [activation procedure](10-runtime-releases-and-promotion.md).

## Interpret account health

The [health audit](../workspace/scripts/openclaw_health_audit_cron.py) selects provisioned Google OAuth identities from the registry, deduplicates them and checks native refresh status. Small account-bound Gmail and Drive reads cover those two services. The audit also inspects relevant write grants without sending mail or creating events.

An empty account list leaves coverage unknown. For a timeout, missing grant or rejected refresh, record which provider operation failed. Recheck the intended account after recovery. A successful read from a fallback identity would answer a different question.

## Recover and verify

1. Save the current process, release, timestamp and failing operation. Identify effects that may already have occurred.
2. Use the existing owner to repair the failing binding, dependency or service. If the repair needs a rollback, use the matching release and state.
3. Check the operation again through its original entry point. For a worker, include delivery to the requester. For a scheduled job, inspect its next execution.
4. If a feature remains disabled, record the consequence, owner and condition for restoring it. The [issue example](../examples/known-issue.example.json) shows the fields.

[Verification](15-evidence-audit-and-verification.md) · [Backups and restoration](../workspace/runbooks/backups-and-restoration.md)
