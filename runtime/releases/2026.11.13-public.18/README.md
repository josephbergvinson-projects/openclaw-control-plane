# OpenClaw 2026.11.13 edition 18

A hidden worker can inspect a channel message when the requester includes the source text and its reference in the initial task. The spawn tool explains how to obtain that text through the requester’s existing channel read permission. [Worker source handoff](patches/345-pass-channel-source-text-to-hidden-workers.patch)

The Mac companion staging script now resolves the physical path to its temporary directory. This lets npm retain its bundled dependencies when macOS supplies a temporary path through a symlink. [Mac packaging correction](patches/344-preserve-bundled-npm-during-mac-staging.patch)

The first 343 topics match [edition 17](../2026.11.13-public.17/README.md). Applying all 345 topics reconstructs Git tree `bcf18854428b313557dbade8b6fc2bc3ca708075`.

Run the reconstruction from a control-plane checkout with a clean upstream clone.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-18
python3 scripts/reconstruct_runtime.py ../openclaw-november-18 --package-dir runtime/releases/2026.11.13-public.18 --apply
```

The Darwin distribution and companion use source `30215d305e43`. Add `--native-distribution --native-companion` to include both.
