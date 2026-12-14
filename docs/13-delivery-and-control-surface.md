# Delivery, Discord controls and voice

A task has three observable outcomes. Work completed, the requested effect exists, and the requester received an accurate answer. Check each where it happened.

```mermaid
flowchart TB
    T["Tool or worker finishes"] --> E["Verify the requested effect"]
    E --> R["Construct the answer for this audience"]
    R --> S["Send through the bound channel and thread"]
    S --> Q{"Delivery confirmed?"}
    Q -->|Yes| D["Record the message identity"]
    Q -->|Uncertain| C["Check channel history before retrying"]
    C -->|Found| D
    C -->|Absent and safe to retry| S
```

[Diagram source](../diagrams/delivery-path.mmd)

## Discord controls

| Intent | What to do | What to check |
| --- | --- | --- |
| Start an objective | Use `/goal` in the intended conversation and choose the start action | The saved objective and the session doing the work |
| Change effort in a thread | Use `/think` and select a supported effort, including Persistent when available | The following turn uses that setting. A sibling thread keeps its own choice. |
| Return to ordinary effort | Select the normal effort in the same thread | The next turn, including an active goal continuation, resolves the new choice. |
| Stop work | Target the active request in its conversation | The intended run stops, any issued effects are reconciled and unrelated work survives. |

Persistent is an explicit choice for that conversation. A new fork from a thread using Persistent starts with its profile default. A long-lived goal and a thread setting are independent. Inspect the registered command options for the selected account and model.

A command acknowledgment can be private to the invoking user. When reconstructing a missing request, use the native session and goal records alongside channel history. An acknowledgment shows admission. The result still needs to reach the correct conversation.

## Progress and final answers

Use progress for a material finding, a real delay or a decision that changes the outcome. Repeated promises to continue provide little information. Edit the existing progress message when the channel supports it and keep a single clear final result.

Include the qualification that would change the reader's conclusion. If a collection was screened automatically and only some items received a full review, state both counts. Keep source links and supporting details in the deliverable. An image collected for inspection stays private unless the requested result includes sharing it.

## Reconnect without duplicating work

Record the last confirmed message and the gap caused by the interruption. Reconcile the source channel, thread, account and message IDs with accepted input. Check for an existing reply or a completed external effect before replaying anything. A typing indicator or a disconnected client cannot establish whether a send reached the provider.

Discord checks the whole gap before accepting a request. When the same owner addresses the bot separately in each top-level message, it can recover the requests in order. A Stop cancels earlier work. If the first request is already in the queue, recovery resumes with the next unclaimed message. A reply that corrects the original stays with that request. If the relationship is unclear, check the channel before acting.

Test two messages during a controlled outage. Verify both inputs are represented once, the final answer addresses the latest instruction and the thread contains no duplicate response. Repeat with a stop or correction arriving during a worker return.

## Voice and paired devices

For a voice request, check the selected server, wake name and speaker identity. A handoff to an action needs a task owner and a return destination. Confirm the result reaches the intended voice or text surface. When meeting recording is enabled, verify participant scope, end of recording, transcript coverage and delivery of the summary independently.

For a desktop interaction, use a fresh observation of the target window. Keep subsequent input with the provider that owns that window. If a click closes it before acknowledgment, inspect the resulting state before clicking again. A disconnected device's last reported version is useful inventory information. A live operation requires a current connection.

[Session context](08-memory-and-context.md) · [Runtime source map](20-runtime-source-changes.md) · [Verification](15-evidence-audit-and-verification.md)
