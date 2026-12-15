# Why an agent needs a control plane

A model can reason about a goal from the context it receives. The surrounding software determines which records it sees, which tools can run, what survives a restart and where a result goes. A good model can still act on yesterday’s decision, use a valid login for the wrong project or lose track of a completed write.

The control plane keeps those responsibilities explicit. The agent can choose how to investigate a question. The workspace identifies the relevant sources and preferences. The runtime preserves the relationship between a task, its workers and the requester. The host keeps the workspace and mutable state available across releases.

## Find the first failure

Start with the first place where the observed behavior diverges from the request. A convincing answer can still have the wrong account, the wrong effect or the wrong audience.

| Symptom | First check | Likely place to make a change |
| --- | --- | --- |
| The assistant asks for project details it already has | Inspect the project selected for a fresh session and the source it actually opened | [Context and retrieval](08-memory-and-context.md) |
| A service appears unavailable | Compare account selection, workspace membership and permission for the requested action | [Integration route](11-integrations-and-capability-routing.md) |
| A retry creates a second deployment | Look for the requested revision and environment in the provider’s deployment history | [Operation and readback](07-worked-example.md) |
| A worker finished and the user saw nothing | Find the child's completion, parent continuation and final message in order | [Worker ownership](06-execution-and-durable-lanes.md) |
| A scheduled task posted in the wrong channel | Inspect the saved delivery target and the destination actually used | [Scheduling](12-scheduling-and-background-work.md) |
| A green build has no effect on behavior | Match the running process to the selected release and state directory | [Promotion](10-runtime-releases-and-promotion.md) |
| The backup job ran but a restore failed | Reopen the recovery set and exercise the restore in isolation | [Recovery](19-host-operations-and-backups.md) |

## When two sources are really one

An assistant reports no purchases from a store. The search returned zero matches in a ledger. A projection of the ledger also returned zero. Both answers depend on the same feed.

Check which accounts the ledger covers and when the feed last synchronized. If the relevant card is absent, look for the receipt and card evidence through the user's other authorized sources. Report what each source supports. A purchase can be confirmed at checkout while reconciliation against posted spending remains open.

A better query helps only after the relevant records are in scope. The [evidence guide](15-evidence-audit-and-verification.md) explains how to test that distinction.

## When the same symptom has different causes

A team asks for a report and gets an acknowledgment followed by silence. The worker may still be reading a large source. It may have finished while its parent stayed asleep. The answer may already exist in another thread.

Compare the source read, worker result, parent continuation and destination message in that order. A missing source calls for better retrieval. A lost continuation calls for a runtime fix. A wrong thread calls for fixing how the reply destination travels with the request. [Trace these paths in source](20-runtime-source-changes.md).
