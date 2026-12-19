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

For a quick question, answer directly. For longer work, acknowledge the request once. Edit that message when you have a finding, a decision or a meaningful delay to report. Post the result separately so the reader can see a new reply. The last progress update stays in the conversation.

For one plain update at a time, merge these fields into `channels.discord.streaming`. Keep any other streaming settings you use.

```json
{
  "mode": "progress",
  "progress": {
    "commentary": true,
    "label": false,
    "maxLines": 1,
    "maxLineChars": 560,
    "toolProgress": false,
    "narration": false
  }
}
```

With these settings, assistant commentary updates one plain message. A text-only `message` checkpoint with `final: false` can update the same message while the original Discord request is active. The channel checks the account, conversation and source message before editing. A new request gets its own acknowledgement. Files, other destinations and final answers keep their own delivery paths.

To check a turn, compare the Discord message IDs. The acknowledgement and each edit share an ID. The final has a new ID. If only Discord shows an icon, file count or checklist, inspect the progress renderer before changing the assistant's instructions.

The final answer has its own message limits. The formatter keeps links intact and moves a heading with its first list item to a new post when they fit there. A short code block needs at least three lines for its opening marker, content and closing marker. If the caption uses up the space, the block can follow in a separate post. Check the actual post boundaries, including line endings, when debugging a broken link or an empty code block.

In Discord, once the assistant directly edits a message, automatic progress updates and cleanup leave that message alone. While the assistant waits for a worker, its visible acknowledgment gives the user a place to reply `Stop`. Only text the channel has already displayed can be kept this way. The worker’s private instructions stay out of chat.

Include the qualification that would change the reader's conclusion. If a collection was screened automatically and only some items received a full review, state both counts. Keep source links and supporting details in the deliverable.

A desktop screenshot or a file preview is an observation. Viewing it leaves the reply unchanged. To share a requested screenshot, attach the selected file to the intended message. Generated images still travel with the answer.

## Scheduled reports

Use the [report helper](../workspace/scripts/scheduled_report.py) for a scheduled check. The scheduler keeps the text in its run history. The Discord adapter turns a single structured report into one card, keeps the inspection link and disables mentions. Other destinations can read the same text.

| Result | Notification | What the reader needs |
| --- | --- | --- |
| OK | Quiet green | The outcome and any relevant figures |
| Back to normal | Quiet green | What recovered and the check that confirmed it |
| Attention | Amber | The problem and its effect |
| Action needed | Red | One specific **Next** step for the operator |

Keep the area in the title and the time in the footer. For example, a storage check can show each volume’s measured change in a separate field. A failed measurement calls for attention. A missing drive that someone must reconnect calls for action.

Use the job’s delivery destination for its normal report. For a Discord incident card, set the job’s `failureAlert` to an explicit announcement with `mode` set to `announce`, `channel` set to `discord` and `to` set to `channel:<id>`. The scheduler captures that choice when it queues the notice. It applies the card only when the resolved destination matches. An inherited route, direct message or webhook keeps its usual presentation.

Keep release notes in the changelog and follow-ups in the conversation where the work began.

## Reconnect without duplicating work

If a conversation keeps spinning, check `sessions.list` for `hasActiveSubagentRun` and inspect the child sessions. A child waiting for a result keeps its parent active. If restart recovery discarded its result, the old yield stays in history. Check for a newer run or active descendants before retrying the request.

Record the last confirmed message and the gap caused by the interruption. Reconcile the source channel, thread, account and message IDs with accepted input. Check for an existing reply or a completed external effect before replaying anything. A typing indicator or a disconnected client cannot establish whether a send reached the provider.

Discord checks the entire gap before accepting work. When the owner addresses the assistant in two independent top-level messages, each gets a separate turn in order. If the first is already queued, recovery starts at the next unclaimed message. A correction stays with the request it refers to. A `Stop` cancels earlier work. Check the channel if the relationship is unclear.

To test recovery, send two independent requests during a controlled outage and verify one answer to each. Repeat with one request already queued. Then test a correction and a stop separately. Check which work ran as well as which replies arrived.

## Voice and paired devices

For a voice request, check the selected server, wake name and speaker identity. A handoff to an action needs a task owner and a return destination. Confirm the result reaches the intended voice or text surface. When meeting recording is enabled, verify participant scope, end of recording, transcript coverage and delivery of the summary independently.

A room can permit transcription without allowing access to stored records. The meeting agent can still summarize the transcript with its selected model and account. If the recording has a transcript but only basic fallback notes, inspect the [summary request](20-runtime-source-changes.md#voice-and-delivery) before changing permissions.

When following a member between rooms, check that the old connection stopped receiving audio before the new room opened. The old meeting can finish its notes separately. If a reconnect opens an empty room, compare the recording session ID with the member’s current room and the last recorded leave event.

A missing profile detail can have a different cause. Voice loads trusted context for the speaker and room. An authorized agent can check a relevant source on demand even when it was left out of the initial prompt. Check the audience before speaking the result.

## Keep desktop work on the intended Mac

When several Macs are connected, the device named in the task takes priority. Otherwise, use the workspace’s designated desktop. Check that the device is online and that it offers the actions needed for the task. A recent connection or a familiar app name alone cannot tell you which display to use.

Check the running apps on that Mac before launching another copy. Use a fresh observation of the target window and keep input with the provider that owns it. If a click closes the window before acknowledgment, inspect the resulting state before clicking again.

For a labelled form, start with `list_windows` and inspect the target with `get_window_state`. On a CUA window, `includeScreenshot: false` returns the controls without a capture. If the selected Mac offers `run_steps`, use the current element references to fill related fields together. Check the returned values before submitting. A batch can complete only some steps, so reconcile the result before continuing. For visual work, use a fresh screenshot. Native Mac accessibility actions use a separate window reference and need an image.

For files, start with the app’s open command or Launch Services. If a step stalls or an expected window is missing, inspect the full display on the same Mac. Both window lists can omit a visible dialog. Check which app requested access, the resource involved and whether the task authorizes it. When the pointer is free, send a foreground click using `deliveryMode: "foreground"` with that fresh frame. Inspect the result in the app before retrying. A command can time out while the original action completes.

A supported sign-in is part of the task. For a browser form, use a matching saved login or secure entry bound to the site and account. When a native prompt appears, bring the intended window forward and use the enrolled credential for the account the prompt names. A Mac login can authorize a local step in a service sign-in. The service account and the Mac login have different credentials.

For an administrator prompt, check that the requested change belongs to the task. The Mac verifies that Apple’s SecurityAgent owns the form and that the selected username matches the enrolled local account. The app name in the prompt only describes who requested the change.

The [computer tool](../templates/TOOLS.example.md) passes an opaque, single-use reference to the Mac. The companion verifies the prompt owner, account and secure field locally. If it needs to move focus to that field, it checks the form again before entry. After submission, verify that the requested service or device is usable. A successful field write alone cannot establish that.

A password prompt alone is no reason to interrupt the user. Check which sign-in actions the current session can perform. If the next step really needs a person, such as touching a hardware key, ask once and wait. When the user chooses **Ready to recheck**, inspect the result before continuing. **Stop this task** cancels the attempt that asked for help, even if its tool stopped waiting for a reply.

[Session context](08-memory-and-context.md) · [Runtime source map](20-runtime-source-changes.md) · [Verification](15-evidence-audit-and-verification.md)
