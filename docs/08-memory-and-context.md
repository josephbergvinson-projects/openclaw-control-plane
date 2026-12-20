# Memory and context

A fresh session needs enough context to select the right sources. A resumed session also needs the user's corrections, completed actions and remaining work. Keep detailed records accessible by reference so that both paths can recover the originals.

```mermaid
flowchart TB
    P["Workspace instructions"] --> B["Session bootstrap"]
    H["Conversation and summary"] --> C["Current turn"]
    B --> C
    C --> Q{"What needs checking?"}
    Q -->|Previous decision| M["Search project records and open the original"]
    Q -->|Current state| S["Read the service or device"]
    M --> E["Reconcile evidence for this audience"]
    S --> E
    E --> D["Reply and record any durable change"]
```

[Diagram source](../diagrams/memory-tiers.mmd)

## What enters a session

The runtime defines bootstrap filenames in `src/agents/workspace-bootstrap-policy.ts`. In the reference source their order is `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, `USER.md`, `BOOTSTRAP.md` and the canonical root memory file. Availability, session type and size limits determine which text reaches the model.

| Session | Eligible workspace context |
| --- | --- |
| Ordinary private conversation | Applicable bootstrap files, including private root memory when available |
| Group or channel | The runtime removes root memory from bootstrap. The other instructions still need to suit the audience. |
| Native subagent | The bootstrap allowlist contains `AGENTS.md`. Supply the task-specific context explicitly. |
| Cron session | The allowlist includes `AGENTS.md`, `SOUL.md`, `IDENTITY.md` and `USER.md`. Carry the job inputs and route separately. |

Inspect `filterBootstrapFilesForSession` in `src/agents/workspace.ts` for the exact classification. A UI label is insufficient to identify a session type. Bootstrap rules describe initial inclusion. Retrieval and tool permissions have their own checks.

The installer places the detailed tool guide at `runbook/tools-reference.md`. Both that guide and `WRITING.md` require an explicit read when relevant. Keep the short directions to them in [AGENTS](../templates/AGENTS.example.md).

### Diagnose missing preferences

The reference runtime caps `USER.md` at 4,000 characters even when the general file budget is higher. Start a new session and compare a harmless preference near the end of the eligible file with the first compiled request. Do this before a memory search or subsequent turn can supply the fact. Check the file budget, total budget and actual profile before changing the prompt.

The skill catalog has a separate budget. The [example profile](../config/openclaw.preferences.json) allows 24,000 characters for skill names, descriptions and locations. If the runtime reports shortened descriptions, check the catalog with the relevant project open and its devices connected. Both can add skills. Raising this limit only affects catalogs that need the extra space.

If even a new session overflows on a short question, check the tool definitions in the first model request. The built-in setup helper should receive just its `openclaw` tool. Ordinary sessions can still discover tools from connected services.

## Maintain useful project context

For each project, keep one entry page with the current environment, work in progress, operating decisions and links to the records that support them. Route implicit project work through the project binding and this page. A new session should be able to identify the correct environment even when a user describes a product without naming its repository.

A refresh should update the current instruction in place. Move superseded details to dated evidence. Separate a proposal, a decision, deployed code and observed behavior. If two sources disagree, name the discrepancy and identify which one governs the immediate action.

Track the last successful coverage for each source. Revisit a small overlap to catch edits and late-arriving records. A capped query or failed authorization should leave that source's checkpoint intact. Report the gap alongside the sources that were checked.

## Retrieve the record that answers the question

1. Identify the claim. An earlier decision calls for the original conversation or document. Current state calls for a live read.
2. Choose the account and audience using [route selection](11-integrations-and-capability-routing.md).
3. Search for the relevant interval and open the record. Check revisions, scope and missing sources. A projection and its upstream feed count as one line of evidence.
4. Store stable decisions and pointers in the appropriate project record. Keep raw credentials and transient tool output out of memory.

A successful memory query during index maintenance can return usable results. Inspect pending source updates separately if freshness matters.

## Compaction and recovery

The [example profile](../config/openclaw.preferences.json) sets `keepRecentTokens` to 48,000. It enables the memory flush and sets `forceFlushTranscriptBytes` to `8mb`. These are example settings. Context availability also depends on the selected model, tool results and prompt size.

A memory flush writes durable facts. Compaction reduces active history. Index maintenance updates retrieval. Diagnose the operation actually in progress before treating a “saving memory” indicator as a stalled turn.

### When a model account reaches its limit

An agent may need to summarize a long investigation after it has already updated a shared document. Two independent choices matter here. The model account provides inference. The document account determines whose files the agent can read and change.

On a retry from a compacted transcript, the runtime can move to another eligible model account if the unavailable profile matches the active account, provider and model, and the runtime selected the account automatically. An explicit account pin stays in force. A limit on a different summary model does not displace the foreground account. These decisions leave the [service route](11-integrations-and-capability-routing.md) for the document intact.

A warm OpenAI Responses summary can reuse the conversation prefix. It uses the summary’s reasoning setting. The next task request keeps its own effort. If the account catalog changes before a continuation request goes out, the runner can refresh its view of the accounts and resume using the saved tool results. A refresh keeps the remaining retry budget.

Compaction has its own retry path. If the summary hits a usage limit, the runtime rechecks the remaining eligible accounts for that model before retrying. A user-selected account stays pinned. The summary and the account usage record are separate writes. If only the usage record fails, the runtime keeps the completed summary and logs a warning. Check the session checkpoint before replaying work.

If a required summary cannot finish, preserve the pending transcript and surface the limit. On resumption, check the document for the earlier edit before attempting to write again. The [source map](20-runtime-source-changes.md#context-accounts-and-sources) points to separate tests for switching accounts and preserving an unfinished request.

### Test what survives

Make a correction early in a long task, preserve a source reference and finish one observable step. Trigger ordinary compaction or resume a compacted fixture. Verify the correction, the source and the remaining steps. Confirm the completed step ran once.

[Scheduling](12-scheduling-and-background-work.md) · [Evaluation](22-evaluation-and-future-work.md)
