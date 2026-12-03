# OpenClaw 2026.11.13 public edition 4

Edition 4 retains all 248 source topics from edition 3 and adds ten covering Discord history, tool discovery, compaction, private-audience memory and plugin registration. The manifest records gateway source `25dd273e0dc9` and Apple Silicon distribution `e848f196fc54`. [Manifest](manifest.json) · [Preceding edition](../2026.11.13-public.3/README.md)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-4
python3 scripts/reconstruct_runtime.py ../openclaw-november-4 --package-dir runtime/releases/2026.11.13-public.4 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
