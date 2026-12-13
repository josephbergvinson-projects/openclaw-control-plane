# Runtime activation and the first installation

`../scripts/openclaw_runtime_activate.py` is the exported lifecycle owner. Its
operations are `seal`, `snapshot`, `activate`, `restore`, `retire-receipts`,
`node-toolchain-preflight`, `screen-capture-node-precondition-enroll`,
`screen-capture-enroll` and `screen-capture-check`.
It runs as the configured macOS operator account. It does not install Node,
onboard accounts, invent a predecessor, stop a working service, or turn an
incomplete installation into a successful activation receipt.

Follow the repository's [adoption guide](../../docs/17-adoption-guide.md) to
reconstruct and build the pinned source, run native onboarding, and stage and
qualify the initial gateway/node definitions. First installation establishes the state directory,
credentials, service definitions and actual working predecessor. Subsequent
candidate promotions use this helper. A fresh installation can use the same
source version as the reference without possessing any historical repair files.

## Explicit installation bindings

Set `OPENCLAW_OPERATOR_CONFIG` to the absolute path of the adopter's private
`operator.json`. The shared contract never expands shell syntax or unresolved
placeholders. All these paths must describe the same installation:

| Binding | Meaning |
| --- | --- |
| `paths.host_home`, `identifiers.host_user` | The home and account that own the gateway; the CLI verifies they match the account database. |
| `paths.state_root` | One physical runtime state directory, shared by the predecessor and candidate. |
| `paths.runtime_releases_root` | Physical parent of immutable, self-contained release directories. |
| `paths.runtime_current_link` | Symlink to the selected absolute release directory. |
| `paths.runtime_package_link` | Compatibility package symlink, whose literal target is `runtime_current_link`. |
| `paths.openclaw_cli` | CLI symlink, whose literal target is `runtime_current_link/openclaw.mjs`. |
| `paths.node_binary` | Executable Node inside the pinned installation. |
| `paths.runtime_node_alias` | Symlink whose literal target is the grandparent of `node_binary`. |
| `paths.gateway_plist`, `paths.node_plist` | The real service definitions captured with state. |
| `paths.activation_lock`, `paths.activation_result` | Shared activation lock and immutable terminal receipt path. |
| `runtime.recovery_roots` | Explicit physical external file/directory roots derived from effective agent/plugin/config bindings and the real native home/SQLite-home environment. Roots already inside `state_root` are covered there; duplicate/nested external roots are normalized. An empty list is valid only when the inventoried installation has no external recovery surfaces. |
| `paths.legacy_exec_approvals` | Legacy approvals-file location checked for absence; for a new installation use `state_root/exec-approvals.json`. Its parent must match the persisted approvals socket directory. |
| `paths.session_store`, `paths.session_reservations` | Historical session-store and reservation paths within `state_root`; these identify a preservation constraint, not a newly created store. |
| `paths.screen_capture_binding` | Private immutable Journal continuity binding. Initially `null` for an installation that has not enrolled this route; set the exact path after acceptance to require the guard on subsequent activations. |
| `paths.python_binary`, `paths.peekaboo_binary` | Executables used by the explicit Journal capture route. Use the same Python and Peekaboo executables as the installed Journal workflow. |

Set `runtime.gateway_label`, `runtime.node_label`, `runtime.gateway_port` and
`runtime.required_extensions` to the actual installation. The reference expects
bundled `discord` and `codex`; Discord must resolve to the bundled plugin,
with no stale installed-plugin record shadowing it. The gateway plist must use
the pinned Node, `runtime_package_link/dist/index.js`, `gateway`, `--port` and the
configured port, with `WorkingDirectory=host_home`, `RunAtLoad=true` and
`KeepAlive=true`. Both service environments must name `OPENCLAW_STATE_DIR` and
set `OPENCLAW_SUPERVISOR_MODE=external` and
`OPENCLAW_SERVICE_REPAIR_POLICY=external`. See
[release architecture](../../docs/10-runtime-releases-and-promotion.md).

## Journal capture acceptance and permission continuity

