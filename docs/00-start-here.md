# What the control plane does

OpenClaw runs an agent. This control plane gives that agent a working knowledge of one operator’s projects and a way to carry work through to a verified result. It spans the instructions the model sees, the software that runs each task and the services that keep the installation working.

An operator can have a personal workspace and several company workspaces. Each can have its own records, accounts, tools, writing conventions and audiences. Two projects might use the same GitHub identity but different deployment teams. A single project might need three identities to finish one task.

## How work moves through the system

**Understand the request.** The gateway associates incoming work with a requester and a session. The agent combines the current request with standing preferences and relevant project records. A researcher asking about a prior decision needs the original discussion. An engineer asking what is running now needs a current observation. [Context and retrieval](08-memory-and-context.md)

**Choose how to work.** A short task can finish in the current turn. An investigation might benefit from independent workers, a saved goal or a scheduled return after a dependency clears. The parent retains the objective, the latest corrections and responsibility for the answer. [Goals and continuation](06-execution-and-durable-lanes.md)

**Use the right identity.** Resolve the service and account for each operation. An MCP tool can read the issue, a CLI can inspect the repository and a browser can check the preview under another login. For computer use, the device and window that produced the observation matter too. [Routing](11-integrations-and-capability-routing.md) · [Computer use](20-runtime-source-changes.md#browser-and-desktop)

**Adapt while work is running.** A correction can change the requested output while a worker is still investigating. After a restart, the agent may find that the provider completed an action before the connection failed. It needs to reconcile the new instruction, the outstanding work and the state of the destination. [Recovery](06-execution-and-durable-lanes.md#recover-an-interruption)

**Finish for the intended audience.** Inspect the changed object or deliverable and confirm that the answer reached the right person or conversation. A private analysis and a team update can use the same verified facts while disclosing different details. Keep material uncertainties visible and save durable decisions where a future session can find them. [Delivery](13-delivery-and-control-surface.md) · [Verification](15-evidence-audit-and-verification.md)

## What you can adopt

| Starting point | What you get | What you supply |
| --- | --- | --- |
| [Workspace](17-adoption-guide.md#2-install-a-separate-workspace) | Editable instructions, project and account registries, tools and operating guides | Your preferences, projects, source locations and account bindings |
| [Customized runtime](../runtime/README.md) | A pinned OpenClaw release with changes to inference, memory, delegation, delivery and clients | A source checkout, the selected toolchain, model access and enabled channels |
| [Managed host](17-adoption-guide.md#6-establish-the-first-installed-runtime) | Release staging, service checks, maintenance and recovery tools | Host paths, credentials, device permissions, storage and backup destinations |

A workspace can express a preference for how to handle interruptions. Resuming a suspended worker also requires support in the running code. Use the [architecture](04-system-architecture.md) to locate that boundary and the [workflows](07-worked-example.md) to see how it affects a real task.

[Developer guide](README.md) · [Glossary](01-glossary.md)
