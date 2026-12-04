# OpenClaw 2026.11.13 public edition 10

Chat can report context compaction before the first model response. The gateway, Control UI and Apple apps carry that status through startup. The Apple catalogs include translations of the new message. The computer tool describes the application identifier for providers that can launch or quit an app. The manifest records gateway source `c025b783aaf3` and Apple Silicon distribution `8bf3d0e88cff`. [Manifest](manifest.json) · [Preceding edition](../2026.11.13-public.9/README.md)

From this control-plane repository, use a clean, independent checkout of upstream tag `v2026.11.13`. The following commands reconstruct the source and Apple Silicon companion inputs.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-10
python3 scripts/reconstruct_runtime.py ../openclaw-november-10 --package-dir runtime/releases/2026.11.13-public.10 --apply --native-distribution --native-companion
```

For the gateway source alone, run the reconstruction on a fresh checkout with `--apply` and omit the two native options. The reader verifies each topic tree, the dependency overlay and the native archive selected for Apple Silicon. The source and companion trees differ from their reference trees only at the normalization paths declared in the manifest. [Native package provenance](native172/native172-provenance.json) · [Native rebuild guide](native172/REBUILD.md)
