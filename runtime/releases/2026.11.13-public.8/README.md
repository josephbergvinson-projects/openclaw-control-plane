# OpenClaw 2026.11.13 public edition 8

This edition improves complementary skill reads, memory extraction, command titles, requester follow-ups during an active turn, and verification of final message delivery. The manifest records gateway source `b35d2d5b051f` and Apple Silicon distribution `87832775fa8d`. [Manifest](manifest.json) · [Preceding edition](../2026.11.13-public.7/README.md)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-8
python3 scripts/reconstruct_runtime.py ../openclaw-november-8 --package-dir runtime/releases/2026.11.13-public.8 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
