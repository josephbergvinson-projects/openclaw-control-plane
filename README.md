# OpenClaw Control Plane

A reference implementation for running a personal OpenClaw assistant across chat, voice and paired devices. It combines a reproducible OpenClaw source tree with a workspace, an account resolver and tools for operating the host.

Suppose you ask the assistant to copy two meeting invitations into your work calendar. It needs to find the current invitation in each account, update the right calendar, avoid duplicates on retry and tell you what changed. The [worked example](docs/07-worked-example.md) follows that request from the first message to the calendar readback.

## Try it locally

From a clone of this repository, use Git and Python 3.12 or later to check the reference and preview the workspace.

```sh
python3 -B scripts/validate_repo.py
python3 -B scripts/install_workspace.py "$PWD/preview-workspace" --dry-run
```

Choose a destination that does not exist. A successful preview prints `planned` and leaves the destination absent. It needs no accounts and starts no services.

## How the pieces fit

| Layer | Responsibility | Start here |
| --- | --- | --- |
| Workspace | Instructions, preferences, project context and durable notes | [Context](docs/08-memory-and-context.md) · [Policy](docs/05-policy-and-authority.md) |
| Integrations | Select a provider, account and workspace for each operation | [Routing](docs/11-integrations-and-capability-routing.md) |
| Runtime | Sessions, goals, tool calls, continuation and delivery | [Architecture](docs/04-system-architecture.md) · [Source map](docs/20-runtime-source-changes.md) |
| Host | Install releases, supervise services and recover state | [Promotion](docs/10-runtime-releases-and-promotion.md) · [Maintenance](docs/19-host-operations-and-backups.md) |

## Build an installation

1. Follow the [adoption guide](docs/17-adoption-guide.md) to choose the components you need. The design assumes one trusted operator. Shared conversations have separate audiences.
2. [Reconstruct OpenClaw 2026.12.10](runtime/README.md) from its pinned upstream tag. Source reconstruction works on macOS and Linux. The packaged native option targets Apple Silicon.
3. Bind your own accounts and devices, then [verify a real task](docs/15-evidence-audit-and-verification.md). Company Alpha and Company Beta are fictional examples.

[Documentation index](docs/README.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [License](LICENSE) · [Third-party notices](runtime/THIRD_PARTY_NOTICES.md)
