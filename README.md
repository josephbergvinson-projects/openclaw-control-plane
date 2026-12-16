# OpenClaw Control Plane

OpenClaw Control Plane is a reference implementation for running an autonomous agent across your personal projects and multiple organizations. It connects what the agent knows about your work with the tools, accounts and devices it can use to get that work done.

The same agent can turn interviews into a public talk, reconcile a company’s reported figures against source records, or trace a software regression from a voice report to a verified fix. The control plane keeps track of who asked, which project and accounts apply, what changed along the way and where to deliver the result. That continuity matters when work spans multiple conversations, runs in parallel or resumes after an interruption.

[Architecture](docs/04-system-architecture.md) · [End-to-end workflows](docs/07-worked-example.md) · [Runtime source map](docs/20-runtime-source-changes.md) · [Developer guide](docs/README.md)

## What the control plane handles

| Capability | How it works |
| --- | --- |
| [Personalization and project memory](docs/08-memory-and-context.md) | Load the operator’s preferences and project decisions, retrieve original sources and refresh facts that may have changed. |
| [Research, writing and analysis](docs/07-worked-example.md) | Compare original records, reconcile competing claims and produce a script, brief or workbook for a particular audience. |
| [Model and account selection](config/README.md#model-and-context-preferences) | Choose a model and effort by profile or conversation. The runtime can [retry with another eligible account](docs/08-memory-and-context.md#when-a-model-account-reaches-its-limit) while respecting an explicit account choice. |
| [Goals and parallel work](docs/06-execution-and-durable-lanes.md) | Keep an objective across turns, delegate independent work, incorporate corrections and return the combined result to the requester. |
| [Service identities and tools](docs/11-integrations-and-capability-routing.md) | Resolve the project, identity, workspace and operation for each step. Use native MCP tools, service APIs, CLIs, a browser or a paired device as appropriate. |
| [Chat, voice and computer use](docs/13-delivery-and-control-surface.md) | Handle corrections in a busy Discord thread, hand off a spoken request, follow a meeting across rooms or act on an observed window. |
| [Unattended work](docs/12-scheduling-and-background-work.md) | Resume a task when a dependency is ready, reconcile changes after a timeout and deliver the result to the original conversation. |
| [Host and release management](docs/10-runtime-releases-and-promotion.md) | Reconstruct the customized runtime, switch releases, check the serving process and recover the installation and its private state. |

## How the repository fits together

The [workspace](docs/05-policy-and-authority.md) holds editable instructions, project records, [account mappings](workspace/registry/integration_routes.json) and runbooks. It tells the agent which sources to consult, how to work with the operator and what to remember.

The [runtime changes](runtime/README.md) extend OpenClaw’s gateway, model requests, memory, workers, channel adapters and native clients. Use the source map to trace each area to its implementation and tests.

The [host tools](docs/19-host-operations-and-backups.md) manage the running service, maintenance and recovery. Releases are replaceable. Sessions, account grants, project history and scheduled jobs stay with the installation.

## Try it locally

From a clone with Git and Python 3.12 or later, check the reference and preview a workspace in a new location.

```sh
python3 -B scripts/validate_repo.py
python3 -B scripts/install_workspace.py "$PWD/preview-workspace" --dry-run
```

A successful preview prints `planned` and leaves the destination absent. You can also [inspect how two organizations use the same provider](docs/07-worked-example.md#inspect-the-routes-locally) without signing in.

## Run your own installation

Start with the [adoption guide](docs/17-adoption-guide.md). Choose the workspace components you want or [reconstruct OpenClaw 2026.12.12](runtime/README.md) from its pinned upstream tag. Source reconstruction works on macOS and Linux. The packaged native option targets Apple Silicon.

The design assumes one trusted operator. Company Alpha and Company Beta are fictional. Bind your own accounts, services and devices, then [verify the operations you need](docs/03-capability-provenance.md) in their intended environments.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [License](LICENSE) · [Third-party notices](runtime/THIRD_PARTY_NOTICES.md)
