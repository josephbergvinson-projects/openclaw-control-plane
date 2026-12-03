# OpenClaw 2026.11.13 public edition 6

Edition 6 preserves edition 5’s 259 source topics and makes room for required file references in the model input after compaction. The manifest records gateway source `8893f06ee861` and Apple Silicon distribution `b59b0f7c168f`. [Manifest](manifest.json) · [Preceding edition](../2026.11.13-public.5/README.md)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-6
python3 scripts/reconstruct_runtime.py ../openclaw-november-6 --package-dir runtime/releases/2026.11.13-public.6 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
