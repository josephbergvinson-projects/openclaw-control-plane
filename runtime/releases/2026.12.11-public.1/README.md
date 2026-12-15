# OpenClaw 2026.12.11, public edition 1

Start with the [upstream tag](https://github.com/openclaw/openclaw/releases/tag/v2026.12.11). The [manifest](manifest.json) lists the patches in application order, their digests and the Git tree to expect after each step. The [source map](../../../docs/20-runtime-source-changes.md) links each behavior to the implementation.

From the control plane repository, point the reconstruction tool at a clean checkout of that tag.

```sh
python3 -B scripts/reconstruct_runtime.py /path/to/openclaw --package-dir runtime/releases/2026.12.11-public.1 --apply
```

| Patch range | Area |
| --- | --- |
| 001–003 | Shared interfaces, configuration, plugin lifecycle and session state |
| 004–006 | Model execution, recovery, agent tools and delegation |
| 007–009 | Reply delivery, scheduling, gateway and command line |
| 010–012 | Browser, desktop, transcript capture and audio |
| 013–014 | Discord voice and message handling |
| 015–017 | Native and web clients, tests and developer guidance |
| 018 | Session activity for completed and waiting child runs |

For Apple Silicon, add `--native-distribution --native-companion` to include the matching Codex 0.177.3 package. The [native build instructions](native177/REBUILD.md) describe how to check its inputs and rebuild it locally.
