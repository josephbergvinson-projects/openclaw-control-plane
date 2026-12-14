# Reconstruct OpenClaw

The [current package](releases/2026.12.11-public.1/README.md) starts from the official OpenClaw **v2026.12.11** tag. It contains a patch series for the gateway and clients, plus an optional Apple Silicon distribution. The [source map](../docs/20-runtime-source-changes.md) shows where to look in the resulting checkout.

Use Git and Python 3.12 or later. Start in the root of this control plane repository. Keep the paths below in the same shell.

## Check the source

```sh
reference_root="$PWD"
packet="$reference_root/runtime/releases/2026.12.11-public.1"
source_checkout="$reference_root/../openclaw-2026.12.11"
python3 -B scripts/runtime_ci_config.py --package-dir "$packet"
git clone --depth 1 --branch v2026.12.11 https://github.com/openclaw/openclaw.git "$source_checkout"
python3 -B scripts/reconstruct_runtime.py "$source_checkout" --package-dir "$packet"
```

Choose a new destination. The helper requires an independent clone with its own object store and a clean working tree, including ignored files. It checks the tag object, commit, patch digests and intermediate Git trees. Expect `checked-without-applying` and `normalizedTreeVerified: true`. The source checkout stays clean.

**Keep `--package-dir` in every reconstruction command.** Omitting it selects the [compatibility manifest](manifest.json) for OpenClaw 2026.10.4. See [earlier packages](../docs/history/README.md) to reproduce a different release.

## Apply one variant

For the portable source, run the following command.

```sh
python3 -B scripts/reconstruct_runtime.py "$source_checkout" --package-dir "$packet" --apply
```

For the Apple Silicon distribution and companion source, run this command **instead** on the clean clone.

```sh
python3 -B scripts/reconstruct_runtime.py "$source_checkout" --package-dir "$packet" \
  --apply --native-distribution --native-companion
```

Both variants stage changes for review. Expect `applied-and-staged`. The Apple variant also provisions the archive described in the [native guide](../docs/21-native-runtime-reconstruction.md). To compare both variants, use two independent clones.

## Source identities

Compare `git write-tree` with the field for your variant in the [package manifest](releases/2026.12.11-public.1/manifest.json).

| Variant | Expected tree |
| --- | --- |
| Portable | `source.normalizedTree` |
| Apple Silicon distribution | `nativeDistribution.normalizedTree` |
| Distribution with companion | `nativeCompanion.normalizedTree` |

The manifest identifies the originating commits and the paths normalized for publication. Your commit will have its own author and timestamp. Check the tree before creating that commit. The native archive has a separate file digest.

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

[Verify reference](https://github.com/josephbergvinson-projects/openclaw-control-plane/actions/workflows/verify-reference.yml) checks the repository and workspace fixtures. Its runtime jobs build the compatibility manifest. When evaluating a versioned package, check the selected package, staged tree and native inputs directly. Record which build and user paths you actually tested.

[Contributing](../CONTRIBUTING.md) · [Upstream license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
