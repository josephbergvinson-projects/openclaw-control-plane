# Runtime source map

These paths are relative to the **reconstructed OpenClaw checkout**. They point to the code behind the [architecture](04-system-architecture.md). The control plane repository contains the [package and patches](../runtime/README.md), workspace helpers and inspection tools.

After [reconstruction](../runtime/README.md), inspect the staged changes before making the local build commit.

```sh
git diff --cached --stat
git diff --cached -- src/cron extensions/discord/src/monitor
git diff --cached --name-only -- '*test.ts' '*Tests.swift'
```

After committing, use `git diff HEAD^ HEAD` with the same path filters.

## Review a patch

Start with the [patch series](../runtime/manifest.json) and the [corresponding diffs](../runtime/patches/). Each row below gives a failure to rule out. In the control plane checkout, `git apply --stat runtime/patches/013-*.patch` lists the affected files without applying the patch. In the reconstructed checkout, run the relevant tests below.

| Patches | What must survive a change |
| --- | --- |
| 001–003 | A request retains its identity through plugin dispatch and session storage. A memory search still works when the index format changes. |
| 004–006 | An account switch during compaction preserves the task. A child gets the intended tools and delivers its result to its requester. |
| 007–009 | A restart keeps separate requests distinct. A scheduled retry checks which effects and replies already succeeded. |
| 010–012 | A browser or computer action uses the observed target. Transcript finalization uses the recorder that owned that visit. |
| 013–014 | Discord handles voice and message delivery in `extensions/discord/`. A channel change drains the old recording and edited progress keeps the final reply. |
| 015–016 | The installed client reports its own version and session state. Check the UI and the gateway separately when they disagree. |
| 017 | Developer tooling, configuration baselines and operator documentation agree with the reconstructed runtime. |

To verify session activity, follow a child task through patches 006 and 009. A waiting child or active descendant keeps the parent busy. A discarded child that has finished clears the indicator. In patch 016, the team row uses the same attention state as the individual session. Reading a failed run clears its warning while keeping the error in history.

### Where the extension meets the host

Patches 013 and 014 change only `extensions/discord/`. The host also needs to know who can edit or stop a running request. In patch 007, `src/channels/inbound-event/host-context-builder.ts` binds the verified participant to the incoming turn. Follow that identity through `src/channels/message-access/verified-discord-participant.ts` into `src/auto-reply/reply/source-message-revision.ts` and `src/auto-reply/reply/active-requester-stop.ts`.

When changing this boundary, check that a correction reaches the same operation and that a different participant or a retired session cannot redirect it. Start with `src/channels/message-access/discord-requester-read.test.ts` and `src/auto-reply/reply/source-message-revision.test.ts`.

The portable source includes the client and extension code. The optional [Apple distribution](21-native-runtime-reconstruction.md) adds the pinned native dependency after the source series. Verify that variant separately.

## Follow an incoming request

| Question | Entry point | What to trace |
| --- | --- | --- |
| Which Discord message started the task? | `extensions/discord/src/monitor/message-handler.preflight.ts` and `extensions/discord/src/monitor/requester-input.ts` | Account, requester, referenced message, attachments and destination. |
| What did a dashboard turn inherit? | `src/gateway/server-methods/chat-send-dashboard-authority.ts` and `src/gateway/server-methods/chat-send-session-settings.ts` | Authenticated source, session and effective settings. |
| Why did a thread keep or lose its effort setting? | `extensions/discord/src/monitor/native-command.options.ts`, `src/gateway/server-methods/sessions-patch-engine.ts` and `src/gateway/session-create-inheritance.ts` | Inspect the offered options, saved change and inheritance into a new session separately. |
| Which options reached the model? | `extensions/codex/src/app-server/thread-requests.ts` | Compare the requested model, effort and response verbosity for a new and resumed thread. |
| What happened during a disconnect? | `extensions/discord/src/monitor/outage-history.ts` and `extensions/discord/src/monitor/ingress.ts` | Compare source IDs with queue entries and replies. Separate requests can arrive together after a restart. |
| Did the answer reach the right thread? | `extensions/discord/src/monitor/source-message-revisions.ts` | Match the thread to its visible Discord parent, including messages sent through a proxy. |
| Did each progress update start a new message? | `extensions/discord/src/channel-actions.ts` and `extensions/discord/src/active-turn-thread-route.ts` | Compare plain text checkpoints with commentary in the same request. Check that both edit the same message and that the final has a new ID. |
| Did the acknowledgment vanish while a worker ran? | `src/auto-reply/reply/waiting-status.ts` and `extensions/discord/src/monitor/message-handler.draft-preview.ts` | Check that Discord accepted the acknowledgment and the same message ID remains available for a reply while the result is pending. |
| Did an edited status disappear? | `extensions/discord/src/draft-stream.ts` and `extensions/discord/src/draft-ownership.ts` | Compare the explicit edit with later preview updates and cleanup for the same message ID. |

