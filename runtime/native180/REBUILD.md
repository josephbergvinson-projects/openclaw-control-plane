# Rebuild the Darwin ARM64 Codex runtime

The platform package uses Codex `rust-v0.180.0` with the adjacent source patch. It retains the stock launcher interface, ripgrep and native voice resources. Catalog backfill commits batches atomically, keeps readable sessions available during a source error, and retries the incomplete scan after access returns. The native transport preserves the original input across tool turns.

## Source

Start with the [Codex repository](https://github.com/openai/codex) at commit `cc8ab2ea5654c15673ca3095fee461c88429a0c3`. Apply `native180-source.patch` to the index of that checkout. The expected Git tree is `ab69d744dd32fc644e7836dfeb13fd2c4fed8438`. The patch, Cargo lockfile and upstream notices have SHA-256 digests in `source-inputs.json`.

```sh
git apply --index "$PACKET/native180-source.patch"
git write-tree
```

The native build uses commit `604d677e5a3fdd081e3deffeb64d99c18be75761`. The patch preserves input across tool requests and keeps catalog recovery on the upstream session store. It includes the corresponding tests and Cargo lockfile.

## Build and package

Use an ARM64 Mac, Rust 1.99.1 and a coherent Xcode compiler and macOS SDK. The package builder requires Python and npm. For build directories with spaces, set `CC_SHELL_ESCAPED_FLAGS=1`. Set `CODEX_REPO_ROOT` to the patched checkout. Set `CARGO_TARGET_DIR` and `CARGO_HOME` to the dedicated target and dependency cache. Fetch the locked Darwin dependencies, including Git dependencies and their submodules, before the offline build.

Fetch both Darwin V8 inputs from the Codex release at `rusty-v8-v152.2.0`. Check their SHA-256 against `source-inputs.json` and the official release checksum file pinned by `third_party/v8/rusty_v8_152_2_0_release_manifests.sha256`. Set `RUSTY_V8_ARCHIVE` and `RUSTY_V8_SRC_BINDING_PATH` to the verified archive and bindings. Use short neutral build paths or remap the checkout, target, compiler sysroot, Cargo and build cache paths in Rust, C/C++ and Apple linker diagnostics.

```sh
cd "$CODEX_REPO_ROOT/codex-rs"
cargo fetch --locked --target aarch64-apple-darwin
CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0 cargo build --locked --offline \
  --target aarch64-apple-darwin --profile release \
  --bin codex --bin codex-code-mode-host --bin codex-exec-server
```

The producer uses the upstream release profile, including optimization level 3, ThinLTO, four codegen units and line tables.

Set `STOCK` to `vendor/aarch64-apple-darwin` from the official npm package `@openai/codex@0.180.0-darwin-arm64`. Set `OUT` to an empty output directory. `selected-resources.json` records the stock ripgrep executable digest and the source identities for native resource notices.

```sh
cd "$CODEX_REPO_ROOT"
target=aarch64-apple-darwin
version=0.180.0-openclaw.catalog.20261225.1
bins="$CARGO_TARGET_DIR/$target/release"
vendor="$OUT/vendor/$target"
mkdir -p "$OUT/vendor"
python3 scripts/build_codex_package.py --target "$target" --variant codex \
  --cargo-profile release --strip all --package-version "$version" \
  --package-dir "$vendor" --entrypoint-bin "$bins/codex" \
  --code-mode-host-bin "$bins/codex-code-mode-host" \
  --exec-server-bin "$bins/codex-exec-server" --rg-bin "$STOCK/codex-path/rg"
mkdir -p "$vendor/codex-resources"
cp -R "$STOCK/codex-resources/voice" "$vendor/codex-resources/voice"
python3 codex-cli/scripts/build_npm_package.py --package codex-darwin-arm64 \
  --version "$version" --vendor-src "$OUT/vendor" --staging-dir "$OUT/npm-stage" \
  --pack-output "$OUT/codex-darwin-arm64-$version.tgz"
```

The upstream builder strips the three newly built package copies. The npm packager exposes the CLI and code-mode host and selects the CLI’s built-in executor. The published stock voice tree carries its manifest, sources, licensing and component notices. Compare every stock resource and verify both newly built executable signatures with `codesign --verify --strict`.

## Verify

Inspect the final archive as well as the staging directory. Verify its members, digests, neutral metadata and absence of private build origins. Bind the SHA-256 of the CLI extracted from the archive to the app-server tests. Run the four targeted suites from the patched workspace on the same target and profile. They cover preservation of source input, HTTP and WebSocket transport, catalog transaction rollback and recovery after interrupted indexing.

```sh
cd "$CODEX_REPO_ROOT/codex-rs"
cargo test --locked --offline --profile release --target aarch64-apple-darwin -p codex-core --lib source_preserving_input -- --nocapture --test-threads=1
cargo test --locked --offline --profile release --target aarch64-apple-darwin -p codex-core --test source_preserving_input -- --nocapture --test-threads=1
cargo test --locked --offline --profile release --target aarch64-apple-darwin -p codex-state --lib backfill -- --nocapture --test-threads=1
cargo test --locked --offline --profile release --target aarch64-apple-darwin -p codex-rollout --lib -- --nocapture --test-threads=1
```

The recorded archive digests identify a particular release. Source reconstruction has a separate identity in the Git tree. Runtime deployment also requires the OpenClaw host tests and migration rehearsal under the final sealed distribution.
