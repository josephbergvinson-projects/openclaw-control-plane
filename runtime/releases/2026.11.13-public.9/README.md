# OpenClaw 2026.11.13 public edition 9

This edition preserves the newest valid pull-request subscription when gateway requests finish out of order. It keeps the CLI command deadline through backend construction and translates owner-permission prompts across the Control UI. The release checks cover generated validator declarations and the gateway test runner. The manifest records gateway source `6967336f1ccd` and Apple Silicon distribution `186e1101a391`. [Manifest](manifest.json) · [Preceding edition](../2026.11.13-public.8/README.md)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-9
python3 scripts/reconstruct_runtime.py ../openclaw-november-9 --package-dir runtime/releases/2026.11.13-public.9 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