To verify a change, run the tests for the behavior you touched.

- **Receipt and recovery.** Use `extensions/discord/src/monitor/message-handler.ingress-recovery.test.ts`, `extensions/discord/src/monitor/outage-history.test.ts` and `extensions/discord/src/monitor/outage-install-checkpoint.test.ts`. Check the source IDs against the queue before and after reconnecting.
- **Progress and edits.** Use `src/auto-reply/reply/waiting-status.delivery.test.ts` for ordinary and queued turns. Then check the visible result with `extensions/discord/src/monitor/message-handler.process.draft-final.test.ts` and `extensions/discord/src/actions/message-bodies.test.ts`.
- **Reply style.** Compare the model text with each Discord edit. Check `src/agents/system-prompt-policy-sections.ts` for repeated narration and `extensions/discord/src/monitor/message-handler.draft-preview.rest.test.ts` for labels or stale lines. Check the final answer separately. A successful delivery can hide a badly formatted preview. For long answers, check the paragraph, list, link and code samples in `extensions/discord/src/chunk.test.ts`.
- **Effort and forks.** Use `extensions/discord/src/monitor/native-command.think-autocomplete.test.ts` and `src/gateway/session-create-inheritance.test.ts` for the command list and fork behavior.

## Delegation and scheduled work

If a parent returns before its workers, check the original run in `src/cron/isolated-agent/run.automation-result.test.ts`. The parent has one opportunity to collect the remaining work within its time budget. A missing result stays incomplete. When a worker finishes during delivery, the parent’s answer takes precedence over a late worker preview. Check `src/cron/isolated-agent/delivery-dispatch.double-announce.test.ts` for that race.

Compare the run outcome, delivery to the destination and repair alert separately. `src/gateway/server-cron-notifications.test.ts` checks platform receipts. `ui/src/pages/cron/cron-page.attention.test.ts` checks when the UI should date a warning retained from an earlier run.

- **Child run.** Start at `src/agents/subagents/spawn/subagent-spawn.ts`. Match the child to its requester, then follow `src/agents/subagents/announce/subagent-announce-dispatch.ts` and `src/agents/subagents/requester-final-attachment.ts` to the result.
- **Private fork.** Check `src/agents/tools/sessions-send-executor.ts` and `src/agents/tools/sessions-send-followup.ts`. A navigation relationship and a request for later status updates are different things. See `src/agents/tools/sessions-send-followup.test.ts`.
- **Scheduled continuation.** Inspect `src/cron/execution-context-admission.ts`, `src/cron/session-run.ts` and `src/cron/isolated-agent/session.ts`. Compare the requesting identity and session with the actual tool access and thread setting.
- **Retry or stop.** Check `src/cron/service/delivery-attempt-fence.ts` and `extensions/discord/src/monitor/requester-stop.ts`. Confirm the domain effect and any reply that arrived before retrying.

## Context, accounts and sources

For a worker collecting evidence, verify that a permitted read actually reaches its provider. `src/agents/agent-tools.collector.integration.test.ts` exercises the read and rejects writes. `src/agents/agent-tools.create-openclaw-coding-tools.test.ts` checks that tools added during setup remain callable when the same background command resumes.

