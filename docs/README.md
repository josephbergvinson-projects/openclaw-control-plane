# Developer guide

Start with [one request](00-start-here.md) or [build a workspace](17-adoption-guide.md). The [glossary](01-glossary.md) explains terms used in the code and runbooks.

## Understand the system

- [Architecture](04-system-architecture.md) shows which component owns each decision.
- [Why these controls exist](02-why-a-control-plane.md) traces common failures to their causes.
- [Worked example](07-worked-example.md) follows two invitations across three accounts.
- [Evidence labels](03-capability-provenance.md) distinguish policy, implementation and observed results.

## Change behavior

| Task | Guide |
| --- | --- |
| Set instructions, permissions and communication preferences | [Policy and authority](05-policy-and-authority.md) |
| Decide what a session can recall | [Memory and context](08-memory-and-context.md) |
| Add an account, service or device | [Integrations and routing](11-integrations-and-capability-routing.md) |
| Coordinate background work and recover interrupted tasks | [Goals and workers](06-execution-and-durable-lanes.md) |
| Schedule a follow-up or a host job | [Scheduling](12-scheduling-and-background-work.md) |
| Debug a missing reply, voice handoff or thread setting | [Delivery and controls](13-delivery-and-control-surface.md) |

## Build and operate

- **Start from source.** [Runtime package](../runtime/README.md) · [Runtime source map](20-runtime-source-changes.md) · [Apple Silicon build](21-native-runtime-reconstruction.md)
- **Run a release.** [Source, state and outputs](09-source-layout-and-artifacts.md) · [Promotion and rollback](10-runtime-releases-and-promotion.md) · [Earlier build packages](history/README.md)
- **Support the host.** [Health and recovery](14-guards-health-and-restoration.md) · [Storage and backups](19-host-operations-and-backups.md)

## Review a change

Use the [design decisions](18-architecture-evolution.md) to choose the smallest owner for a change. Check the [trust model](16-security-and-trust-model.md), gather [verification evidence](15-evidence-audit-and-verification.md) and [evaluate the result](22-evaluation-and-future-work.md) in an ordinary session.