The source installation protects its Journal route across runtime activations.
When `paths.screen_capture_binding` is configured, the activator checks that
binding before touching either launchd job and again after the transition. It
pins the responsible Node and Peekaboo executable bytes, filesystem identities
and signatures, and the exact read-only ScreenCapture TCC row. The compiled TCC
`csreq` must pass `codesign --test-requirement` against the exact Node binary;
a valid self-signature alone is insufficient. A changed, revoked or unknown
prerequisite stops activation. The helper never repairs permissions.

A fresh installation first establishes its normal activation receipt with this
optional binding unset. Then run the explicit native acceptance below and set
`paths.screen_capture_binding` to the verified output. Keep it configured for
every later activation when using the Journal workflow. Do not unset it to bypass
a failed prerequisite, or fabricate a first-install receipt or TCC grant.

A checked restore can also establish the lifecycle prerequisite for a fresh
capture. The same commands below require the native restore owner to report
`restored`, with its exact failed-activation and start-fence hashes, the selected
predecessor release, successful bootstrap checks and the current gateway process.
`restored_stopped`, a failed bootstrap or an unbound restore does not qualify.
Capture, visual acceptance, enrollment and current-process verification carry
both the failed-activation and restore receipt hashes; keep the failed receipt.
The native `retire-receipts` operation can subsequently archive the bound receipt
set without invalidating that same process's evidence. A later lifecycle or
process still requires a fresh capture, and none of this proves scheduled sync.

Open the existing Journal app before invoking the capture. Read-only TCC log
observation requires already configured noninteractive sudo access and fails
before dispatch when unavailable. It does not prompt for credentials or change
system logging privacy settings. Use private durable evidence storage under the
configured state root, not a disposable source checkout or scratch directory.
The following variables are absolute paths from the adopter's private contract:
`$PYTHON`, `$WORKSPACE`, `$STATE`, and `$OPENCLAW_OPERATOR_CONFIG`.

```sh
CAPTURE_ROOT="$STATE/capability-evidence/journal"
mkdir -p "$CAPTURE_ROOT"
chmod 700 "$CAPTURE_ROOT"
CAPTURE_DIR="$CAPTURE_ROOT/$(date -u +%Y%m%dT%H%M%SZ)"
"$PYTHON" -B "$WORKSPACE/scripts/journal_screen_capture_acceptance.py" \
  capture --directory "$CAPTURE_DIR"
```

This creates one disabled temporary scheduler command job, manually invokes it
once, records a private Peekaboo image and TCC attribution, then removes the job.
The Python parent and two new-session children preserve the installed scheduler
route. It does not export or ingest Journal content, replay a production job,
change TCC, or restart the gateway. An uncertain result retains command receipts
for reconciliation and never retries the capture automatically.

Inspect `journal.png` and confirm it depicts the actual Journal window. Pass the
reported image hash only after that review; acceptance rejects a replaced image,
responsible process or activation receipt. Then enroll and check the evidence:

```sh
"$PYTHON" -B "$WORKSPACE/scripts/journal_screen_capture_acceptance.py" \
  accept --directory "$CAPTURE_DIR" \
  --reviewed-journal-image-sha256 "$REVIEWED_IMAGE_SHA256"
BINDING_OUTPUT="$CAPTURE_DIR/continuity-binding.json"
"$PYTHON" "$WORKSPACE/scripts/openclaw_runtime_activate.py" \
  screen-capture-enroll --acceptance "$CAPTURE_DIR/acceptance.json" \
  --acceptance-sha256 "$ACCEPTANCE_SHA256" \
  --permission-database '/Library/Application Support/com.apple.TCC/TCC.db' \
  --output "$BINDING_OUTPUT"
"$PYTHON" "$WORKSPACE/scripts/openclaw_runtime_activate.py" \
  screen-capture-check --binding "$BINDING_OUTPUT" --require-current-process
```

`$ACCEPTANCE_SHA256` is the hash returned by the acceptance command. After the
check passes, bind `paths.screen_capture_binding` to `$BINDING_OUTPUT` in private
`operator.json`. Preserve each previous immutable receipt when renewing the
binding. Include the evidence directory and configured binding in private state
backups. No original host receipt or permission state is supplied by this repo.