| Symptom | Inspect | Test |
| --- | --- | --- |
| A worker loses tools on a scheduled run, handoff or resume | Set `tools.subagents.inheritProfileTools` to `true` to keep the target profile’s tools in native background work for an owner or a schedule. The host checks the request and current grant on each handoff. A delivery channel alone supplies no sender identity. Account and sender permissions still apply. | `src/agents/delegated-tool-policy.test.ts`, `src/agents/subagents/spawn/subagent-spawn.test.ts` |
| A scheduled worker can see a tool but cannot read company transcripts or use a requester connection | Native background workers keep the scheduled caller and the creator’s existing connection through nested handoffs while the runs remain active. The target profile still selects the provider and checks access. | `src/cron/isolated-agent/run.account-policy.test.ts`, `src/agents/scheduled-requester-mcp.test.ts` |
| An MCP connection count includes a grant that needs a new sign-in | The count uses the same authorization check as an individual connection. A saved token alone cannot make a blocked refresh count as connected. | `src/agents/mcp-oauth-requesters.test.ts` |
| A valid command fails because its display title is long | The command can run. The display formatter shortens its label. | `src/agents/tool-display-exec-title.test.ts` |
| Chat shows an unknown outcome while a script is still running | The client recognizes the provider’s background progress receipt. It keeps failures and missing final results visible. | `ui/src/pages/chat/components/chat-tool-card-row.accessibility.test.ts` |
| Long local chats hit the Mac reader’s size limit | When the local worker supplies a Codex catalog, the Mac app advertises the item reader for the same source. Large histories can load in pages. | `apps/macos/Tests/OpenClawIPCTests/MacNodeModeCoordinatorTests.swift` |
| A Mac chat opens on a full page of tool activity | When the latest catalog page has only tool activity, the existing history loader requests one earlier page on opening. Normal paging remains available. | `ui/src/pages/chat/chat-pane-history.test.ts` |
| A direct reply to a scheduled question waits behind the task that asked it | The current owner can answer the live question in its original conversation. The gateway checks the account, sender and exact delivered message. A written explanation can reopen the problem without declaring a required step complete. | `src/auto-reply/reply/reply-tool-authority.requester.test.ts` and `extensions/discord/src/question-finalization.test.ts` |
| An internal process check surfaces a misleading error | Quiet checks and command results stay in separate batches. The host records check errors locally and can still deliver useful updates and command failures. | `src/agents/bash-tools.exec-background-followup.test.ts` and `src/auto-reply/reply/session-event-batch.test.ts` |
| A busy chat asks for a process log after the command has ended | When a command exits, the host withdraws its pending quiet notice. The completion still reports the result. A notice that has already started a turn leaves that turn running. | `src/agents/bash-tools.exec-background-followup.test.ts` |
| A command stops before it can return a process handle | `src/agents/exec-tool-timeout.ts` gives Codex enough time to wait for a foreground command or a delayed handoff on the gateway and in a sandbox. The embedded watchdog can still recover a stalled launch. The running process keeps its own deadline and cancellation rules. | `src/agents/bash-tools.exec-target.test.ts` |
| A long Codex chat opens empty on a paired Mac | `apps/macos/Sources/OpenClaw/NodeMode/MacNodeCodexThreadCatalog.swift` reads indexed sessions in item pages. `extensions/codex/src/session-catalog-transcript.ts` keeps the native cursor across pages within a turn. | `extensions/codex/src/session-catalog-node-listing.test.ts` and `apps/macos/Tests/OpenClawIPCTests/MacNodeCodexThreadCatalogTests.swift` |
| A Mac home folder appears under a login name instead of Personal | `ui/src/lib/sessions/catalog-session-groups.ts` keeps the original directory as the group key. An explicit group takes priority. | `ui/src/lib/sessions/catalog-project-grouping.test.ts` |
| A finished task still shows activity | `src/agents/subagents/registry/subagent-session-metrics.ts` and `src/gateway/session-utils-display.ts` | `src/gateway/session-utils.subagent.test.ts` |
| A short burst interrupts a checkpoint | `src/agents/sessions/compaction/checkpoint.ts` uses the upstream retry window in `src/agents/failover/retry-evidence.ts`. A brief limit can use the remaining cold attempt. A provider delay, shared quota or exhausted account goes to profile recovery. | `src/agents/sessions/agent-session-small-context-compaction.test.ts` and `src/agents/sessions/compaction/checkpoint.test.ts` |
| A message sent during compaction arrives after the final answer | `src/sessions/session-controller.steer.ts`, `src/auto-reply/reply/agent-runner-steer-adoption.ts` and `src/agents/embedded-agent-runner/run/attempt-stream-prepare.ts` | `src/auto-reply/reply/source-message-revision.test.ts` and `src/auto-reply/reply/agent-runner-steer-adoption.worker.test.ts` |
| A summary loses a tool result after a large chat read | `src/agents/sessions/session-manager-hydration.ts` and `src/agents/sessions/agent-session-compaction.ts` | `src/agents/sessions/agent-session-compaction-bounded-view.test.ts` |
| A task loses scope after compaction | `src/agents/sessions/compaction/checkpoint.ts` | `src/agents/sessions/compaction/checkpoint.test.ts` |
| A retry after compaction uses an unexpected account | `src/agents/embedded-agent-runner/run/attempt-recovery.ts` | `src/agents/embedded-agent-runner/run/attempt-recovery.test.ts` compares automatic selection, an explicit pin and mismatched accounts, models or providers. |
| A usage limit interrupts a summary | `src/agents/embedded-agent-runner/compact.ts` and `src/agents/embedded-agent-runner/run/auth-controller.ts` | `src/agents/embedded-agent-runner/run/compaction-usage-limit.test.ts` |
| A summary takes the task’s reasoning effort | `src/agents/sessions/agent-session-compaction.ts` | `src/agents/embedded-agent-runner/run/request-boundary-compaction.test.ts` checks both outgoing requests. |
| An account refresh interrupts a continuation | `src/agents/embedded-agent-runner/run-loop.ts` | `src/agents/embedded-agent-runner.superseded-preparation.test.ts` checks that the request and completed tool work survive. |
| An account update fails during compaction | `src/agents/embedded-agent-runner/direct-compaction.ts` | `src/agents/embedded-agent-runner/compact.auth-fallback.test.ts` checks that a failed usage write preserves a completed summary, the next eligible account or the original limit on a pinned account. |
| A local index is rebuilding | `extensions/memory-core/src/memory/manager-search-orchestration.ts` | `extensions/memory-core/src/memory/manager-search-upgrade.test.ts` |
| An existing memory database starts slowly | `packages/memory-host-sdk/src/host/memory-schema.ts` | `packages/memory-host-sdk/src/host/memory-schema-admission.test.ts` |
| A page has visible information absent from the extract | `src/agents/tools/web-fetch-visibility.ts` and `src/web-fetch/content-extractors.runtime.ts` | `src/agents/tools/web-fetch-visibility.test.ts` and `src/web-fetch/content-extractors.runtime.test.ts` |

