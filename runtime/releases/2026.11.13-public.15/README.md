# OpenClaw 2026.11.13 public edition 15

This edition extracts readable text from downloaded PDF documents. Shutting down managed provider connections closes an unread response even when its caller still holds the body. The manifest records gateway source `f9fa4da1fcfc` and Apple Silicon distribution `dfa698856322`. [Manifest](manifest.json) · [Previous accepted edition](../2026.11.13-public.14/README.md)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-15
python3 scripts/reconstruct_runtime.py ../openclaw-november-15 --package-dir runtime/releases/2026.11.13-public.15 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
