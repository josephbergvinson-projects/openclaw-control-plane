# Glossary

## Runtime and workspace

| Term | Meaning |
| --- | --- |
| Control plane | The workspace, runtime changes, configuration and host tools that coordinate an agent’s work across sessions, projects and devices. |
| Gateway | The long-running OpenClaw service that connects clients, channels, sessions and tools. |
| Agent | A model operating with instructions, context, tools and an execution loop. |
| Harness | The code that prepares model input, dispatches tools, handles results and continues a task. |
| Workspace | The directory containing the agent's instructions, project records, registries, helpers and runbooks. |
| Profile | A named selection of settings. An agent profile selects behavior. An authentication profile selects credentials. Check which kind a command expects. |
| Requester | The person or session that initiated the work. A delegated task can have a parent session as its immediate requester. |
| Audience | The people who can see or hear a result. A private chat and a shared voice room have different audiences even when the same person requested the task. |
| Route | The binding between a requested operation and a service, account, workspace and access method. |
| MCP | Model Context Protocol. An MCP server exposes tools or resources to a client. Its effective permissions depend on the connected identity. |
| Node | A paired device that advertises actions such as screen observation. Node.js is the JavaScript runtime used to run OpenClaw. |

## Work and delivery

| Term | Meaning |
| --- | --- |
| Session | The conversation and its retained execution state. A Discord thread is one possible entry point. |
| Turn | One interaction handled by the runtime. A task can span many turns. |
| Goal | A saved objective, its status and the conditions for completion. |
| Worker | A delegated session that returns findings to the requester. |
| Yield | The parent pauses while a worker continues. The runtime retains a route for the result. |
| Compaction | A reduction in active conversation history. The assistant can still need the original record to answer an exact question. |
| Readback | An independent check of the resulting state, such as opening a deployment by ID and verifying the revision it serves. |
| Receipt | Evidence tied to a particular action or observation. A delivery receipt identifies the destination and message. |

## Releases

| Term | Meaning |
| --- | --- |
| Release package | A manifest and the patches and other inputs needed to reconstruct one edition. |
| Normalized tree | The Git tree produced by the public reconstruction. The manifest accounts for paths that differ from the operator's source. |
| Candidate | A complete build being evaluated for activation. |
| Seal | The activator's record of the candidate's identity and contents. |
| Selector | The stable path that points services at an installed release. |
| Predecessor | The last verified installation available to restore if promotion fails. |

[Developer guide](README.md)
