# Which failures belong in the control plane?

Start with the first place where the observed behavior diverges from the request. A convincing answer can still have the wrong account, the wrong effect or the wrong audience.

| Symptom | First check | Likely place to make a change |
| --- | --- | --- |
| The assistant asks for project details it already has | Inspect the project selected for a fresh session and the source it actually opened | [Context and retrieval](08-memory-and-context.md) |
| A service appears unavailable | Compare account selection, workspace membership and permission for the requested action | [Integration route](11-integrations-and-capability-routing.md) |
| A second event appears after a timeout | Look for the first event by provider identifier before repeating the write | [Operation and readback](07-worked-example.md) |
| A worker finished and the user saw nothing | Find the child's completion, parent continuation and final message in order | [Worker ownership](06-execution-and-durable-lanes.md) |
| A scheduled task posted in the wrong channel | Inspect the saved delivery target and the destination actually used | [Scheduling](12-scheduling-and-background-work.md) |
| A green build has no effect on behavior | Match the running process to the selected release and state directory | [Promotion](10-runtime-releases-and-promotion.md) |
| The backup job ran but a restore failed | Reopen the recovery set and exercise the restore in isolation | [Recovery](19-host-operations-and-backups.md) |

## Example

An assistant reports no purchases from a store. The search returned zero matches in a ledger. A projection of the ledger also returned zero. Both answers depend on the same feed.

Check which accounts the ledger covers and when the feed last synchronized. If the relevant card is absent, look for the receipt and card evidence through the user's other authorized sources. Report what each source supports. A purchase can be confirmed at checkout while reconciliation against posted spending remains open.

A better query helps only after the relevant records are in scope. The [evidence guide](15-evidence-audit-and-verification.md) explains how to test that distinction.
