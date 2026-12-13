# OpenClaw 2026.12.10 · public edition 1

Use this package with the [official v2026.12.10 tag](https://github.com/openclaw/openclaw/releases/tag/v2026.12.10). The [manifest](manifest.json) pins the upstream commit, ordered patches, expected trees, toolchain and optional native archive.

## Choose a build

| Target | Inputs |
| --- | --- |
| Portable gateway and client source | [Source series](patches/) |
| Apple Silicon distribution | Source series, [distribution overlay](openclaw-2026.12.10-native-distribution.patch) and the Codex archive in the manifest |
| macOS companion | Distribution plus the companion check. This edition uses the same normalized tree for both. |

Follow [reconstruction and build](../../README.md) from the repository root. For a native rebuild, see the [Codex 0.177.3 source and packaging instructions](native177/REBUILD.md) and [provenance](native177/native177-provenance.json).

## Inspect behavior

- [Execution and workers](../../../docs/06-execution-and-durable-lanes.md) covers task continuation, private forks and explicit subscriptions.
- [Memory](../../../docs/08-memory-and-context.md) describes retrieval and index maintenance.
- [Conversation controls](../../../docs/13-delivery-and-control-surface.md) explains thread settings, voice and delivery.
- [Runtime source map](../../../docs/20-runtime-source-changes.md) points to the implementations and tests in the reconstructed tree.
