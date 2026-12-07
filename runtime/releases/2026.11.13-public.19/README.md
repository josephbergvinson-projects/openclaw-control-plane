# OpenClaw 2026.11.13 edition 19

The first 345 topics carry forward from [edition 18](../2026.11.13-public.18/README.md). All 355 reconstruct the source tree `3d6657d171feb9620c1ab0f72f0f802879df1b47`.

The ten added topics cover provider limits during recovery, desktop worker reconnection, owner authority on managed nodes, collaborative steering, chat transcript delivery and the public plugin SDK declaration graph and size budget.

From the control-plane checkout, run the reconstruction against a clean upstream clone.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-19
python3 scripts/reconstruct_runtime.py ../openclaw-november-19 --package-dir runtime/releases/2026.11.13-public.19 --apply
```

To include the Darwin distribution and companion at `9ac14336d309`, add `--native-distribution --native-companion`.
