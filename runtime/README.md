# Reconstruct OpenClaw

The [manifest](manifest.json) pins the upstream [OpenClaw v2026.12.11 tag](https://github.com/openclaw/openclaw/releases/tag/v2026.12.11), toolchain, ordered [source patches](patches/) and expected Git trees. The same manifest drives the command line, the [hosted checks](https://github.com/josephbergvinson-projects/openclaw-control-plane/blob/main/.github/workflows/verify-reference.yml) and the installed reference. For another release, use its [original revision](../docs/history/README.md).

Use Git and Python 3.12 or later. Start in the root of this control plane repository. Keep the paths below in the same shell.

## Check the source

```sh
source_checkout="$PWD/../openclaw-2026.12.11"
python3 -B scripts/runtime_ci_config.py
git clone --depth 1 --branch v2026.12.11 https://github.com/openclaw/openclaw.git "$source_checkout"
python3 -B scripts/reconstruct_runtime.py "$source_checkout"
```

Choose a new destination. The helper requires an independent clone with its own object store and a clean working tree, including ignored files. It checks the tag object, commit, patch digests and intermediate Git trees. Expect `checked-without-applying` and `normalizedTreeVerified: true`. The source checkout stays clean.

Use [the source map](../docs/20-runtime-source-changes.md#review-a-patch) to trace a behavior to its implementation and test. The patch order matters. Each entry pins the tree after that step. Selecting individual files would produce a different tree.

## Apply one variant

For the portable source, run the following command.

```sh
python3 -B scripts/reconstruct_runtime.py "$source_checkout" --apply
```

For the Apple Silicon distribution and companion source, run this command **instead** on the clean clone.

```sh
python3 -B scripts/reconstruct_runtime.py "$source_checkout" \
  --apply --native-distribution --native-companion
```

Both variants stage changes for review. Expect `applied-and-staged`. The Apple variant also provisions the archive described in the [native guide](../docs/21-native-runtime-reconstruction.md). To compare both variants, use two independent clones.

## Source identities

Compare `git write-tree` with the field for your variant in the [package manifest](manifest.json).

| Variant | Expected tree |
| --- | --- |
| Portable | `source.normalizedTree` |
| Apple Silicon distribution | `nativeDistribution.normalizedTree` |
| Distribution with companion | `nativeCompanion.normalizedTree` |

The manifest records the originating commits. During packaging, the listed private CI workflows and their tests revert to upstream contents. Files unique to that CI setup drop out of the tree. Shared release logic travels with its tests in the [patch series](../docs/20-runtime-source-changes.md#review-a-patch).

Compare the tree before you commit. Your commit will have its own author and timestamp. Verify the native archive separately with its file digest.

## Build from the reviewed commit

Use the Node.js and pnpm versions printed by `runtime_ci_config.py`. Review the staged changes and create a local branch before building. The staging helper later compares the commit in `dist/build-info.json` with the source checkout.

```sh
cd "$source_checkout"
git diff --cached --stat
git write-tree
git switch -c local/openclaw-2026.12.11
git commit -m "Build the reviewed OpenClaw reference"
source_commit=$(git rev-parse HEAD)
node --version
pnpm --version
pnpm install --frozen-lockfile
node scripts/check-changed.mjs --base HEAD^ --head HEAD
pnpm build
```

Dependency installation runs upstream hooks and uses package registries. Follow the reconstructed checkout's `AGENTS.md` and platform build instructions for the tests and clients you intend to ship. Keep build output separate from the running installation. Continue with the [adoption guide](../docs/17-adoption-guide.md#2-install-a-separate-workspace).

## Hosted qualification

[Verify reference](https://github.com/josephbergvinson-projects/openclaw-control-plane/actions/workflows/verify-reference.yml) uses this manifest to reconstruct the portable source and verify the Apple variant. Check the selected tag and expected tree in the run before relying on a result. An installed client and a live deployment still need separate checks.

[Contributing](../CONTRIBUTING.md) · [Upstream license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
