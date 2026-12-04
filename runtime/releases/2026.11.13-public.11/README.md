# OpenClaw 2026.11.13 public edition 11

Chat reports startup compaction in the gateway, browser and Apple apps. Darwin process observation now repeats the census after a confirmed exit. The native memory integration fixture settles each operation before releasing its process state. The manifest records gateway source `d673688b86b0` and Apple Silicon distribution `1632c54e3c2d`. [Manifest](manifest.json) · [Previous accepted edition](../2026.11.13-public.9/README.md) · [Edition 10 source and macOS rebuild history](https://github.com/josephbergvinson-projects/openclaw-control-plane/pull/96)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-11
python3 scripts/reconstruct_runtime.py ../openclaw-november-11 --package-dir runtime/releases/2026.11.13-public.11 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
