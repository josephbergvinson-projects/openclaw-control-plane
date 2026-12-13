# Source, state and outputs

A source checkout, an installed release and a running process can each represent a different revision. Resolve all three before changing behavior or deleting a directory.

```mermaid
flowchart TB
    R["Source repository"] --> W["Review worktree"]
    W --> B["Build output"]
    B --> C["Versioned candidate"]
    C -->|Activate| S["Runtime selector"]
    S --> G["Running gateway"]
    P["Workspace and private state"] --> G
    G --> O["Task outputs and verification records"]
```

[Diagram source](../diagrams/source-namespaces.mmd)

## Repository map

| Location | Contents |
| --- | --- |
| [Templates](../templates/AGENTS.example.md) and [configuration](../config/README.md) | Instructions and example preferences used to create a workspace |
| [Project registry](../workspace/registry/project_topology.json) | Project identities and source locations |
| [Integration routes](../workspace/registry/integration_routes.json) | Provider and account bindings for each operation |
| [Workspace helpers](../workspace/scripts) | Executable routing, activation, backup and maintenance code |
| [Host templates](../workspace/host-templates.json) | Inputs for rendering local service definitions |
| [Runtime package](../runtime/README.md) | Pinned upstream source, patch series and optional native distribution |
| [Examples](../examples/README.md) | Illustrative tasks and records for adoption |

The installer copies the contents of `workspace/` into the new workspace root. For example, `workspace/scripts/resolve_capability.py` becomes `scripts/resolve_capability.py`. It rebases documentation links and saves the repository introduction as `REFERENCE.md`.

## Trace a local change

Run these checks in the checkout you intend to edit.

```sh
git rev-parse --show-toplevel
git status --short --branch
git worktree list --porcelain
git rev-parse HEAD
```

Compare the checkout with the service's configured executable, its resolved path and the build identity reported by the running gateway. A commit identifies source. The build record also identifies the toolchain and any distribution overlay.

Keep generated output in a data or build directory. Keep active workspace policy, durable context, credential stores and application databases outside disposable builds. When using an external volume, verify the expected mount before creating directories at its path.

## Retire a checkout

Check for local changes, ignored data, unique commits, registered consumers and links from other worktrees. A clean Git status can hide shared dependencies. Remove obsolete worktrees through the owning Git repository. Retain the selected release, the verified rollback and active candidates according to the [activation procedure](10-runtime-releases-and-promotion.md).

[Host maintenance](19-host-operations-and-backups.md) · [First installation](17-adoption-guide.md)
