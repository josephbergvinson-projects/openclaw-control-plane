// Read-only adapter. The existing resolver owns account selection and operation policy.
import { execFile } from "node:child_process";
import { dirname, resolve } from "node:path";

const id = "account-target";
const field = { type: "string", minLength: 1, maxLength: 256 };
const coordinates = {
  account: field,
  workspace: field,
  network: field,
  device: { ...field, description: "Only for work that depends on a particular device" },
  destination: field,
};
const binding = { portfolio: field, route: field, principal: field, ...coordinates };
const parameters = {
  type: "object",
  additionalProperties: false,
  required: ["system", "intent", "operation"],
  properties: {
    system: field,
    intent: { type: "string", enum: ["read", "search", "write"] },
    operation: { ...field, description: "Registered operation, for example issue-read" },
    ...coordinates,
    observedAccount: { ...field, description: "Actor returned by the service, never a credential" },
    previous: {
      type: "object",
      additionalProperties: false,
      properties: binding,
      required: ["portfolio", "route", "principal", "account"],
      description: "Current target from the task brief. Discard after an explicit correction.",
    },
    outcome: {
      type: "string",
      enum: ["unknown", "completed", "cancelled"],
      description: "Outcome of the same effect on a previous attempt, if any",
    },
  },
};

function lookup(resolver, portfolio, input, signal) {
  const prior = input.previous;
  const options = {
    portfolio,
    system: input.system,
    intent: input.intent,
    "required-operation": input.operation,
    "api-probe-account": input.observedAccount,
    account: input.account ?? prior?.account,
    workspace: input.workspace ?? prior?.workspace,
    network: input.network ?? prior?.network,
  };
  const flags = Object.entries(options)
    .filter(([, v]) => v)
    .map(([k, v]) => `--${k}=${v}`);
  const env = { PATH: "/usr/bin:/bin", LANG: "en_US.UTF-8" };
  if (process.env.OPENCLAW_OPERATOR_CONFIG)
    env.OPENCLAW_OPERATOR_CONFIG = process.env.OPENCLAW_OPERATOR_CONFIG;
  return new Promise((resolve, reject) => {
    execFile(
      "/usr/bin/python3",
      ["-ESBs", resolver, "--compact", ...flags],
      { env, signal, cwd: "/", timeout: 8000, maxBuffer: 1024 * 1024 },
      (error, stdout) => {
        // The resolver returns a structured decision for missing (2) and blocked (3) routes.
        if (!error || error.code === 2 || error.code === 3) {
          try {
            resolve(JSON.parse(stdout));
            return;
          } catch {
            /* fail closed */
          }
        }
        reject(new Error("Route lookup unavailable. Check the local registry and resolver."));
      },
    );
  });
}

function selection(portfolio, input, result) {
  const { preferred_lane: lane, execution_guard: guard, route_binding: required } = result;
  const decision = { decision: guard.decision, blocker: guard.blocker_code };
  if (!lane || !required.route_binding_complete) {
    if (guard.allowed && result.portfolio_read_set?.applies) {
      return { ...decision, accounts: result.portfolio_read_set.account_bindings.map((b) => b.required_account) };
    }
    const hint = result.route_selection?.ambiguity_question;
    return hint ? { ...decision, selectorHint: hint } : decision;
  }
  if (!lane.portfolio_ids?.includes(portfolio)) return { decision: "select_portfolio_route" };
  const gate = result.browser_fallback_gate;
  const browser = guard.decision === "use_account_bound_browser" && gate?.eligible === true;
  // The provider can rule out a mismatched actor even when the native method is unavailable.
  const provider = result.route_guard;
  if (
    browser && provider &&
    provider.decision !== guard.decision &&
    provider.decision !== "use_runtime_authenticated_browser_evidence_lane"
  ) {
    return { decision: provider.decision, blocker: provider.blocker_code };
  }
  if (!browser && (decision.blocker || guard.allowed !== true)) {
    return { ...decision, alternatives: result.operation_contract.native_supported_operations };
  }
  const prior = input.previous;
  const target = {
    portfolio,
    route: lane.route_id,
    principal: required.required_principal,
    account: required.required_account,
    device: input.device ?? prior?.device,
    destination: input.destination ?? prior?.destination,
  };
  for (const name of ["workspace", "network"]) {
    const ids = lane[name + "_ids"] ?? [];
    // Older registries also accept the method's route ID as a workspace selector.
    const options = name === "workspace" && ids.length > 1 ? ids.filter((id) => id !== lane.route_id) : ids;
    const value = result[name] || (options.length === 1 ? options[0] : undefined);
    if (!value && options.length > 1) return { decision: "select_" + name, options };
    if (value) target[name] = value;
  }
  // The transport can change while the account and destination stay the same.
  if (prior && Object.keys(binding).some((key) => key !== "route" && prior[key] !== target[key])) {
    return { decision: "reconcile_changed_target" };
  }
  if (browser) {
    return {
      decision: "verify_browser_account",
      target,
      operation: result.required_operation,
      method: "browser",
      profile: gate.preferred_browser_profile,
      transport: gate.preferred_browser_transport,
    };
  }
  return {
    ...decision,
    target,
    operation: result.required_operation,
    method: lane.native_lane_kind ?? lane.exclusive_interface,
    server: result.mcp_server,
  };
}

export default {
  id,
  register(api) {
    // api.source identifies the registered plugin. The loaded module can be a temporary copy.
    const resolver = resolve(dirname(api.source), "../../scripts/resolve_capability.py");
    api.registerTool(
      {
        contextVersion: 2,
        create(ctx) {
          const portfolio = api.pluginConfig?.portfolios?.[ctx.agentId];
          if (!portfolio || ctx.senderIsOwner !== true || !ctx.assertInvocationCurrent) return null;
          return {
            name: "resolve_capability",
            label: "Resolve service target",
            parameters,
            description:
              "Look up a service target when needed. In JavaScript exec, parse JSON text. The result has top-level decision, target, method and optional server or profile. Reuse target as previous. Resolve choices from context. Verify the live account and resource before acting.",
            async execute(_id, input, signal) {
              ctx.assertInvocationCurrent();
              const result =
                input.outcome === "cancelled" || input.outcome === "completed"
                  ? { decision: "stop", reason: input.outcome }
                  : input.outcome === "unknown" && input.intent === "write"
                    ? { decision: "read_destination_before_retry" }
                    : selection(portfolio, input, await lookup(resolver, portfolio, input, signal));
              signal?.throwIfAborted();
              ctx.assertInvocationCurrent();
              return { content: [{ type: "text", text: JSON.stringify(result) }], details: result };
            },
          };
        },
      },
      { name: "resolve_capability" },
    );
  },
};
