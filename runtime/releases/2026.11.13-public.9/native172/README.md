# Managed Codex 0.172 for Apple Silicon

This packet reconstructs the Codex CLI used by the OpenClaw Darwin ARM64 distribution. The base is OpenAI’s `rust-v0.172.0` tag. The changes preserve original model input across tool turns and make the conversation catalog recover from interrupted writes and temporarily unreadable history files.

## Reconstruct the source

Start with a clean Codex checkout at `3d86e43b075adeba2193ec5c22ac92f55afd82e6`. Set `PACKET` to the absolute path of this directory. Apply the patch from that checkout and compare the resulting tree.

```sh
git apply --index "$PACKET/native172-source.patch"
git write-tree
```

The expected tree is `ff860c6cb0fd2da1a9d54486e21260a7e7217944`. The state-unit fixture has a separate patch against this tree. The two patches and the compiler inputs have independent digests. [Source inputs](source-inputs.json) · [State-unit fixture](unit-test-source.json)

## Build and verify

The rebuild guide covers the locked toolchain, the three native executables, stock resources, and checks on the packaged CLI. The resource inventory traces the bundled voice components, ripgrep and the V8 build inputs to their upstream sources. [Rebuild guide](REBUILD.md) · [Selected resources and notices](selected-resources.json) · [Codex license](LICENSE) · [Upstream notice](NOTICE)

The archive is 154,274,987 bytes and contains 43 files. The package record lists each member’s size, mode and SHA-256, plus the complete archive’s SHA-256 and SHA-512. [Package and source digests](native172-provenance.json)
