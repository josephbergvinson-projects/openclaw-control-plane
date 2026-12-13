# OpenClaw 2026.12.10, public edition 1

The [upstream tag](https://github.com/openclaw/openclaw/releases/tag/v2026.12.10) and the [manifest](manifest.json) identify the source and the Git tree after each patch. The series includes scheduled continuation, paired desktop actions and Discord effort selection. Choosing Persistent in a Discord thread leaves other threads on their own settings. A new Discord fork uses the profile default when its parent opted into Persistent. A change to thinking effort also applies to subsequent turns of an active goal. On supported desktops, a drag can specify its duration.

Scheduled work targeting the current conversation follows its latest thinking setting. An isolated run drops the temporary runtime that Persistent selected on a previous run. Explicit account and runtime choices stay in place.

For OpenAI models, the Codex runtime accepts a model-specific reply length of low, medium, or high. New and resumed threads honor the setting unless a native choice takes precedence. Custom transport settings still affect compatibility.

Private forks keep their navigation history. Changing a goal or writing to a fork leaves its parent unsubscribed. Spawned workers still report to their requester. A coordinator with status access can explicitly request later updates with `sessions_send` and `watch: true`. Check the `watched` receipt separately from delivery.

A single-catalog CLI query now waits up to the existing provider deadline for its first page. This gives paired Macs time to return a session list before the command disconnects. Dashboard clients retain the one-second preview.

A paired Mac advertising `nativeClickOptions` can hold a click for the requested duration or perform repeated presses in a single foreground action. Use a fresh native window observation. The same provider handles clicks, scrolling and menu actions on that window. A native foreground click holds the button for 50 milliseconds by default. If an app closes a window before it acknowledges a button press, check the result before trying again.

After a device disconnects, status retains the last software version reported by its authenticated connection. Memory search distinguishes background index maintenance from pending source updates.

Discord voice sessions support per-server wake names and action handoff. Recording follows the configured participant and can deliver a summary to the selected channel. Speaker-specific context stays scoped to the authenticated speaker.

During a compatible index rebuild, memory search can still find matching text. Two SQLite indexes speed up cache eviction and duplicate checks. On the first cached search after an upgrade, the worker checks for both indexes even if an older release recorded a successful startup. Fresh replacements also create both indexes. A scheduled task can refer to its declared plan and position together.

The sidebar exposes agent selection and sharing as separate controls. On macOS, typing into an observed native window stays with the desktop provider that owns the window.

Run the reconstruction command from this repository against a clean checkout of the upstream tag.

```sh
python3 -B scripts/reconstruct_runtime.py /path/to/openclaw --package-dir runtime/releases/2026.12.10-public.1 --apply
```

Add `--native-distribution --native-companion` for the Apple Silicon companion source and the matching Codex 0.177.3 package. See the [native build instructions](native177/REBUILD.md).
