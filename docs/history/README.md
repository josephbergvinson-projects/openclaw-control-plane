# Reproduce an earlier build

Use the [current manifest](../../runtime/manifest.json) for new builds. To reproduce an older build, check out the **control plane revision** that published it. Keep its scripts, manifests, licenses and patch files together. The upstream OpenClaw tag alone does not identify a customized build.

The [last 12.13 package](https://github.com/josephbergvinson-projects/openclaw-control-plane/tree/3179706a369447142bd41e6dd6d136cdda3d383d/runtime) uses Codex 0.177.4. It includes the worker collection, reply correction and desktop targeting changes carried into 12.21. The [earlier 12.13 package](https://github.com/josephbergvinson-projects/openclaw-control-plane/tree/9c1c0c91593577093ea905703ec2dbd967f4fcdd/runtime) predates those changes.

The [earlier release index](https://github.com/josephbergvinson-projects/openclaw-control-plane/tree/4564c3c92cf74e68ba6255352e734477958b7ab9/runtime/releases) includes November editions and the first December packages. The [October reference](https://github.com/josephbergvinson-projects/openclaw-control-plane/blob/4564c3c92cf74e68ba6255352e734477958b7ab9/runtime/manifest.json) lives at that revision's runtime root. For example, inspect 12.10 from a clone that has the revision.

```sh
revision=4564c3c92cf74e68ba6255352e734477958b7ab9
git show "$revision:runtime/releases/2026.12.10-public.1/manifest.json"
```

For a rebuild, use a separate checkout at that revision. Follow its runtime guide and supply the exact edition via `--package-dir` where the guide requires it. Check the native archive against that edition's digest. Leave the current workspace in place.

[Current build guide](../../runtime/README.md) · [Developer guide](../README.md)
