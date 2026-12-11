# Rebuild the Darwin ARM64 Codex runtime

The platform package uses Codex `rust-v0.175.0` with the adjacent source patch. It retains the stock launcher interface, ripgrep and native voice resources. Catalog backfill commits batches atomically, keeps readable sessions available during a source error, and retries the incomplete scan after access returns. The native transport preserves the original input across tool turns.

## Source

Start with the [Codex repository](https://github.com/openai/codex) at commit `e238de1bcd1053af0d24da373a37391f5dd4df63`. Apply `native175-source.patch` to the index of that checkout. The expected Git tree is `74f1e72be3c934cd988ea2e2c68825b5b57d240a`. The patch, Cargo lockfile and upstream notices have SHA-256 digests in `source-inputs.json`.

```sh
git apply --index "$PACKET/native175-source.patch"
git write-tree
```

The native build uses commit `85aec213527684df4ff8a6d277a3a7a6aeffe200`. The maintained source patch includes the state test fixture and the resolved release Cargo lock.

## Build and package

Use an ARM64 Mac, Rust 1.99.1 and a coherent Xcode compiler and macOS SDK. The package builder requires Python and npm. Set `CODEX_REPO_ROOT` to the patched checkout. Set `CARGO_TARGET_DIR` and `CARGO_HOME` to the dedicated target and dependency cache. Fetch the locked Darwin dependencies, including Git dependencies and their submodules, before the offline build.

Fetch both Darwin V8 inputs from the Codex release at `rusty-v8-v152.2.0`. Check their SHA-256 against `source-inputs.json` and the official release checksum file pinned by `third_party/v8/rusty_v8_152_2_0_release_manifests.sha256`. Set `RUSTY_V8_ARCHIVE` and `RUSTY_V8_SRC_BINDING_PATH` to the verified archive and bindings. Use short neutral build paths or remap the checkout, target, compiler sysroot, Cargo and build cache paths in Rust, C/C++ and Apple linker diagnostics.

```sh
cd "$CODEX_REPO_ROOT/codex-rs"
cargo fetch --locked --target aarch64-apple-darwin
CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0 cargo build --locked --offline \
  --target aarch64-apple-darwin --profile release \
  --bin codex --bin codex-code-mode-host --bin codex-exec-server
```

The producer uses the upstream release profile, including optimization level 3, ThinLTO, four codegen units and line tables.

Set `STOCK` to `vendor/aarch64-apple-darwin` from the official npm package `@openai/codex@0.175.0-darwin-arm64`. Set `OUT` to an empty output directory. `selected-resources.json` records the stock ripgrep executable digest and the source identities for native resource notices.

```sh
cd "$CODEX_REPO_ROOT"
target=aarch64-apple-darwin
version=0.175.0-openclaw.catalog.20261210.1
bins="$CARGO_TARGET_DIR/$target/release"
vendor="$OUT/vendor/$target"
mkdir -p "$OUT/vendor"
python3 scripts/build_codex_package.py --target "$target" --variant codex \
  --cargo-profile release --strip all --package-version "$version" \
  --package-dir "$vendor" --entrypoint-bin "$bins/codex" \
  --code-mode-host-bin "$bins/codex-code-mode-host" \
  --exec-server-bin "$bins/codex-exec-server" --rg-bin "$STOCK/codex-path/rg"
cp -R "$STOCK/codex-resources/voice" "$vendor/codex-resources/voice"
python3 codex-cli/scripts/build_npm_package.py --package codex-darwin-arm64 \
  --version "$version" --vendor-src "$OUT/vendor" --staging-dir "$OUT/npm-stage" \
  --pack-output "$OUT/codex-darwin-arm64-$version.tgz"
```

The upstream builder strips the three newly built package copies. The npm packager exposes the CLI and code-mode host and selects the CLI’s built-in executor. The published stock voice tree carries its manifest, sources, licensing and component notices. Compare every stock resource and verify both newly built executable signatures with `codesign --verify --strict`.

## Verify

Inspect the final archive as well as the staging directory. Verify its members, digests, neutral metadata and absence of private build origins. Bind the SHA-256 of the CLI extracted from the archive to the app-server tests. The native catalog proof initializes three threads, refuses one insert, checks that the entire transaction rolls back, then recovers all three after the native worker reacquires its lease. The filesystem proof makes one generated rollout file or its containing directory temporarily unreadable, checks the native database-only listing, restores access, and repeats the listing on a fresh process. An unfiltered native listing can reconcile an older catalog that already reported false completion. The source-preserving transport tests exercise real HTTP and WebSocket turns through a local fixture. The packaged CLI smoke exercises help, version, features, shell completion, the app-server subcommand, code mode and bundled ripgrep.

The recorded archive digests identify a particular release. Source reconstruction has a separate identity in the Git tree. Runtime deployment also requires the OpenClaw host tests and migration rehearsal under the final sealed distribution.
