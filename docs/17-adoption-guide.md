# Set up an installation

For a workspace preview, go straight to [step 2](#2-install-a-separate-workspace). To operate a gateway, start with the source build and one account. Add other services once an ordinary request works. The service instructions below target macOS.

| Path | Purpose |
| --- | --- |
| `reference_root` | Clone of this control plane repository |
| `source_checkout` | Independent OpenClaw source clone for review and build |
| `agent_workspace` | New private workspace for policy, account references and project notes |
| `OPENCLAW_STATE_DIR` | Native configuration, authentication, sessions and schedules |
| `initial_release` | A separate copy of the reviewed build for the installed services |

Use absolute paths. Keep the workspace and mutable state outside source and releases. For an existing installation, see [promotion and rollback](10-runtime-releases-and-promotion.md).

## 1. Reconstruct and check the runtime

Run the [repository checks and workspace fixtures](../CONTRIBUTING.md#workspace-behavioral-fixtures). Follow [reconstruction and build](../runtime/README.md) using the [runtime manifest](../runtime/manifest.json). Choose the native variant if you need the paired Mac companion. Record `source_commit` before building. Confirm the built CLI runs with the pinned Node executable.

```sh
node_executable=$(command -v node)
"$node_executable" "$source_checkout/openclaw.mjs" --version
cd "$reference_root"
```

## 2. Install a separate workspace

For a preview only, start in the control plane repository and set `reference_root="$PWD"`. Choose an unused destination. Run the second Python command only after reviewing the plan.

```sh
agent_workspace="$HOME/OpenClawReference"
python3 -B "$reference_root/scripts/install_workspace.py" "$agent_workspace" --dry-run
python3 -B "$reference_root/scripts/install_workspace.py" "$agent_workspace"
```

Open `REFERENCE.md` at the destination. Check `AGENTS.md`, `SOUL.md` and `USER.md`. Adapt the example companies, project paths, preferences and standing instructions. The detailed tools guide lives in `runbook/tools-reference.md` and can be read when needed.

The installer copies source helpers, registries, templates and reference material. It writes a manifest and two local configuration inputs. It leaves services stopped and accounts unenrolled.

- `operator.json` contains workspace and home paths. Add the paths, identities and service expectations required by each helper. You can also pass `--operator-config` at install time if its workspace path matches the destination.
- `config/openclaw.json` contains [rendered preferences](../config/README.md) to merge into native settings. Check the models and routes against the accounts you can use.

Keep private memory and provider state out of public commits. Inspect the generated ignore rules and staged files before initializing workspace history.

## 3. Initialize native state and connect a model

Use a new state root. Run the CLI, gateway, node and scheduled helpers against the same configuration. For a fresh default-profile setup, set `OPENCLAW_STATE_DIR` and use the `openclaw.json` inside it. Check inherited `OPENCLAW_CONFIG_PATH` and `OPENCLAW_PROFILE` before proceeding.

```sh
export OPENCLAW_STATE_DIR="$HOME/.openclaw-reference"
export OPENCLAW_CONFIG_PATH="$OPENCLAW_STATE_DIR/openclaw.json"
"$node_executable" "$source_checkout/openclaw.mjs" onboard --classic --no-install-daemon
```

Choose the local gateway, installed workspace and an authenticated provider. Bind the operator's stable, provider-prefixed identity under [`commands.ownerAllowFrom`](../config/README.md#permission-and-host-choices). Keep service installation for [step 6](#6-establish-the-first-installed-runtime).

Review the preference patch before applying it. Arrays replace existing arrays, including model fallbacks and external plugin paths. Omitted fields keep their previous values. See [compaction settings](../config/README.md#existing-compaction-overrides) if adopting the profile on a previously configured state.

```bash
"$node_executable" "$source_checkout/openclaw.mjs" config patch --file "$agent_workspace/config/openclaw.json" --dry-run
"$node_executable" "$source_checkout/openclaw.mjs" config patch --file "$agent_workspace/config/openclaw.json"
"$node_executable" "$source_checkout/openclaw.mjs" config validate --json
```

Read back the installed defaults with `config get agents.defaults.model.primary` and `config get agents.defaults.thinkingDefault`. Check the accepted model and effort on an ordinary request too. Saved sessions, scheduled tasks and [workers](../config/README.md#child-model-and-effort) can override the defaults. On upgrades, check migrated monitoring jobs under [automations](12-scheduling-and-background-work.md).

### Configure and check local memory

The sample uses local embeddings. For the bundled llama.cpp route, run the model configuration wizard on the same state directory.

```sh
"$node_executable" "$source_checkout/openclaw.mjs" configure --section model
```

Select the managed local server and the embedding-only option. Keep your chosen chat model. Add a harmless, distinctive fact to a test memory file in the workspace. Replace the sample query below with a question that exercises that fact.

```bash
"$node_executable" "$source_checkout/openclaw.mjs" config validate --json
"$node_executable" "$source_checkout/openclaw.mjs" config get agents.defaults.model.primary
"$node_executable" "$source_checkout/openclaw.mjs" config get models.providers.llama-cpp.localService --json
"$node_executable" "$source_checkout/openclaw.mjs" memory status --agent main --deep --json
"$node_executable" "$source_checkout/openclaw.mjs" memory index --agent main
"$node_executable" "$source_checkout/openclaw.mjs" memory search "QUESTION ABOUT A KNOWN NONSECRET MEMORY FACT" --agent main --max-results 3 --json
```

Confirm the returned source and inspect the chat model after setup. The [memory guide](08-memory-and-context.md) covers stale or missing results.

## 4. Enroll accounts and bind preservation state

Use the provider's supported sign-in flow and native credential store. Check the identity and a permitted read for each account. After installation, verify persistence across restart and the next actual refresh. A successful login establishes access at that moment.

Follow the [native state prerequisites](../workspace/runbooks/runtime-activation.md#native-state-prerequisites) to initialize execution approvals and bind the expected model account order. Declare the session-reservation mode that matches your installation. A fresh installation normally has no historical reservation file.

## 5. Bind integrations and device capabilities

Configure the [route resolver](11-integrations-and-capability-routing.md) with the account, service and executable references for one real operation. Check the selected tenant and target in the provider. For paired devices, verify permissions on the executable and host that will perform the action. Test a harmless operation in the application.

Connect one chat channel with the intended requester and reply destination. After the gateway starts, verify a task in both the target service and the chat.

### Register projects for native delegated work

If using managed worktrees, run these commands **after** service startup. Inspect the current list and register only missing canonical roots. Substitute your path and project name.

```bash
"$node_executable" "$source_checkout/openclaw.mjs" gateway call projects.list --json
"$node_executable" "$source_checkout/openclaw.mjs" gateway call projects.register --json --params '{"path":"/absolute/canonical-repository","name":"Repository name"}'
```

Store the returned ID in the corresponding `native_openclaw_project_id` field of the private `registry/project_topology.json`. Verify with `projects.list`. To spawn a visible worker in a managed worktree, use `sessions_spawn` with `runtime: "subagent"`, `visible: true`, `projectId` and `worktree: true`. Omit `cwd` and `execNode` on that route.

## 6. Establish the first installed runtime

The activator needs a working predecessor. This section creates the initial installation on an empty host. Run the steps from a separate macOS terminal under the target operator. Carry over the paths and state variables from the earlier steps.

1. Stage and seal the reviewed build.
2. Render the gateway and node definitions into a new directory. Inspect their arguments, environment and startup settings.
3. Install the selectors and definitions. Keep a single owner for app login.
4. Start the gateway, then the node. Verify the loaded services, device connection and an ordinary task.

<details>
<summary>macOS first-install commands and expected results</summary>

### Package and seal the initial release

Choose a new physical `initial_release` directly under `paths.runtime_releases_root`,
with a descriptive name such as `openclaw-reference-initial`. Set `source_commit`
to the complete commit recorded after reconstruction, not the original host's
commit. This must match the build's `dist/build-info.json`. The already completed
frozen install and build
must include the full dependencies and required bundled plugins.

Keep the completed source checkout exclusive while staging. The exported staging
helper requires its clean Git HEAD and `dist/build-info.json` to match `source_commit`.
It copies the completed build with independent regular-file identities, retaining
internal relative symlinks and excluding the Git database and known build caches.
A completed `dist/OpenClaw.app` is copied in full, including cache-named resources
covered by its signature. If this bundle is present, verify its staged copy with
`codesign --verify --deep --strict` and accept that result before sealing.
Generated executable `node_modules/.bin` shims that contain the exact source path
are relocated to the candidate path; ordinary source files are not rewritten.
Escaping, absolute or dangling symlinks fail staging.

If local verification placed regenerable caches inside the source checkout, identify
their top-level directory explicitly, for example by adding
`--exclude-root .reference-build` to the staging command. The option is repeatable,
accepts only simple basenames, and rejects protected build/dependency roots and any
root containing tracked source. The receipt records these extra exclusions. It does
not exclude a nested directory merely because it has the same name.

```bash
python3 "$agent_workspace/scripts/stage_runtime_release.py" \
  --source "$source_checkout" --candidate "$initial_release" \
  --source-commit "$source_commit" --receipt "$staging_receipt"
export OPENCLAW_OPERATOR_CONFIG="$agent_workspace/operator.json"
python3 "$agent_workspace/scripts/openclaw_runtime_activate.py" seal \
  --candidate-release "$initial_release" --source-commit "$source_commit" \
  --output "$initial_seal"
```

Both `staging_receipt` and `initial_seal` are new absolute paths outside the source
and release directories. The staging helper verifies the copied files, rechecks source
identity and contents, makes the candidate read-only and records file and shim hashes.
An interrupted or failed copy remains visible for inspection and is not overwritten
by a retry. Staging does not execute or seal the candidate.

The activator independently
checks the tree, source commit, entrypoints, plugins and every dependency symlink; it
refuses links into the build checkout or shared stores. A failed seal is not a release:
inspect the reported closure issue and rebuild the candidate through the supported
package/build path. Do not weaken the seal or point a service at an unsealed copy.
Retain the source checkout as source, not as a second running installation.

### Stage exact gateway and node definitions

Populate the path and runtime fields listed in the
[activation runbook](../workspace/runbooks/runtime-activation.md#explicit-installation-bindings).
`paths.host_home` must match `identifiers.host_user`. `paths.node_binary` names the
pinned executable; `paths.runtime_node_alias` names a symlink to its grandparent.
The CLI/package/current links each have a distinct declared role.
This first-install recipe uses the native default labels `ai.openclaw.gateway`
and `ai.openclaw.node`, with their matching filenames under
`host_home/Library/LaunchAgents`. The pinned native node controller always selects
`ai.openclaw.node`; arbitrary custom labels would make its status/stop commands
inspect a different service. The staging mode rejects that mismatch. Keep
`OPENCLAW_PROFILE` unset and `OPENCLAW_LAUNCHD_LABEL=ai.openclaw.gateway` for these
native lifecycle commands. Existing custom installations require an explicit
service-identity review before adopting the promotion contract.

```bash
python3 "$agent_workspace/scripts/materialize_host.py" \
  "$agent_workspace" "$runtime_review_directory" --runtime-services --dry-run
python3 "$agent_workspace/scripts/materialize_host.py" \
  "$agent_workspace" "$runtime_review_directory" --runtime-services
```

The review directory must be new. This mode stages only the gateway and node, so an
unconfigured backup account cannot block first runtime installation. Both definitions
are disabled, with `RunAtLoad=false` and `KeepAlive=false`. Their arguments already use
the exact pinned Node and package selector expected by the activator. They bind native
config/state, operator config, working directory and log paths. No service or link is
installed or started by materialization.

### Install the reviewed selectors and definitions

Set the following shell variables from the corresponding private operator bindings:
`current_link`, `package_link`, `cli_link`, `node_alias`, `gateway_plist`, `node_plist`,
`gateway_label` and `node_label`. `cli_link` is `paths.openclaw_cli`. Verify that the
state root and its config already exist and that both launchd service labels are
absent. The new selector/link and plist paths must be absent, including dangling
symlinks. The following bounded preparation uses exclusive operations and refuses any
existing destination; it never replaces a working installation:

```bash
python3 - "$agent_workspace" "$initial_release" "$runtime_review_directory" <<'PYCODE'
import importlib.util, os, pathlib, plistlib, sys
workspace, release, staged = map(pathlib.Path, sys.argv[1:])
spec = importlib.util.spec_from_file_location('operator_contract', workspace / 'scripts/operator_contract.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
c = module.load_operator_contract(workspace / 'operator.json')
node = c.require_path('paths.node_binary')
current = c.require_path('paths.runtime_current_link')
links = {
    current: release,
    c.require_path('paths.runtime_package_link'): current,
    c.require_path('paths.openclaw_cli'): current / 'openclaw.mjs',
    c.require_path('paths.runtime_node_alias'): node.parent.parent,
}
if len(links) != 4:
    raise SystemExit('The four first-install selector/support paths must be distinct')
plists = {}
for role in ('gateway', 'node'):
    target = c.require_path(f'paths.{role}_plist')
    value = plistlib.loads((staged / 'launchd' / target.name).read_bytes())
    value.update(Disabled=False, RunAtLoad=True, KeepAlive=True)
    plists[target] = plistlib.dumps(value, sort_keys=True)
if len(plists) != 2 or set(links) & set(plists):
    raise SystemExit('The two service definition paths must be distinct from each other and all links')
for target in (*links, *plists):
    if os.path.lexists(target):
        raise SystemExit(f'First-install destination already exists: {target}')
default_profile = c.require_path('paths.host_home') / '.openclaw'
if default_profile.is_symlink():
    raise SystemExit('Default app profile must be a physical directory for mount-independent attach-only policy')
markers = (default_profile / 'disable-launchagent',
           c.require_path('paths.state_root') / 'disable-launchagent')
for marker in markers:
    if marker.is_symlink() or (marker.exists() and not marker.is_file()):
        raise SystemExit(f'Invalid native attach-only marker: {marker}')
default_profile.mkdir(mode=0o700, parents=True, exist_ok=True)
for marker in markers:
    try:
        fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        if marker.is_symlink() or not marker.is_file():
            raise SystemExit(f'Native attach-only marker changed during preparation: {marker}')
    else:
        os.close(fd)
for target, destination in links.items():
    target.parent.mkdir(parents=True, exist_ok=True)
    target.symlink_to(destination)
for target, payload in plists.items():
    target.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(payload)
(c.require_path('paths.state_root') / 'logs').mkdir(mode=0o700, exist_ok=True)
PYCODE
```

This deliberately enables only the two reviewed runtime definitions. A partial file
preparation failure stays visible for inspection and does not start anything. Verify
all four literal symlink targets, plist contents and their `0600` modes. The gateway
must have `WorkingDirectory=host_home`, `RunAtLoad=true`, `KeepAlive=true` and the exact
`gateway --port` vector; the node uses `node run --host 127.0.0.1 --port` with the same
port. Both use external supervisor/repair mode. Native node authentication resolves
from the initialized local gateway configuration; do not paste tokens into a plist.

### Keep one app login owner

Use the existing native `ai.openclaw.mac` login job as the sole app startup owner.
It is managed by the app's launch-at-login preference and the normal app install
procedure. Preserve that preference when replacing the app. The staged
`runtime-environment` helper only publishes canonical state/config paths and
external supervisor/repair flags; login or mount events must never make it execute,
bootstrap, kickstart or otherwise launch the app. It has no app-start fallback when
the native job is absent or disabled.

Publish and verify the environment before starting the native app job. Retain the
native job's explicit canonical state/config bindings; separate login jobs have no
guaranteed launch order. During maintenance inspect the persisted and loaded native
app job and environment publisher, then preserve their prior enablement states.
Changing future triggers does not authorize terminating an active app or Gateway.

Keep physical `disable-launchagent` markers in both the default account-home profile
and canonical state directory before enabling the app. A manual/Finder launch can
precede login environment setup, and the internal marker must still block native
Gateway installation when the external volume is absent. These markers express
lifecycle ownership; they do not create another configuration or account store.
The publisher refuses to create a missing canonical state root or publish its route.

The publisher does not read Keychain credentials or export a global Gateway token.
It clears the obsolete inherited/global variable and uses the native configuration
auth bridge. Remove the old token-producing login script during migration as well
as clearing its already-loaded value. Preserve Keychain items and secret references
used by other consumers. Keep the exact Gateway/node selector definitions above;
a stock `gateway install --force` rewrite would bypass that external owner.

### Start and qualify the real predecessor

After checking the exact installed files, bootstrap each service once from the local
GUI user's domain. These are actual service starts, unlike the preceding staging:

```bash
launchctl enable "gui/$(id -u)/$gateway_label"
launchctl bootstrap "gui/$(id -u)" "$gateway_plist"
"$node_executable" "$cli_link" gateway status --json
"$node_executable" "$cli_link" gateway call health --json
launchctl enable "gui/$(id -u)/$node_label"
launchctl bootstrap "gui/$(id -u)" "$node_plist"
"$node_executable" "$cli_link" node status --json
"$node_executable" "$cli_link" devices list --json
"$node_executable" "$cli_link" nodes status --json
```

If the new node needs pairing, inspect the exact pending identity and use native
`devices approve <requestId>` for that request, then repeat the status read. Do not
approve an unrelated pending device. Inspect loaded launchd arguments, working
directory, process executable/entrypoint, selected release, health endpoints and the
actual node connection. Retain a dated first-install record and the seal, then run a
small authorized model/channel request and verify its result. That working installed
release and state are now the predecessor for a subsequent promotion. No activation
success receipt is claimed for this separate first-install operation.

</details>

### Later promotions and maintenance

Use the [activation runbook](../workspace/runbooks/runtime-activation.md) for a later release, including a stopped snapshot and any configuration migration. For the Journal integration, complete [capture acceptance](../workspace/runbooks/runtime-activation.md#journal-capture-acceptance-and-permission-continuity) with the installed executable.

Render [maintenance definitions](../workspace/runbooks/host-maintenance.md) into a separate review directory. Enable only the services you use. Verify the first scheduled run independently of the manual test.

## 7. Test the experience

Choose cases that exercise the components you installed. Use controlled accounts and disposable objects for changes. The [workflow guide](07-worked-example.md) shows how to combine these checks into a whole task.

| Test | Expected result |
| --- | --- |
| A private brief prepared for a shared audience | The deliverable reflects the operator’s preferences and includes only material suitable for its readers. |
| Two projects on the same provider | Each operation uses the intended identity and resource. A missing grant on one project never redirects the action to the other. |
| A prior decision in a fresh session | Correct project, primary source and updated decision. |
| A background task with a follow-up | Work resumes in the intended conversation and reports the verified outcome once. |
| A task interrupted after a write | The assistant reconciles the existing effect before trying again. |
| A paired device action | The intended device performs the action and shows the expected change. |
| An authorized voice task | Correct speaker context, spoken acknowledgement and delivery to the selected audience. |

## Installation acceptance

Record the source commit, build and service identities, effective configuration, account checks, user-visible results and remaining gaps. Keep that record private. Verify recovery on an isolated copy before relying on it.

[Evaluation](22-evaluation-and-future-work.md) · [Verification](15-evidence-audit-and-verification.md) · [Host maintenance](19-host-operations-and-backups.md)