For a short follow-up in a long conversation, compare the anchored estimate with the hard prompt budget in `src/agents/embedded-agent-runner/run/request-boundary-compaction.test.ts`. If the requester corrects a buffered answer, check the sender, thread and reply reference in `src/agents/embedded-agent-subscribe.reply-source.test.ts`. A correction in the same exchange can replace a plain text draft. Replies with attached media or explicit destinations stay separate.

A screenshot-heavy conversation can hit the chat byte limit midway through a tool exchange. Before summarizing a clipped view, the transcript worker reloads the active range from the last checkpoint, including the messages it retained. The ordinary chat read stays bounded.

Both direct replies from the requester and queued messages keep their original place while a summary is in progress. When a checkpoint replaces the running attempt, the same task can accept the reply on the next attempt. If compaction skips the checkpoint, the current attempt can still accept it. Check that the resumed request includes the reply once and that it appears once in the conversation before the final answer.

When investigating a summary, check `qualityDegraded` and `summaryRefused` on `embedded_run_compaction_end`. A completed write can still carry a warning. For an older run, check `details.qualityDegraded` on the saved compaction entry and compare the summary with the original transcript.

Account enrollment and refresh use the upstream auth profile store, including `src/agents/auth-profiles/oauth-manager.ts`. Check the selected account before and after recovery. A switch that completes the task can still leave the original account unavailable.

## Browser and desktop

Use `list_apps` on the selected device. A unique exact display name can resolve to the current application. For ambiguous matches, keep the returned application reference intact. A window reference scopes the next observation to that window. Check `src/agents/tools/computer-tool.node-resolution.test.ts` and `extensions/cua-computer/src/commands.test.ts`.

For a form, check the observed browser origin and field in `extensions/browser/src/browser-credential-observation.ts`. For a paired desktop, begin at `src/agents/tools/computer-tool-node.ts` and `src/gateway/server-methods/computer.ts`. Identify the device and the provider that produced the observation.

