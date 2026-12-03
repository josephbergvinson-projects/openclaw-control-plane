# OpenClaw 2026.11.13 public edition 8

This edition improves complementary skill reads, memory-prefix extraction, command titles, active requester follow-ups and final delivery verification. It reports losses in the selected compaction checkpoint, preserves recent messages when the summary ceiling increases, and carries the unanswered request through a recoverable session overflow. Memory search displays the matching passage in long source chunks. The manifest records gateway source `a6195e174e5b` and Apple Silicon distribution `870b17438775`. [Manifest](manifest.json) · [Preceding edition](../2026.11.13-public.7/README.md)

The initial candidate paired gateway `b35d2d5b051f` with Darwin `87832775fa8d`. Its gateway and native package builds passed. The Linux check found three unnecessary exports, `ActiveRequesterInput`, `ActiveRequesterInputResult` and `captureDeliveryPlacementEvidence`. The subsequent source change kept the types and helper within their owning modules. [Original Linux check](https://github.com/josephbergvinson-projects/openclaw-control-plane/actions/runs/47162241171/job/144452625036)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-8
python3 scripts/reconstruct_runtime.py ../openclaw-november-8 --package-dir runtime/releases/2026.11.13-public.8 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
