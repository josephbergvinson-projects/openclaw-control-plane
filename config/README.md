# Configure the workspace and runtime

| File | What it controls |
| --- | --- |
| `operator.json` in the installed workspace | Private paths, account references, service identities and host expectations for the exported helpers |
| `config/openclaw.json` in the workspace | Preferences rendered from [the example](openclaw.preferences.json) for review and merging |
| `openclaw.json` in the selected native state directory | Effective OpenClaw model, session, plugin, tool, gateway and channel configuration |

Follow the [adoption guide](../docs/17-adoption-guide.md) to initialize native state. Review each merge with `config patch --file <path> --dry-run`. Arrays replace their previous contents. An omitted key keeps its existing value.

## Model and context preferences

The [installer profile](openclaw.preferences.json) selects `openai/gpt-6.3-astra` at `max` for ordinary replies and delegated work. The same model handles image understanding, utility calls and memory tasks. Image generation uses a separate model. Persistent mode is [opt-in per conversation](../docs/13-delivery-and-control-surface.md).

Check that your provider account can use the selected model and effort. The catalog lists available choices. Only a selection or an override makes one active. When upgrading an existing workspace, check individual agents, stored sessions and scheduled tasks for explicit choices that take precedence.

### What the sample configures

| Area | Example behavior |
| --- | --- |
| Model | OpenClaw runtime with no automatic model fallback. Fast mode is off by default. |
| Workers | Four concurrent main runs and eight subagents. The default worker timeout is zero. Tool timeouts and stalled-work recovery still apply. |
| Media | `imageModel` selects image understanding. `mediaModels.image` selects generation. |
| Bootstrap | The loader allows 180,000 characters per file and 400,000 total. Inspect the actual compiled prompt to measure context use. |
| Compaction | Keep 48,000 recent tokens and enable the memory flush. Routine notifications are silent. |
| Retrieval | Local embeddings with no remote fallback. [Configure the embedding service](#local-memory-setup) before testing recall. |
| Sessions | Direct messages use per-channel peer scope. Group, thread and Discord idle renewal is seven days. Thread bindings have separate 24-hour idle and 168-hour age limits. |

## Background model and existing overrides

- Active memory has its own model and effort settings. Review migrated heartbeat tasks under automations.
- OpenClaw 2026.12.21 [retires Dreaming](https://github.com/openclaw/openclaw/blob/v2026.12.21/docs/concepts/memory.md#existing-dreaming-data). It keeps daily notes, existing promotions and transcripts. Before upgrading, back up the state and workspace memory and check whether an existing scheduled review depends on the retired writer. To keep a daily review, edit the existing task to ask the agent to compare dated notes with their sources and update only supported facts in `MEMORY.md`. Confirm its ID, timing, permissions and delivery before and after migration.
- A saved agent task may specify its own model or effort. Command jobs run without model inference. Inspect the saved definition and an actual invocation.
- A profile merge leaves existing settings outside the patch intact. For fast mode, `/fast status` shows the resolved policy and `/fast default` clears the stored session choice.
- Compare the selected and accepted model, effort and response length on the channel you care about. Include a resumed session and one background task. See [evaluation](../docs/22-evaluation-and-future-work.md).

### Child model and effort

Ordinary effort resolves supported turn/session choices before defaults. Within
configured defaults, an agent's `thinkingDefault` precedes model `params.thinking`,
then the global `thinkingDefault`. Changing only the global value may leave a
per-agent or stored-session selection effective.

Native child selection follows these separate precedence chains:

| Selection | Priority, highest first |
|---|---|
| Thinking | Explicit `sessions_spawn.thinking`; requester-agent `subagents.thinking`; target-agent `subagents.thinking`; global `agents.defaults.subagents.thinking`; effective caller effort. |
| Model | Explicit spawn model; target-agent `subagents.model`; global `agents.defaults.subagents.model`; same-agent caller model when available, otherwise the target agent's primary/default chain. |

When thinking is inherited, the active caller turn takes precedence over saved
requester preferences. Lowering caller effort therefore lowers newly inherited
children unless a child setting applies. Already accepted child selections remain
stored in their sessions; changing ordinary defaults does not retune them.
Use supported task/session or spawn overrides when a particular job needs them.
`sessions_spawn.thinking` is unavailable with `visible:true`; follow the selected
route's supported interface. Inspect accepted child settings and the installed
runtime's native consumers rather than assuming every worker matches its parent.

Required fresh repository-native code review follows that repository's workflow
and its own model/effort options. Ordinary agent defaults neither waive that
review nor select the review helper's settings. Delegation remains useful for
independent work, review and continuity; `AGENTS.md` owns the execution choice.

A merge retains omitted keys. If an authorized change deliberately restores
caller inheritance, review existing global child pins before removing them with
this native deletion patch. Retain pins that the operator still intends:

```json
{
  "agents": {
    "defaults": {
      "subagents": { "model": null, "thinking": null }
    }
  }
}
```

When calling native `config.patch`, include the current `baseHash`. If the deleted
model object contains a `fallbacks` array, also pass
`replacePaths: ["agents.defaults.subagents.model.fallbacks"]` alongside `raw` and
`baseHash`; the native owner requires the exact destructive array path even when
its parent is deleted. Review and name any other reported array removal explicitly.

Review per-agent `thinkingDefault`, model parameters, stored-session and per-task
overrides through their native owners during an authorized migration; changing
defaults alone does not rewrite them. Preserve deliberate Ultra or Persistent selections and active task ownership. Use `/think default` to restore inherited
reasoning only where intended.

Preserve deliberately selected `payload.model` and `payload.thinking` on existing
operator-owned `agentTurn` jobs; changing defaults does not rewrite payloads.
Keep job IDs, enablement, schedules, prompts, budgets and delivery settings.
Monitoring instructions migrated from heartbeat settings now belong to automation jobs. Check their saved schedule, target session and delivery route. Keep skill-review and inference settings with their native owners. Where an owner exposes execution-session
preferences, use supported `sessions.patch` on its exact
`agent:<agent-id>:cron:<job-id>` key instead of rewriting a projected payload;
verify intended disabled state remains unchanged. Inspect command implementations
for nested inference. See [scheduling and background work](../docs/12-scheduling-and-background-work.md).

## Local memory setup

The profile uses the native EmbeddingGemma Hugging Face URI rather than a cache
filename from an existing installation. The pinned runtime resolves this URI using
its recorded model revision and checksum. A model URI alone does not install the
managed llama.cpp service. Follow the [local-memory setup and acceptance steps](../docs/17-adoption-guide.md#configure-and-check-local-memory)
after merging preferences. Native setup supplies the server command, arguments,
loopback endpoint and embedding file while preserving the selected chat model.

## Existing compaction overrides

The profile leaves `agents.defaults.compaction.maxActiveTranscriptBytes` and
`agents.defaults.compaction.memoryFlush.softThresholdTokens` unset. Native
context-pressure compaction remains enabled. The selected `memory-core` plugin
uses a 4,000-token margin before the blocking compaction threshold for its optional
memory flush. The separate 8 MiB force-flush setting remains explicit.

A config merge preserves existing keys omitted from the profile. To remove earlier
adopter overrides of these two settings, save this native deletion patch locally,
review it, and use `config patch --file <absolute-patch-path> --dry-run` followed by
the same command without `--dry-run` against the intended native configuration:

```json
{
  "agents": {
    "defaults": {
      "compaction": {
        "maxActiveTranscriptBytes": null,
        "memoryFlush": { "softThresholdTokens": null }
      }
    }
  }
}
```

The optional byte threshold measures logical transcript storage, including runtime
control records; it is not a model-token measurement. Enable it only with a measured
storage requirement and an appropriate limit. Removing that override keeps native
token-pressure and overflow protection, retention, summary quality checks and
reasoning preferences in place. See [memory and context](../docs/08-memory-and-context.md).

## Shared helper bindings

Python helpers read the shared binding contract through
`workspace/scripts/operator_contract.py`; Node adapters use
`workspace/scripts/routing_operator_bindings.mjs`. The default file is workspace
`operator.json`; an absolute
`OPENCLAW_OPERATOR_CONFIG` overrides it. Loading is read-only. Apart from the current
home and script-derived workspace, required settings have no source-host defaults.

Fields are read only when the selected operation needs them. Missing, placeholder or
malformed required settings raise a configuration error. Paths must be absolute and
must not contain shell expansion or parent traversal. Selectors are not blindly
resolved through symlinks because their own identity can matter.

A registry may reference one complete JSON value:

```json
{
  "account": "${operator:identifiers.accounts.personal_google}"
}
```

The reader preserves the referenced JSON type. References cannot be embedded into
arbitrary strings or used as shell expansion. An adapter constructs an argument vector
from the validated settings. Do not add another environment-file parser or duplicate
account setting to get around a missing binding.

Keep credentials in native/provider stores or permission-restricted files referenced
by the settings. The operator contract contains identities and references, not secret
values. Configure only the integrations being adopted and leave other routes visibly
unverified until their actual probes and effect checks pass.

## Idle connector cleanup

The example sets `mcp.sessionIdleTtlMs` to `600000` (ten minutes), using the
native session-runtime idle cleanup. Zero disables idle expiry. Active leases
remain protected; a later admitted tool call reconnects normally. Session
archival separately retires its connector runtime after admitted work settles.
This setting does not remove integrations or add another process supervisor.

## Permission and host choices

The full-access example sets `tools.profile` and `tools.exec.mode` to `full`. `tools.fs.workspaceOnly` and
`tools.exec.applyPatch.workspaceOnly` are `false`. `agents.defaults.sandbox.mode`
is `off`. Ordinary file access and patch access are distinct controls.

`agents.defaults.ownerPermissionMode: "full"` applies at native authenticated owner
admission and is inherited by delegated workers. It does not store an owner grant
in a shared-channel session or overwrite an explicit session permission mode.
`agents.defaults.elevatedDefault: "full"` is a separate execution preference; it does
not identify an owner or replace native elevated-tool authorization.

Keep owner identities in the adopter's native configuration. For example, replace
the parameter below with the intended Discord user's stable ID before applying it:

```json
{
  "commands": {
    "ownerAllowFrom": ["discord:<owner-user-id>"]
  }
}
```

The preferences profile omits `commands.ownerAllowFrom` so merging it preserves
onboarding's verified identity bindings. A display name, channel membership or
channel/guild command allowlist does not establish owner identity. Bind other native
authentication, remote exposure, browser permissions and channel access to the
installation; none are copied from the source host. Review the native
[authentication guide](https://docs.openclaw.ai/gateway/authentication) and the pinned
source's configuration schema.

For service changes, keep the interpreter, state root, configuration path and selected
release consistent across the CLI, gateway, node and scheduler. Activation expects
adopter-derived authentication order and extension bindings; its runbook describes
how to establish those inputs without recording token values.

## Scoped maintenance warnings and cache cleanup

`maintenance.accepted_security_findings` keeps the existing exact severity/title
acceptance for ordinary findings. The Discord broad-member warning additionally
requires `maintenance.accepted_company_posture` and fresh scope proof; adding its
check ID or rendered title to the ordinary mapping cannot bypass that proof.
The optional company posture is absent or disabled by default. The example's
CompanyAlpha identities are fictional: replace every identity, the workspace path
and read-only tool namespace before explicitly enabling an accepted posture.
This records a reporting disposition; it does not grant access or change native
Discord, agent, memory or tool configuration.

An enabled posture binds one guild, its wildcard and one exact channel, one owner,
one company agent/workspace, exactly three distinct named engineering senders,
and one read-only tool namespace. The health helper accepts only the warning's
exact structured target detail, at WARN severity, after two equal bounded native
config reads prove mention gating, company-only memory, workspace file access,
private-session restrictions and owner-only elevation. It accepts either the
read-only sender predecessor or the exact three-engineer tool successor. Changed
accounts, targets, sender privileges, private-context controls, missing evidence,
text-only audit output and higher or unknown severity remain blocking. Daily and
weekly deep audits each collect their own fresh proof. Malformed enabled bindings
fail explicitly instead of silently accepting the warning.

The storage helper recognizes the audited public pnpm metadata layouts under
`Library/Caches/pnpm/v11`, including the exact encoded npm registry directory,
and dated OpenClaw Vitest generated-module caches under `.cache`. Only these
new developer-cache kinds use 48-hour retention. Existing package downloads and
npm logs retain their 14-day rule. Root and every child must be old enough, match
the admitted format and inode inventory, and have no active producer or open
handles. Cleanup rechecks them after capture and validates each leaf immediately
before removal. Package stores, private registries, application/browser caches,
source files and unknown layouts are outside this scope.

## Field inventory and staged host files

[operator.example.json](operator.example.json) lists the bindings consumed by the
exported helpers and host templates. It deliberately contains unresolved values.
A new workspace does not need every integration configured. Fill the fields required
by the selected route or operational family; the consuming helper validates them.
A required-mode session-reservation installation additionally supplies its exact
`runtime.session_reservations_sha256`; the fresh-install example declares absence.

Render the host definitions into a separate directory before installing any of them:

```bash
python3 /path/to/openclaw-control-plane/scripts/materialize_host.py /absolute/new-workspace /absolute/host-review --dry-run
python3 /path/to/openclaw-control-plane/scripts/materialize_host.py /absolute/new-workspace /absolute/host-review
```

This uses the explicit workspace `host-templates.json` manifest. Outputs include
rendered scheduler JSON, launchd plists and guard contracts, with hashes in a
materialization manifest. The command does not load launch agents or create scheduled
jobs. Review their paths, grants, cadence and disabled state before following the
relevant host runbook.