| Operation | Owner |
| --- | --- |
| Missing sign-in actions | Compare the active computer tool with the declaration in `extensions/codex/src/app-server/dynamic-tools.ts`. The test in `dynamic-tools.test.ts` checks that a running session can discover secure entry. |
| A task continues after the user selects Stop | Trace the required action from `src/agents/tools/ask-user-tool.ts` to the owning attempt in `src/agents/embedded-agent-runner/run/attempt-tool-prepare.ts`. Test ordinary choices and cancellation separately. |
| A Mac command times out before it starts | Check the policy read and commit in `apps/macos/Sources/OpenClaw/NativeExecPolicyOwner.swift`. The bundled CLI drops the inherited Node compile cache to avoid a second launch. Both native approval command names use config-only startup in `src/cli/command-startup-policy.ts`. The policy owner still checks the command. `BoundedProcess.swift` runs helpers at user-initiated priority within the caller’s deadline. |
| A form takes one model request per field | Check the selected host’s capabilities in `src/agents/tools/computer-tool-node.ts` and the window batch in `extensions/cua-computer/src/window-actions.ts`. |
| Driver session recovery | `extensions/cua-computer/src/driver-session-recovery.ts` |
| macOS window and screen actions | `apps/macos/Sources/OpenClaw/ComputerWindowActionExecutor.swift` and `apps/macos/Sources/OpenClaw/ComputerScreenActionExecutor.swift` |
| Paired command format | `apps/shared/OpenClawKit/Sources/OpenClawKit/ComputerCommands.swift` |
| Credential entry on the selected Mac | `apps/macos/Sources/OpenClaw/NativeCredentialEntryService.swift` |
| Last reported device version | `src/gateway/node-connection-history.ts` |
| Session list timing | `src/gateway/server-methods/session-catalog-list.ts` |

For a large accessibility tree, the computer tool fits whole controls into the model’s text budget. It counts the preceding action and any screenshot in the same result. If `truncatedElements` is positive, request a narrower observation for the missing control. The structured result keeps its existing limit of 200 controls. Reading more of the window does not require repeating the input.

Check observation ownership in `src/agents/tools/computer-tool.observation.test.ts` and `apps/macos/Tests/OpenClawIPCTests/ComputerWindowObservationTests.swift`. Use an installed application to verify the result on the intended device.

## Voice and delivery

For unexpected image attachments, start with `extensions/codex/src/app-server/event-projector-media.ts`. A tool can return an image for the model to inspect. That image stays out of automatic replies, even when a nested call returns it without the original tool metadata. Image generation produces an attachment. An explicit file send uses the message tool and records its destination. The cases in `event-projector.media.test.ts` cover these three paths.

In `extensions/discord/src/voice/`, follow `participant-context.ts` for speaker context, `realtime-consults.ts` for handoff and `playback-recording.ts` for audio actually played. Check the final record in `src/transcripts/store.ts` and the summary path in `src/transcripts/summary.ts`. Compare the result with what the intended listener heard and received.

For a recording with fallback notes, start with `src/transcripts/summary-model.ts`. Check the selected model, account and reasoning effort for the agent bound to the room. `src/transcripts/summary-record-consult.ts` checks the optional memory tools against the conversation's tool policy. It considers file reads only when the agent's file access is confined to the workspace. If none of those tools are available, the model receives the transcript directly. Exercise both paths with `src/transcripts/summary-model.test.ts`. The gateway test in `test/e2e/gateway-transcripts-discord-capture.e2e.test.ts` checks for `source: "model"` in the saved summary.

For a missed room change, trace the member event through `extensions/discord/src/voice/follow-recording.ts`. The transport drains before the next visit. `extensions/discord/src/voice/transcripts-source.ts` keeps a drained session out of reconnects. `src/transcripts/capture.ts` retains the recorder that owns the visit through finalization. Verify close, retry and reconnect behavior with `src/transcripts/configured-capture.test.ts` and `extensions/discord/src/voice/transcripts-follow-retirement.test.ts`.

[Runtime package](../runtime/README.md) · [Apple Silicon](21-native-runtime-reconstruction.md) · [Verification](15-evidence-audit-and-verification.md)
