# Apple Silicon distribution and Mac companion

The [build guide](../runtime/README.md) offers an Apple Silicon variant. It stages OpenClaw source and pins a Darwin ARM64 Codex package. The OpenClaw Mac application, the Codex executable and the running gateway are three separate artifacts. Verify each one you use.

## Optional companion source

Use `--apply --native-distribution --native-companion` together on a clean checkout. The helper applies the platform overlay after the portable source series. It checks the companion against the distribution and applies a companion delta only when the manifest declares one.

In the [current manifest](../runtime/releases/2026.12.11-public.1/manifest.json), the distribution and companion have the same normalized tree. Compare `git write-tree` to `nativeCompanion.normalizedTree` before committing. Build the app with the reconstructed checkout's macOS instructions and your signing identity.

## Verify the supplied archive

The helper provisions the file in `native-package-artifacts/` inside the checkout. The result records its relative path, byte count, SHA-256, SHA-512 and origin under `nativeDistribution.artifact`. Compare them with the package manifest and [native provenance](../runtime/releases/2026.12.11-public.1/native177/native177-provenance.json).

A valid existing archive can be reused. If a file fails verification, inspect the mismatch and repeat in an empty destination. Keep the exact verified input with the release material. The archive lives outside the normalized source tree.

## Rebuild Codex from source

The [native build recipe](../runtime/releases/2026.12.11-public.1/native177/REBUILD.md) pins the Codex base, Rust toolchain, dependency inputs and tests. In that recipe `PACKET` points to the **native177 subdirectory**. In the OpenClaw commands `packet` points to the release directory containing `manifest.json`.

1. Reconstruct the Codex tree and compare its identity with [source inputs](../runtime/releases/2026.12.11-public.1/native177/source-inputs.json).
2. Build and package on ARM64 macOS. Verify the executable signatures, resource digests and [third-party notices](../runtime/THIRD_PARTY_NOTICES.md).
3. Test the final package with its own executable. Record the local digest. Toolchains and signing can affect binary bytes even when the source trees match.

## Qualify the installed app

Check the bundle version, signing identity, selected gateway and the device's authenticated connection. Exercise a harmless task in a fresh window. Confirm which device received it and read the result in the target application. A stored last-seen version can remain visible while a device is offline.

[Activation](10-runtime-releases-and-promotion.md) · [Control surfaces](13-delivery-and-control-surface.md)
