# Route an operation to the right account

An integration can be authenticated and still point at the wrong company. Choose the source, operation, account and destination independently, then confirm the provider's view of them.

```mermaid
flowchart TB
    T["Task and project context"] --> R["Select a route for the requested operation"]
    M["Account and workspace registry"] --> R
    R --> P["Read provider identity and tenant"]
    P --> Q{"Do identity, tenant and target match?"}
    Q -->|Yes| E["Apply the operation and read it back"]
    Q -->|No| F["Correct the binding or session"]
    F --> P
```

[Diagram source](../diagrams/identity-convergence.mmd)

## Choose a method for each operation

The same task can use several methods without changing its project. In the [preview workflow](07-worked-example.md#investigate-a-regression-and-verify-a-preview), the issue comes from Linear through MCP, the fix lives in a project checkout and the deployment belongs to a Vercel team. A working GitHub login says little about access to the other two.

Start with the service’s connected MCP tool when it supports the operation. If that tool is unavailable or lacks the operation, use an API, CLI or authenticated browser. For a desktop action, check the paired device and current observation. Carry the account, resource and audience through any change of method.

[Inspect the example routes locally](07-worked-example.md#inspect-the-routes-locally) to see which actions the registry declares for two teams using the same provider.

## Inspect a route

The [route registry](../workspace/registry/integration_routes.json) describes account bindings, operations and supported methods. [Project topology](../workspace/registry/project_topology.json) identifies the project. Put installation-specific values in the private operator configuration.

Suppose an operator binds `identifiers.accounts.company_alpha_operator_google` to `operator@company-alpha.example`. From that installed workspace, inspect the route for a mailbox search.

```sh
export OPENCLAW_OPERATOR_CONFIG="$PWD/operator.json"
python3 -B scripts/resolve_capability.py \
  --system gmail --intent read_search --required-operation gmail-search \
  --account operator@company-alpha.example --portfolio company-alpha --compact
```

The example assumes a populated installation. A fresh workspace has no such login. Inspect the returned route, selected account, operation, constraints and probe evidence. Omit `--compact` for the full candidate list. The [resolver](../workspace/scripts/resolve_capability.py) selects a route. The selected tool carries out the operation.

An exact account takes precedence over a broad portfolio label. A specified workspace, network or principal must still match. Derive these values from trusted project and session metadata. A keyword in a document cannot select an account by itself.

## Keep one target through a handoff

The optional [account selection tool](../workspace/integrations/account-target/index.mjs) runs the same resolver as the CLI. Keep the package under `workspace/integrations/account-target` alongside that workspace’s scripts and registries. Add its absolute directory to `plugins.load.paths` and map each eligible agent ID to one portfolio in `plugins.entries.account-target.config.portfolios`, for example `{"alpha":"company-alpha"}`. The gateway process needs the private operator configuration and Python at `/usr/bin/python3`. Only configured agents in an owner session receive the tool. Test it in a fresh session after loading it.

For a mailbox search, call `resolve_capability` with `{"system":"gmail","intent":"search","operation":"gmail-search"}`. Check the selected account and resource against the provider. Supply a service-reported identity as `observedAccount` when available. When JavaScript `exec` returns JSON text, parse that string directly. The server name, when present, is `result.server`. The reusable account and destination are in `result.target`. The provider checks access and performs the operation.

The lookup is optional. If the native method is missing and a registered browser route is available, `verify_browser_account` returns the target and suggested browser profile. Reuse the intended session and verify the account in the service. If the helper itself is unavailable, use the known target with a working interface. Include `device` only for work tied to a particular machine.

When multiple accounts match, use the task context to resolve `selectorHint`. A scoped read across accounts can return `accounts`. Keep each source’s identity with its results and select the specific account for any write.

Carry the verified `target` in the task brief. If you need another lookup, pass it as `previous`. For example, a switch from CLI to browser can change `target.route` while keeping the same account, workspace and deployment. When the owner corrects the destination or account, replace the old target in the brief and verify the correction. Retry definite failures directly. For a write with an unknown result, supply `outcome: "unknown"` and read the destination before deciding whether to retry. Completed and cancelled effects stop here. Keep credentials out of these fields.

In Codex Code Mode, a text-only tool failure can return an object with `isError: true`. Check that flag before parsing the result. A tool can return useful text explaining why a service is unavailable. Confirm the requested outcome in the service before reporting success.

## Add or repair an integration

1. **Identify the service boundary.** Record the actual login, stable provider ID, organization or tenant and target resource. The billing address and the author of a Git commit can differ from the login.
2. **Bind the narrowest meaningful operation.** A mailbox search, message draft and send have distinct effects. Match the operation spelling in the registry. Keep credentials behind the configured resolver.
3. **Inspect the native interface.** Discover the connected MCP server's tools and schemas under that identity. Check which actions can reach the selected workspace. Where a direct API, CLI or paired application supplies a missing operation, record the supported method on the same route.
4. **Verify the effect.** Read back an exact object. For write support, use an authorized test object, change it, read it back and clean it up. Capture the provider ID and cleanup result. A tool listing proves discovery only.
5. **Test recovery.** Reopen the session and confirm the identity after refresh. Check behavior when a grant is stale, a selected account is missing or a provider requires a new login.

The [binding contract](../workspace/scripts/ROUTING.md) describes placeholders and probe ownership. Use [the registry validator](../workspace/scripts/capability_registry_contract.py) and [resolver tests](../workspace/tests/test_resolve_capability.py) when changing selection rules.

## Diagnose common failures

| Observation | Next check |
| --- | --- |
| Login works, target is missing | Check tenant membership, project or file permissions and the selected account. |
| A probe is old | Refresh the relevant evidence. `--run-exact-probe` invokes a supported registered read-only probe. |
| One route is unavailable | Look for a supported method that preserves the same identity, audience and operation. |
| Search returns no results | Inspect coverage dates, pagination, aliases and exclusions. Open the source record when a search index may omit it. |
| A write timed out | Look up the object or provider operation ID before a retry. |
| The document appears in search | Open the original, including relevant attachments or child pages. Report any inaccessible content. |

For personal data, distinguish a provider account number from a connector ID or local database key. A masked source supplies only the visible characters. Check the authoritative source before calling the full value unavailable.

## Test account isolation

Use two accounts with similar project names. Confirm that a fresh conversation selects the right one, a worker keeps the same scope and a resumed task retains its destination. An explicitly targeted account check must identify the account that answered. A successful fallback on another account cannot verify the original login.

[End-to-end workflows](07-worked-example.md) · [Trust model](16-security-and-trust-model.md)
