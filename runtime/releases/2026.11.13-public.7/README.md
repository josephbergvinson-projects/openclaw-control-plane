# OpenClaw 2026.11.13 public edition 7

Edition 7 retains the 260 topics from edition 6 and adds redacted gateway error causes, private workspace recall, compaction file lists, product specification tables and reuse of skill instructions. The manifest records gateway source `806951d8c7b9` and Apple Silicon distribution `023414872363`. [Manifest](manifest.json) · [Preceding edition](../2026.11.13-public.6/README.md)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-7
python3 scripts/reconstruct_runtime.py ../openclaw-november-7 --package-dir runtime/releases/2026.11.13-public.7 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
