# OpenClaw 2026.11.12

Public edition 2 uses a generic test account for browser sign-in. The original source and Darwin references are recorded in the manifest, together with the paths that differ in this edition. [Historical edition](../2026.11.12/README.md)

This packet rebuilds the customized gateway from official OpenClaw `v2026.11.12`. The source changes are individually reviewable. Each patch in the manifest names its prerequisite position and the Git tree it must produce. The Darwin package adds the managed Codex 0.172 CLI for Apple Silicon. The Mac app and Darwin gateway use the same source tree. [Release manifest](manifest.json) · [Native package and rebuild guide](native172/README.md)

## Reconstruct and build

Run these commands from the control-plane checkout. Set `CHECKOUT` to the path for a new upstream clone. The source reader verifies the tag, each patch and the resulting tree. The final command stages the reviewed source in the clone.

```sh
PACKET="$PWD/runtime/releases/2026.11.12-public.2"
git clone --depth 1 --branch v2026.11.12 https://github.com/openclaw/openclaw.git "$CHECKOUT"
python3 scripts/reconstruct_runtime.py "$CHECKOUT" --package-dir "$PACKET"
python3 scripts/reconstruct_runtime.py "$CHECKOUT" --package-dir "$PACKET" --apply
```

For an Apple Silicon gateway or app, use `--apply --native-distribution --native-companion` on the clean clone in the last command. The reader applies the distribution overlay, verifies the companion tree and obtains the archive pinned in the manifest. The archive contains the native CLI, code-mode host and stock support files.

Use Node 24.22.1 and pnpm 12.15.0. Run `pnpm install --frozen-lockfile` and `pnpm build` in the reconstructed checkout. A release build records its source commit in `dist/build-info.json`. Commit the staged source locally first if you need that build receipt to identify the reconstructed tree.

For a network-isolated release build, prepare the two Darwin worker dependencies while the build host can reach the package registry. OpenClaw's worker builder verifies the archives against the frozen lockfile and reuses them from the checkout's `.artifacts/worker-native-assets/` directory. Run this once in the reconstructed checkout after dependency installation.

```sh
node --import ./scripts/tsx.mjs --input-type=module <<'JS'
import { prepareWorkerDarwinNativeAssets } from './scripts/lib/fs-safe-worker-native-assets.mts';
import { resolveFsSafePackageManifest } from './scripts/lib/fs-safe-windows-helper-asset.mts';
const root = process.cwd();
await prepareWorkerDarwinNativeAssets(root, resolveFsSafePackageManifest(root));
JS
```

## Rehearse an upgrade from R96

Run the candidate's Doctor on an isolated copy of the stopped predecessor. Include the shared database, registered agent stores, configuration and scoped workspace files. A newly initialized store misses several real upgrade paths. Keep outbound delivery and schedules off during this rehearsal.

- **Data.** R96 and upstream assigned different migrations to agent schema 25. Check which tables and triggers are actually present. Compare session history and pending final replies before and after migration, including two requests awaiting separate replies in one conversation. Read the resulting schema and rows through an independent connection.
- **Schedules.** Compare job IDs, enabled state, destinations, model and reasoning effort. An explicitly disabled monitor should still be disabled after conversion. Check that its scoped workspace instructions reached the converted job.
- **Local access.** `agents.defaults.ownerPermissionMode` supplies the default for an authenticated owner's request. An explicit session mode takes precedence. Try the same harmless file read as the owner, a permitted worker and another participant in the room. Check that a queued request respects a subsequent revocation. After Doctor and restart, read back the setting and repeat the owner's read.
- **Remote workers.** On R96, the authenticated owner’s Full setting can admit a declared command on an active paired worker. The successor requests approval for that command if the selected worker and session have no matching grant. In rehearsal, run a harmless command on an already active worker, repeat it with a matching grant, then switch the target. Only the matching grant should carry over to a repeat invocation.
- **Browser sign-in.** The stable browser can reuse a signed-in tab. A scheduled read that relied on R96 filling a saved login can stop when that session expires. Test renewal on a disposable account with the same sign-in method. For an unattended job, verify that its account-scoped integration can read the intended resource after expiry.
- **Mac authentication.** Ordinary paired desktop controls continue to use their existing macOS permissions. R96 also had a helper for completing certain native authentication prompts. With the successor, an operator completes those prompts on the Mac. Rehearse a fresh sign-in on a disposable account if your workflow relies on that step.
- **Rollback.** Restore the previous runtime together with the matching state snapshot. Open it with the previous release and verify the original job definitions and outstanding replies.

## Follow a change

| Question | Start here |
| --- | --- |
| Which source files changed, and in what order? | [Ordered patch series](manifest.json) |
| Which dependencies distinguish the Apple Silicon release? | [Darwin distribution overlay](openclaw-2026.11.12-native-distribution.patch) |
| Which source, compiler and vendor resources produced the CLI? | [Native source inputs](native172/source-inputs.json) · [Resources and notices](native172/selected-resources.json) |
| Which archive and executable did installation select? | [Member digests](native172/native172-provenance.json) |
| How do I qualify and promote this on my own host? | [Runtime releases and promotion](../../../docs/10-runtime-releases-and-promotion.md) |

The R96 packet and its original download instructions remain available under the runtime index. [Reference and earlier native packages](../../README.md)
