# OpenClaw 2026.12.7, public edition 2

This packet reconstructs the reviewed source on the signed OpenClaw release tag. The manifest binds the upstream object, the ordered source patches and resulting Git trees. [Upstream release](https://github.com/openclaw/openclaw/releases/tag/v2026.12.7)

From a standalone checkout of the pinned tag, run the existing public reconstruction command.

```sh
python3 -B scripts/reconstruct_runtime.py /path/to/openclaw --package-dir runtime/releases/2026.12.7-public.2 --apply
```

Add `--native-distribution --native-companion` to reconstruct the Darwin ARM64 app source with its verified maintained Codex 0.175 package. [Native source and build instructions](native175/REBUILD.md)

Edition 2 preserves stored OAuth grants during stopped Doctor upgrades and restores managed browser credential bindings for configured origins. When OpenAI usage limits interrupt context compaction, the same model can retry on another eligible configured account. If no eligible account remains, the runtime reports the limit. [Edition 1](../2026.12.7-public.1/README.md) remains available.
