# OpenClaw 2026.11.13 public edition 14

This edition carries startup compaction to the browser and Apple apps, joins native memory fixtures before teardown and verifies managed Darwin sessions after ordinary process turnover. It also preserves technical downloads, updates dependencies, records refused tool calls accurately, and retains the completed checkpoint when forking compacted history. Darwin command cleanup now uses two complete, empty snapshots when there are no remaining members to signal. Its verification now covers both timely confirmation and retention of exclusive admission at the cleanup deadline. The manifest records gateway source `9490d9b60d44` and Apple Silicon distribution `2697b5b54385`. [Manifest](manifest.json) · [Previous accepted edition](../2026.11.13-public.9/README.md) · [Edition 10 rebuild](https://github.com/josephbergvinson-projects/openclaw-control-plane/pull/96) · [Edition 11 rebuild](https://github.com/josephbergvinson-projects/openclaw-control-plane/pull/97) · [Edition 12 rebuild](https://github.com/josephbergvinson-projects/openclaw-control-plane/pull/99) · [Edition 13 rebuild](https://github.com/josephbergvinson-projects/openclaw-control-plane/pull/100)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-14
python3 scripts/reconstruct_runtime.py ../openclaw-november-14 --package-dir runtime/releases/2026.11.13-public.14 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