For a corresponding capability status record, set `screen_capture_binding` to
an object containing that absolute `path` and its `sha256`. The resolver and
configuration-invalidation helper recheck the native binding. A new responsible
process or activation makes current capability unknown and requires a fresh
explicit capture, even when code and TCC prerequisites still match. The focused
`capability_validation_runner.py --screen-capture-binding "$BINDING_OUTPUT"`
command performs the same current-process check without provider probes.
Other native capture routes keep their own evidence. This manual acceptance
proves current Journal capture capability; natural scheduled synchronization
requires a separate successful scheduler and data-delivery observation.

## Native state prerequisites

Use the initial runtime's native setup before sealing and stopping it. The
following are real commands in the pinned source, not SQL repair recipes. Here
`$OPENCLAW` is the built checkout's `openclaw.mjs` before first installation, or
the selected CLI path afterward. `$NODE` is the pinned Node executable and
`$STATE` the configured state root.
Every command must receive `OPENCLAW_STATE_DIR="$STATE"` (and the matching
`OPENCLAW_CONFIG_PATH` when that was explicitly configured).

```sh
"$NODE" "$OPENCLAW" config validate
"$NODE" "$OPENCLAW" doctor --lint
"$NODE" "$OPENCLAW" models auth login --provider openai
"$NODE" "$OPENCLAW" models auth list --provider openai
"$NODE" "$OPENCLAW" models auth order set --provider openai --agent main 'openai:your-profile-id'
"$NODE" "$OPENCLAW" models auth order get --provider openai --agent main --json
```

Login is interactive. Repeat it for the accounts the adopter actually uses,
then set the ordered list of their real profile IDs. These IDs belong in private
local state. The native order command writes persisted auth state and refreshes
the running gateway's auth view. Do not put an `openai` order override or copied
OpenAI profile records back into `openclaw.json`. API-key-only deployments do
not meet this reference's OAuth-account continuity contract.

For a package or schema upgrade the activator checks that the gateway and node
are still stopped and the selector still names the snapshot predecessor. It
atomically selects the sealed candidate so Doctor resolves the installed gateway
through the candidate's package link. It checks the selector, the package link
and the physical release identity before Doctor and again before first boot.
A changed selector alone gives no evidence that either service started.

The activator runs `doctor --repair --non-interactive --no-workspace-suggestions`
once. It supplies the path for the protected result and checks for a zero exit
code and native `status: "ok"` without a maintenance or configuration write
refusal. It protects and hashes the receipt. Native Doctor owns migration and
its readiness admission. Do not add `--json`: on this CLI it selects read-only lint
and cannot be combined with repair. Do not replace this with a parallel migration
engine, call the competing updater or retry a consumed migration attempt to obtain
a passing receipt. Preserve the installation before the reviewed repair; the
activator also requires no pending legacy approvals source or doctor claim.

Initialize the adopter's host execution policy through the native approvals
command. Prepare a private JSON policy file with `version: 1`, the adopter's
chosen `defaults`, and optional agent rules. These settings determine what the
agent can execute; the public reference does not claim a particular example is
the original host's policy. Then run:

```sh
"$NODE" "$OPENCLAW" approvals set --file "$REVIEWED_APPROVALS_POLICY"
"$NODE" "$OPENCLAW" approvals get --json
```

Without `--gateway` or `--node`, these commands target local state. `set` writes
the current SQLite approvals record and generates the socket token through the
native store. `get` alone is a read and is not an initializer. The native command
preserves or creates socket defaults; do not invent a token, copy another
operator's token, or hand-edit the database. For a new installation the default
socket and `paths.legacy_exec_approvals` should both be under `state_root`.

