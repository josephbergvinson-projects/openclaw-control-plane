# What a capability claim means

A feature can involve instructions, a local helper, runtime code and a provider. Use the label that describes the evidence available for the specific claim.

| Label | Evidence | Example |
| --- | --- | --- |
| **Policy-only** | A documented expectation for the agent | The agent should lead with the result and name material coverage gaps. |
| **Helper-backed** | A script or adapter implements an operation | The account resolver matches an operation to a configured project and provider identity. |
| **Runtime-backed** | The selected OpenClaw source implements a mechanism | The runtime handles worker completion and requester routing. |
| **Live-proven** | A dated observation ties the outcome to an installation, identity and destination | The intended preview served the tested revision and the requester could open its link from the original thread. |

The first three labels describe implementation. The fourth applies to a particular observation. Its scope matters when an account changes, a service restarts or a device reconnects.

## Find the implementation

| Capability | Inspect | Check on the installation |
| --- | --- | --- |
| Request handling and style | [Agent policy](../templates/AGENTS.example.md) and [writing guidance](../templates/WRITING.example.md) | Give an example within a broader request. Check that the assistant handles the whole request. |
| Project and account choice | [Registry](../workspace/registry/integration_routes.json) and [resolver](../workspace/scripts/resolve_capability.py) | Compare the selected identity with the provider's own account and workspace readback. |
| Project research | [Retrieval policy](08-memory-and-context.md) and [document adapter](../workspace/scripts/company_alpha_docs_mcp_adapter.py) | Resolve competing revisions against the original decision. Check what the reader actually retrieved. |
| Analysis and deliverables | [Analytical workbook guide](../templates/analytical-workbook.md) and [writing guidance](../templates/WRITING.example.md) | Recalculate a figure from source records. Inspect the deliverable in the intended viewer. |
| Model and effort | [Model configuration](../config/README.md#model-and-context-preferences) and [request handling](20-runtime-source-changes.md#follow-an-incoming-request) | Compare selected settings with the effective request for a new turn, a resumed task and a worker. |
| Recovery during compaction | [Session and account code](20-runtime-source-changes.md#context-accounts-and-sources) | Preserve corrections and completed actions if a model account becomes unavailable during a summary. |
| Parallel work | [Worker lifecycle](20-runtime-source-changes.md#delegation-and-scheduled-work) | Verify that a child returns to its requester, a stopped child stays stopped and a sibling can finish. |
| Voice and client interaction | [Voice capture and delivery](20-runtime-source-changes.md#voice-and-delivery) | Check the speaker, room, transcript boundary and actual destination of a follow-up. |
| Browser and desktop actions | [Computer use](20-runtime-source-changes.md#browser-and-desktop) | Confirm which window produced the observation and verify the result after input. |
| Scheduled work | [Job template](../workspace/scheduler/maintenance-jobs.template.json) and [effect checks](../workspace/scripts/operation_effect_predicate.py) | Inspect the saved job, execution, resulting change and delivery separately. |
| Release activation | [Lifecycle helper](../workspace/scripts/openclaw_runtime_activate.py) | Check the loaded process, selected state, an ordinary task and the recovery path. |
| Recovery | [Backup runbook](../workspace/runbooks/backups-and-restoration.md) | Restore a representative item in isolation and compare the contents. |

## What the public registry covers

The [integration registry](../workspace/registry/integration_routes.json) contains 41 example routes across 28 system identifiers. These include collaboration suites, issue trackers, code hosting, analytics, deployment, browser sessions and financial records. Multiple identities for the same provider have separate entries. The [routing package](../workspace/scripts/ROUTING.md) describes how local bindings and probes affect selection.

A declaration describes an operation the resolver knows about. A provider must still make that operation available to the configured identity. Conversely, the registry cannot tell you everything the runtime does. Session recovery, voice capture and paired-device input have their own implementations and tests.

## Read the limits of a test

A mock provider can expose duplicate writes. An isolated gateway can exercise restart handling. Only the target account can establish that it permits the requested operation. Record the highest boundary that the test actually crosses and the next observation needed.

[Verification guide](15-evidence-audit-and-verification.md) · [Installation checks](17-adoption-guide.md)
