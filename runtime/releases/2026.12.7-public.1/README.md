# OpenClaw 2026.12.7, public edition 1

This packet reconstructs the reviewed source on the signed OpenClaw release tag. The manifest binds the upstream object, the ordered source patches and resulting Git trees. [Upstream release](https://github.com/openclaw/openclaw/releases/tag/v2026.12.7)

From a standalone checkout of the pinned tag, run the existing public reconstruction command.

```sh
python3 -B scripts/reconstruct_runtime.py /path/to/openclaw --package-dir runtime/releases/2026.12.7-public.1 --apply
```

Add `--native-distribution --native-companion` to reconstruct the Darwin ARM64 app source with its verified maintained Codex 0.175 package. [Native source and build instructions](native175/REBUILD.md)