The activation config additionally requires `auth` to be an object without
legacy `cooldowns` or OpenAI profile shadows, `skills.entries.goplaces.enabled`
to be false without an embedded API key, and the required bundled plugins enabled.
The stopped snapshot records the configured `plugins.load.paths` list in order.
Omitting `load` or `paths` records an empty list.
An upgrade can keep the list or change it in the reviewed configuration. When
there is a reviewed post-Doctor configuration, it determines the expected
final list. Rollback restores the stopped configuration. A plugin can stay
registered and disabled. The native plugin loader handles discovery.
The preference profile supplies the reference choices.
Validate the merged native config with the installation's own settings.

## Bind the adopter's auth order without copying credentials

Select the intended accounts with the native order command above. Bind the
count and digest of that exact sequence in the private operator contract before
capturing the first snapshot. The native command supplies the selected main
agent order on both supported releases. This pipeline emits only the two values
to put in the contract.

```sh
"$NODE" "$OPENCLAW" models auth order get --provider openai --agent main --json |
  "$NODE" --input-type=module -e '
    import { createHash } from "node:crypto";
    import { readFileSync } from "node:fs";
    const { agentId, provider, order } = JSON.parse(readFileSync(0, "utf8"));
    if (agentId !== "main" || provider !== "openai" || !Array.isArray(order) ||
        order.length === 0 || new Set(order).size !== order.length ||
        !order.every(id => typeof id === "string" && id.trim())) process.exit(1);
    const sha = createHash("sha256").update(JSON.stringify(order)).digest("hex");
    console.log(JSON.stringify({ expected_auth_order_count: order.length, expected_auth_order_sha256: sha }));
  '
```

Set `runtime.expected_auth_order_count` and `runtime.expected_auth_order_sha256`
to the reviewed values. Repeat enrollment when you deliberately change the
account order. The activator independently reads the persisted policy, confirms
every selected account is usable and checks the expected order. The inspection interface depends on the installed release. The compatibility package uses a combined check. For the current versioned package, check the asynchronous policy snapshot, native credential eligibility and local socket store. During a
stopped upgrade, the activator checks credential and socket continuity across
the Doctor write before it starts the candidate. Each installation keeps its own
policy, account material and socket.

## Declare the session reservation mode

The activator can preserve an existing session-quarantine reservation record. A fresh installation has none. Set `runtime.session_reservations_mode` to match the installation.

- `required`: the existing file must be a physical JSON file with mode `0600`,
  its `storePath` must equal `paths.session_store`, and its exact bytes must match
  the adopter-supplied `runtime.session_reservations_sha256`.
- `absent`: no filesystem entry may exist at `paths.session_reservations`,
  including a directory or dangling symlink. There is no digest to fabricate.

Both paths must stay within the physical state root. The mode and observed
presence are part of the snapshot and the preflight, post-migration, post-boot,
repeat-invocation and restore comparisons. A missing required file fails. It
never selects absent mode automatically. Switching the setting cannot make a
snapshot captured under the other setting valid. Restore extracts the actual
archive and verifies its original mode and presence. Do not manufacture an empty
historical reservation record to make a gate pass.

This is a deliberate portability adaptation to the exported lifecycle helper;
it is not a change to the pinned OpenClaw runtime patch.

## Promotion and recovery

Check the selected package with `SystemBackend.verify_candidate_discord`
against the current configuration before stopping the gateway. The registry
includes both inventories and their differences. Only its JSON output may
use up to 4 MiB. Other commands and standard error retain the 1 MiB limit.
Keep the installation records and the loaded plugin source in the check.
Activation repeats it against stopped state.

Prepare a self-contained candidate with no symlinks escaping its release root,
make all physical release contents non-writable, and retain the build's exact
commit in `dist/build-info.json`. The activator checks these properties itself.
Use the candidate and stopped-snapshot command sequence in the
[adoption guide](../../docs/17-adoption-guide.md), with a unique snapshot directory.
When the package version or declared state or agent schema changes, pass the
reviewed input file to `--upgrade-config`. If Doctor
rewrites the configuration in rehearsal, also pass the reviewed output file to
`--upgrade-config-after-doctor`. Use absolute paths to mode-`0400` files and
translate any copy-only paths to their reviewed deployment values. The ordinary
activation with unchanged version and schemas takes neither argument.

