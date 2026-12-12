# OpenClaw Control Plane

Build a persistent OpenClaw assistant that carries work from a chat request to a
verified result. This repository combines a reconstructable custom runtime,
operating instructions, account-aware tool routing and host maintenance helpers.

It is a reference for engineers comfortable with Git, Python and Node.js.
Runtime reconstruction supports Linux and macOS; the host-service examples target
macOS. Supply your own accounts, permissions and private configuration.

## How it works

```mermaid
flowchart LR
    User[Request in chat or app] --> Gateway[OpenClaw gateway]
    Gateway --> Agent[Model and tools]
    Context[Instructions, memory and account routes] --> Agent
    Agent --> Work[Direct work or delegated tasks]
    Work --> Result[Verify the result]
    Result --> Reply[Progress and final answer]
    Reply --> User
    Host[Host maintenance and recovery] --> Gateway
```

The runtime owns sessions, delegation, compaction and delivery. The workspace
supplies identity, preferences, project knowledge and operating procedures.
Tools act on the selected account; the agent reads back the result before
reporting completion. [Architecture](docs/04-system-architecture.md) explains the
boundaries, and the [calendar example](docs/07-worked-example.md) follows one task.

## Start here

| Your goal | Read |
| --- | --- |
| Understand the design in a few minutes | [Introduction](docs/00-start-here.md) and [architecture](docs/04-system-architecture.md) |
| Build your own installation | [Adoption guide](docs/17-adoption-guide.md) and [runtime reconstruction](runtime/README.md) |
| Adapt instructions, memory and account routing | [Policy](docs/05-policy-and-authority.md), [context](docs/08-memory-and-context.md) and [integrations](docs/11-integrations-and-capability-routing.md) |
| Operate long tasks, voice and scheduled work | [Continuation](docs/06-execution-and-durable-lanes.md), [delivery](docs/13-delivery-and-control-surface.md) and [scheduling](docs/12-scheduling-and-background-work.md) |
| Review measured results and possible improvements | [Evaluation and future work](docs/22-evaluation-and-future-work.md) |
| Find a specific component or procedure | [Documentation index](docs/README.md) and [runtime source map](docs/20-runtime-source-changes.md) |

## What you can reproduce

- **OpenClaw 2026.12.7** has source and Apple Silicon rebuilds for [edition 1](runtime/releases/2026.12.7-public.1/README.md) and [edition 2, with stored OAuth grants, managed browser credential bindings, and OpenAI account failover during compaction](runtime/releases/2026.12.7-public.2/README.md).
- **OpenClaw 2026.12.10** adds thread-specific Discord effort selection and paired Mac input to the [source and Apple Silicon builds](runtime/releases/2026.12.10-public.1/README.md).

- **OpenClaw 2026.11.13** has source and Apple Silicon rebuilds for the editions below. Editions 3 and 4 record the selected release and subsequent release-branch changes. Edition 5 adds gallery extraction. Edition 6 retains required file references after compaction. Edition 7 updates gateway diagnostics, private memory recall, product specifications and skill reads. Edition 8 updates how active requesters can follow up and how the runtime verifies final message delivery. It also reports losses in the selected checkpoint and preserves recent messages when the compaction summary ceiling increases. Session-owned retries after a context overflow retain the unanswered request when recovery can safely fit it. Memory search shows the matching passage in a long source chunk. Edition 9 preserves the latest valid pull-request subscription when requests finish out of order, carries the CLI deadline through backend setup, and translates owner-permission prompts. Forgetting one session preserves mixed owner and runtime text indexed from other eligible sessions. Edition 14 carries startup compaction through the browser and Apple apps. A fork from the last completed turn retains its compacted checkpoint and excludes subsequent unfinished work. The release also preserves product technical downloads, records refused tool calls accurately, updates dependencies and verifies managed-command cleanup on Darwin with two complete empty process observations. Edition 15 extracts text from direct PDF downloads and closes active managed provider responses on shutdown. Edition 16 preserves pending Discord replies through restarts, carries authorized lookups through returning workers and records failed memory saves. [Selected release](runtime/releases/2026.11.13-public.3/README.md) · [Later release branch](runtime/releases/2026.11.13-public.4/README.md) · [Gallery extraction](runtime/releases/2026.11.13-public.5/README.md) · [Compaction](runtime/releases/2026.11.13-public.6/README.md) · [Memory, extraction and skill reads](runtime/releases/2026.11.13-public.7/README.md) · [Requester follow-ups and delivery](runtime/releases/2026.11.13-public.8/README.md) · [PR subscriptions and CLI deadlines](runtime/releases/2026.11.13-public.9/README.md) · [Tool receipts, technical downloads and Darwin process verification](runtime/releases/2026.11.13-public.14/README.md) · [Provider shutdown and PDF downloads](runtime/releases/2026.11.13-public.15/README.md) · [November edition 16](runtime/releases/2026.11.13-public.16/README.md) · [November edition 17](runtime/releases/2026.11.13-public.17/README.md) · [November edition 18](runtime/releases/2026.11.13-public.18/README.md)
- **OpenClaw 2026.11.12** has an ordered source series, a Darwin ARM64 distribution
  with managed Codex 0.172 and matching Mac companion source. [Build this version](runtime/releases/2026.11.12-public.2/README.md)
- **R96** reconstructs the maintained OpenClaw 2026.10.4 gateway with its supported
  upgrade paths and managed Codex 0.160.0. [Rebuild R96](runtime/README.md#source-identities)
- **Workspace:** operating instructions, source/account routing, release
  activation, maintenance and recovery helpers.
- **Integration patterns:** configuration and fictional company examples for
  connecting your own services and devices.
- **Operating workflow:** build, install, verify and recover a selected release.

The manifest pins the maintained build, records the original 13 November R96
deployment, and identifies the frozen **R93** source for Mac companion **508**.
The 29 November compatibility review explains why 20 Doctor migrations still
matter for upgrades. [Manifest](runtime/manifest.json) · [Source targets](runtime/README.md#source-identities) · [Migration review](runtime/README.md#november-migration-review)

The delivery and evaluation guides also report field tests of later releases.
Supply the companion's local Bun security payload separately.
For the October 2026 native releases, see the [download and reconstruction notes](docs/21-native-runtime-reconstruction.md#october-2026-native-releases).

Company Alpha, Company Beta and the Personal Data Project are fictional. Example
readiness records start unverified. Enrollment and a real workflow check complete
an installation.

## Results and direction

In the frozen November comparison, the custom OpenClaw candidate and native
Codex both earned full marks on 16 of 17 qualified pairs. On the remaining
pair, OpenClaw scored 75 and Codex scored 100.
Codex finished faster in 16 pairs. A separate compaction change cut the number
of summary calls in half. The evaluation guide gives the scores, timings and
proposed changes to the execution engine. [Results and lessons](docs/22-evaluation-and-future-work.md#measured-results)

## Verify and contribute

```bash
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/native-reference-checks.test.mjs
```

[CONTRIBUTING](CONTRIBUTING.md) covers workspace fixtures, runtime checks,
confidentiality review and publication. The
[reference workflow](https://github.com/josephbergvinson-projects/openclaw-control-plane/actions/workflows/verify-reference.yml)
reconstructs and builds the pinned runtime. Use the checks attached to the commit
you adopt, then verify your installation through an ordinary task.

Designed for one trusted operator, with explicit audience and account boundaries
for shared conversations. See the [security model](docs/16-security-and-trust-model.md).
MIT licensed; retain [LICENSE](LICENSE), [runtime notices](runtime/THIRD_PARTY_NOTICES.md)
and [native resource notices](runtime/native160/README.md).
