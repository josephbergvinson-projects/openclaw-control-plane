# What a capability claim means

A feature can involve instructions, a local helper, runtime code and a provider. Use the label that describes the evidence available for the specific claim.

| Label | Evidence | Example |
| --- | --- | --- |
| **Policy-only** | A documented expectation for the agent | The agent should lead with the result and name material coverage gaps. |
| **Helper-backed** | A script or adapter implements an operation | The calendar helper can look up events using configured bindings. |
| **Runtime-backed** | The selected OpenClaw source implements a mechanism | The runtime handles worker completion and requester routing. |
| **Live-proven** | A dated observation ties the outcome to an installation, identity and destination | A test event was read back from the intended calendar and the reply reached the requesting thread. |

The first three labels describe implementation. The fourth applies to a particular observation. Its scope matters when an account changes, a service restarts or a device reconnects.

## Find the implementation

| Capability | Inspect | Check on the installation |
| --- | --- | --- |
| Request handling and style | [Agent policy](../templates/AGENTS.example.md) and [writing guidance](../templates/WRITING.example.md) | Give an example within a broader request. Check that the assistant handles the whole request. |
| Project and account choice | [Registry](../workspace/registry/integration_routes.json) and [resolver](../workspace/scripts/resolve_capability.py) | Compare the selected identity with the provider's own account and workspace readback. |
| Calendar update | [Event lookup](../workspace/scripts/apple_calendar_find_event.py) and [creation](../workspace/scripts/apple_calendar_create_event.py) | Reopen the event, compare its fields and repeat the request. |
| Session effort | [Runtime source map](20-runtime-source-changes.md) | Compare the selected setting, outgoing request and accepted response in a new and resumed session. |
| Scheduled continuation | [Job template](../workspace/scheduler/maintenance-jobs.template.json) and [scheduler](12-scheduling-and-background-work.md) | Inspect the saved job, execution, effect and delivery separately. |
| Release activation | [Lifecycle helper](../workspace/scripts/openclaw_runtime_activate.py) | Check the loaded process, selected state, an ordinary task and the recovery path. |
| Recovery | [Backup runbook](../workspace/runbooks/backups-and-restoration.md) | Restore a representative item in isolation and compare the contents. |

## Read the limits of a test

A mock provider can expose duplicate writes. An isolated gateway can exercise restart handling. Only the target account can establish that it permits the requested operation. Record the highest boundary that the test actually crosses and the next observation needed.

[Verification guide](15-evidence-audit-and-verification.md) · [Installation checks](17-adoption-guide.md)
