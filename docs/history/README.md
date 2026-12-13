# Reproduce an earlier build

For a new installation, follow the [current build guide](../../runtime/README.md). Use the packages below when comparing older behavior or rebuilding a known release.

| Source family | Selection |
| --- | --- |
| Versioned releases | Choose the exact edition under [runtime/releases](../../runtime/releases/) and supply its directory to `--package-dir`. |
| Compatibility build | Use [runtime/manifest.json](../../runtime/manifest.json). This is the default when no package directory is supplied. |

Read that package's `upstream` and `toolchain` fields before cloning. Keep the patches, native artifacts, notices and digests from the same edition together. The repository history contains the previous guides and screenshots.

[Developer guide](../README.md)
