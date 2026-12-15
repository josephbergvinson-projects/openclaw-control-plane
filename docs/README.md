# Developer guide

[Start here](00-start-here.md) for the scope of the control plane. The [architecture](04-system-architecture.md) shows how an agent, its workspace and its host cooperate. The [glossary](01-glossary.md) defines the terms used by the runtime and the guides.

## [End-to-end workflows](07-worked-example.md)

- [Personal research and writing](07-worked-example.md#turn-private-research-into-a-public-talk) · Turn a private archive into a talk while protecting contributors and preserving the author’s voice.
- [Engineering and computer use](07-worked-example.md#investigate-a-regression-and-verify-a-preview) · Trace a release regression through a code change, a browser session, a lost response and a verified preview.
- [Research and analysis](07-worked-example.md#reconcile-conflicting-business-metrics) · Reconcile sources that appear to disagree, revise a project record and produce a decision brief.
- [Voice and ongoing work](07-worked-example.md#carry-a-decision-from-a-meeting-into-a-project) · Follow a decision from a meeting into the team’s work and a later session.
- [Operating the agent](07-worked-example.md#diagnose-a-release-that-looks-healthy) · Distinguish a passing build from the code that served a real request.

## Change what the agent can do

| Question | Where to start |
| --- | --- |
| What should the agent decide on its own? | [Policy and authority](05-policy-and-authority.md) · [Trust and privacy](16-security-and-trust-model.md) |
| What should it remember, retrieve or check again? | [Memory and context](08-memory-and-context.md) · [Example company workspace](../examples/company-workspace/AGENTS.md) |
| Which model, effort and workers should a task use? | [Model settings](../config/README.md#model-and-context-preferences) · [Goals and continuation](06-execution-and-durable-lanes.md) |
| Which tools and accounts can it use for a specific action? | [Integration routing](11-integrations-and-capability-routing.md) · [Capability evidence](03-capability-provenance.md) |
| How does a task continue unattended? | [Scheduling](12-scheduling-and-background-work.md) · [Recovery after interruption](06-execution-and-durable-lanes.md#recover-an-interruption) |
| How do people interact with running work? | [Discord, voice and paired devices](13-delivery-and-control-surface.md) · [Browser and desktop code](20-runtime-source-changes.md#browser-and-desktop) |

## Build and operate

1. [Choose an installation path](17-adoption-guide.md). Identify the [source, workspace and private state](09-source-layout-and-artifacts.md).
2. [Reconstruct the runtime](../runtime/README.md). Inspect the [source changes](20-runtime-source-changes.md), [Apple Silicon variant](21-native-runtime-reconstruction.md) or [an earlier release](history/README.md).
3. [Promote or roll back a release](10-runtime-releases-and-promotion.md). Check [service health](14-guards-health-and-restoration.md) and [restore data in isolation](19-host-operations-and-backups.md).

## Diagnose and improve

[Identify the failure](02-why-a-control-plane.md), [choose where to fix it](18-architecture-evolution.md) and [verify the effect](15-evidence-audit-and-verification.md). The [evaluation guide](22-evaluation-and-future-work.md) covers matched comparisons, interrupted runs and review of the work a person actually receives.