The activator checks the actual root file against Doctor’s write receipt and
carries its verified hash through the first start and subsequent readback.
When Doctor writes a new `wizard.lastRunAt`, that timestamp must fall within
the observed invocation. Substituting the reviewed timestamp must reproduce the
entire reviewed file byte for byte. An unrelated edit, unexpected config write
or inconsistent receipt stops the upgrade before the candidate starts.

Size the maintenance interval using the measured drain, stopped snapshot,
migration, startup and readmission on a representative copy. Recheck scheduled
work against that duration before draining the live gateway.

Before capture, inventory every actual external state owner. Include configured
agent/plugin directories and config includes, native rollout/home and separately
configured SQLite homes, and the matching companion application. The native
database inventory must cover all seven database families at their real locations;
do not infer them from a guessed default home. Record those physical roots in
`runtime.recovery_roots`. The same helper captures them in its versioned stopped snapshot
and rejects a later attempt to reinterpret that generation under different roots.

Settle writer custody before snapshot or restore through the affected native
application/service owners and retain their lease fences. A stopped Gateway/node
alone cannot settle a separate native process. The helper's additional open-file
checks are supplemental observations: an empty `lsof` result does not prevent a
writer from reopening a file later. Do not stop unrelated applications or projects
to manufacture quiescence. If required custody cannot be settled, preserve the
current installation and report the actual missing prerequisite.

Rehearse native migration on copied state and whole-generation restoration before
the live switch. Restoration must recover the matching code/application, config,
state, rollout history and every inventoried database family. Selecting old code
against migrated databases is not rollback. The restore procedure quarantines
post-upgrade surfaces before extraction and retains failed-state evidence.
It streams hashes of external files and checks that their physical identity and
metadata remain stable. Use `quarantinedFailedSurfaces` in the restore receipt
to locate the failed state. Quarantine and partial paths end in
`.failed-<commit12>-<manifest16>` and `.partial-<commit12>-<manifest16>`.
These identifiers use the first 12 hex digits of the candidate commit and the
first 16 of the stopped manifest SHA-256. Keep previous attempts intact,
including older commit-only paths. A new attempt needs a fresh stopped snapshot.

A successful candidate consumes a single start fence and writes an immutable
receipt. Repeating the command reads and verifies that receipt; it does not
start again. A failed or uncertain consumed start requires the matched snapshot
restore. `restore --after-success` applies only to an explicitly stopped rollback
of a successful version upgrade and leaves the restored queue stopped. Receipt
retirement has its own exact terminal and live verification gates; deleting
receipt files manually is not a valid way to retry.

The retention children share `paths.runtime_retention_lock`; release retention
also uses the activation lock and result. Configure
`paths.runtime_release_retention_artifacts`,
`paths.runtime_promotion_retention_artifacts`, `paths.runtime_promotions_root`,
`paths.cli_root`, `runtime.launchagent_label_markers`, and, if retaining the
historical privileged-build cleanup, `paths.approval_a_execution_root`.
A missing historical build root is an accepted no-op. The latter helper keeps
its root-ownership checks and must run in a separately authorized privileged
maintenance invocation. It is not part of ordinary user activation.

## Managed Node transitions

A reviewed Node change uses this same activation owner. The
`screen-capture-node-precondition-enroll` operation records the candidate's existing
permission and code evidence; it neither grants permission nor performs capture.
Pass the immutable private transition declaration and its reviewed digest as global
options before the selected operation:

```sh
"$PYTHON" "$WORKSPACE/scripts/openclaw_runtime_activate.py" \
  --node-toolchain-transition "$NODE_TRANSITION" \
  --node-toolchain-transition-sha256 "$NODE_TRANSITION_SHA256" \
  node-toolchain-preflight
```

Run that read-only preflight before stopping the predecessor. It checks the
declared transition, service/support bindings and candidate permission prerequisites;
it does not start or stop services. Use the same declaration for the subsequent
seal, snapshot, activation and any matching restore. The
[Node transition contract](../../docs/10-runtime-releases-and-promotion.md#explicit-node-security-transition)
describes preserved controls and post-activation effective-access acceptance.
