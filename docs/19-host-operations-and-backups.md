# Maintain the host and recover data

Start with [host setup](../workspace/runbooks/host-maintenance.md) for service definitions and [backup operations](../workspace/runbooks/backups-and-restoration.md) for recovery. Choose what must stay local, what can be regenerated and what needs an independent copy.

## Classify before cleaning

| Data | How to handle it |
| --- | --- |
| Working memory, operator records, active projects and session state | Keep them available to the running installation. Check the mounted volume before writes. |
| Installed release, active candidate and rollback material | Trace the service selector, app, seals and recovery dependencies. Use [release retention](../workspace/scripts/openclaw_runtime_release_retention.py) for eligible releases. |
| Completed test outputs, caches and old builds | Confirm the producer, inactivity and regeneration path. Remove disposable outputs directly. |
| Linked Git worktrees | Inspect status, ignored files, worktree locks, dependent paths and branch or detached commit reachability. Use Git to retire verified copies. |
| Container images and volumes | Identify the engine, project and consumers. A stopped database may still be the sole copy of a dataset. |
| Valuable material that no longer needs local access | Retain a separate recovery copy. Verify the object, contents and restoration before retiring the local copy. |

A clone, hard link or snapshot can share physical storage. Measure free bytes on each filesystem before and after the run. Report the actual change, concurrent activity, items held and anything that failed. Adding the apparent sizes of deleted trees can greatly overstate the result.

## Operate the cleanup

The [storage cleaner](../workspace/scripts/openclaw_storage_prune.py) selects known outputs. The [headroom guard](../workspace/scripts/storage_headroom_guard.py) checks capacity. Inspect the configured roots and proposed actions before enabling cleanup. Keep one schedule for the same purpose.

An effective pass checks both the internal disk and external volumes, clears eligible items and measures again. If a volume remains low, inspect whole superseded build and test directories. Check active consumers, unique edits and rollback dependencies before widening the selection. [Scheduling](12-scheduling-and-background-work.md) covers delivery of one useful report.

Keep the disk check and its follow-up in one scheduled run. Measure each volume, prune known disposable outputs, run a deeper pass if a volume is below the configured target and measure both volumes again. Use the final measurements in [one report](13-delivery-and-control-surface.md#scheduled-reports). If a volume disappears during the run, report that measurement as unavailable and avoid creating a directory under the missing mount.

## Inspect a container engine

For a machine with an OrbStack context, these commands identify the selected engine and its objects.

```sh
docker context ls
docker --context orbstack info
docker --context orbstack ps -a
docker --context orbstack volume ls
docker --context orbstack system df -v
```

Other contexts can point at unrelated engines. Use the application's supported export and restore mechanisms for data you need. Keep shared development services and local test environments distinct, especially when a staging site shares a production backend.

## Prove recovery

A rollback snapshot pairs a stopped state with its release. A host backup covers the data needed to recover the machine. Test the two paths independently.

For optional [Backblaze setup](../workspace/runbooks/backblaze-bootstrap.md), verify enrollment, selected volumes, exclusions and recent upload activity. Confirm retention for files removed locally. If an archive must remain recoverable independently of local deletion, verify the archive destination and retention policy before relying on it.

Restore a representative item into an empty destination. Check content, metadata and application readability. For databases, use a consistent snapshot and open the restored copy in isolation. Keep scheduled jobs and outbound delivery disconnected during the test. Record the recovery point and any uncovered sources privately.

[Health and recovery](14-guards-health-and-restoration.md) · [Promotion](10-runtime-releases-and-promotion.md)
