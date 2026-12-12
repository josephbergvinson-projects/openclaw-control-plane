# OpenClaw 2026.12.7, public edition 3

This packet reconstructs the reviewed source on the signed OpenClaw release tag. The manifest binds the upstream object, the ordered source patches and resulting Git trees. [Upstream release](https://github.com/openclaw/openclaw/releases/tag/v2026.12.7)

From a standalone checkout of the pinned tag, run the existing public reconstruction command.

```sh
python3 -B scripts/reconstruct_runtime.py /path/to/openclaw --package-dir runtime/releases/2026.12.7-public.3 --apply
```

Add `--native-distribution --native-companion` to reconstruct the Darwin ARM64 app source with its verified maintained Codex 0.175 package. [Native source and build instructions](native175/REBUILD.md)

Edition 3 adds opt-in repair for scheduled commands. Selected exit codes can trigger one repair turn followed by a verification command. Both share the original job deadline and tool permissions. The verification command determines the result. [Edition 2](../2026.12.7-public.2/README.md) remains available.
