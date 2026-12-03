# OpenClaw 2026.11.13 source and Darwin build inputs

Public edition 2 uses a generic test account for browser sign-in. The original source and Darwin references are recorded in the manifest, together with the paths that differ in this edition. [Historical edition](../2026.11.13/README.md)

This packet reconstructs the gateway from the official `v2026.11.13` tag. The ordered patches cover the requester and worker lifecycle, Discord delivery, desktop packaging, transcript handling and the other changes listed in the manifest. The Darwin target uses the same pinned Codex 0.172 archive as the preceding packet. [Manifest](manifest.json) · [Native package provenance](native172/native172-provenance.json)

From a checkout of this repository, use a fresh standalone clone for each target.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-2026.11.13
python3 scripts/reconstruct_runtime.py ../openclaw-2026.11.13 --package-dir runtime/releases/2026.11.13-public.2 --apply
```

For the Apple Silicon distribution and companion, add `--native-distribution --native-companion` to the command on a fresh clone. The reader verifies the tag, the tree after each source patch, the two Darwin dependency files and the native archive. The public tree uses generic fixture identities and an inactive repository identifier for CI jobs reserved to the source operator. The manifest lists every path affected by that substitution.

The packet establishes a reproducible source target. Installation, rollback and gateway acceptance are recorded for each deployment. [Build and promotion procedure](../../../docs/10-runtime-releases-and-promotion.md)
