# OpenClaw 2026.11.13 edition 16 gateway source review

The source manifest pins 342 topics on upstream tag `v2026.11.13`. It reconstructs Git tree `53b802b0e90c536aa367af1c96cb0121bef63539`. The first 314 topics match edition 15. Each subsequent topic identifies its patch and the tree produced by applying it. [Source manifest](manifest.json) · [Edition 15](../2026.11.13-public.15/README.md)

The gateway carries an enrolled request through ordinary Discord messages, private dashboard reads and worker returns. A yielded request can resume when its worker settles. Background media jobs preserve authored progress. Compaction retains diagnostic details alongside the final outcome when both fit. Product-page extraction can associate an exact variant with a canonical gallery when the source evidence agrees.

The gateway keeps scheduled sibling results available to the originating conversation and confirms direct-message delivery against the recipient resolved by Discord. [Scheduled results](patches/330-preserve-scheduled-sibling-results.patch) · [Direct-message delivery](patches/331-preserve-confirmed-direct-message-delivery.patch)

Discord keeps a paragraph together when it fits in the next message, reducing short spillover at the message limit. [Paragraph delivery](patches/332-keep-discord-paragraphs-together.patch)

A private worker returning to the original conversation can use a personal lookup already available to that task. The same scope carries through nested work and ends when the task is stopped. [Delegated personal reads](patches/333-carry-personal-reads-into-private-workers.patch)

After a long disconnect, Discord checks the visible history before recovering a recent request. An earlier Stop or possible prior reply can hold the request for review. [Discord recovery](patches/334-recover-recent-discord-requests-after-long-interruptions.patch)

When a request asks for a combined result, a returning worker can wait for its sibling without triggering a premature Discord reply. The gateway recognizes pending work in conversations created on earlier releases. [Worker results in existing conversations](patches/336-preserve-discord-worker-results-across-session-lifecycles.patch)

Memory extraction reserves room to follow up on a source and records a failed save. A worker resuming an authorized lookup keeps the requester and destination of the original task. Docker builds include the release archives. A separate check verifies the patch used to rebuild npm. [Memory saves](patches/338-preserve-memory-extraction-room-and-outcomes.patch) · [Resumed lookups](patches/341-preserve-worker-admission-and-bundle-published-inputs.patch) · [Package inputs](patches/342-verify-package-inputs-and-exercise-requester-reads.patch)

From this control-plane repository, reconstruct the gateway source in a clean checkout.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-16
python3 scripts/reconstruct_runtime.py ../openclaw-november-16 --package-dir runtime/releases/2026.11.13-public.16 --apply
```

The managed Codex 0.172 archive and its rebuild inputs carry forward from edition 15. The Apple Silicon gateway and companion reconstruct from distribution `f7d06988ec6f`. To include them, add `--native-distribution --native-companion` to the command above. [Managed Codex provenance](native172/native172-provenance.json) · [Archive rebuild instructions](native172/REBUILD.md)
