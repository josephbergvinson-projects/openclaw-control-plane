// Value-free activation observation across the embedded and local socket credential stores.
import { createHash } from "node:crypto";
import { lstatSync } from "node:fs";
import path from "node:path";
import { isDeepStrictEqual } from "node:util";
import { digest, verifyAuthOrder, readTransaction } from "./openclaw_runtime_auth_continuity.mjs";

const hash = (value) => createHash("sha256").update(value).digest("hex");
function requireFact(ok) {
  if (!ok) throw new Error("Persistent approvals observation disagrees with its native owner");
}
function compare(left, right) {
  return left < right ? -1 : left > right ? 1 : 0;
}
function orderedEntries(value, projection) {
  return (value ?? []).map(projection).sort((a, b) => compare(canonical(a), canonical(b)));
}
function canonical(value) {
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  if (Array.isArray(value)) return "[" + value.map(canonical).join(",") + "]";
  return (
    "{" +
    Object.keys(value)
      .sort()
      .map((k) => JSON.stringify(k) + ":" + canonical(value[k]))
      .join(",") +
    "}"
  );
}
function policy(value = {}) {
  return {
    security: value.security ?? null,
    ask: value.ask ?? null,
    askFallback: value.askFallback ?? null,
    autoAllowSkills: value.autoAllowSkills ?? null,
  };
}
// These are R96's hashed policy fields. A migrated policy must reproduce the predecessor's digest.
function semanticPolicy(file) {
  return {
    version: file.version,
    defaults: policy(file.defaults),
    agents: Object.entries(file.agents ?? {})
      .sort(([left], [right]) => compare(left, right))
      .map(([agentId, agent]) => ({
        agentId,
        policy: policy(agent),
        allowlist: orderedEntries(agent.allowlist, (e) => ({
          pattern: e.pattern,
          argPattern: e.argPattern ?? null,
          source: e.source ?? null,
        })),
        ...(agent.mcpTools?.length
          ? {
              mcpTools: orderedEntries(agent.mcpTools, (e) => ({
                server: e.server,
                tool: e.tool,
                source: e.source,
              })),
            }
          : {}),
      })),
  };
}

function readLocalSocket(db, expected) {
  requireFact(db.prepare("PRAGMA user_version").get().user_version === 1);
  const rows = db
    .prepare(
      "SELECT socket_key, socket_path = ? AS path_ok, length(trim(socket_token)) > 0 AS has_token FROM native_exec_socket_credentials LIMIT 2",
    )
    .all(expected);
  return (
    rows.length === 1 &&
    rows[0].socket_key === "current" &&
    rows[0].path_ok === 1 &&
    rows[0].has_token === 1
  );
}

export async function inspectStableApprovals({
  sdk,
  classify,
  stateDir,
  legacyPath,
  expectedCount,
  expectedOrder,
  schemaVersions,
}) {
  const snapshot = await sdk.readExecApprovalsSnapshotAsync();
  requireFact(
    snapshot.exists === true &&
      typeof snapshot.raw === "string" &&
      hash(snapshot.raw) === snapshot.hash,
  );
  const file = snapshot.file;
  // A malformed authored row can produce a synthetic fail-closed policy. Never certify that fallback.
  requireFact(
    isDeepStrictEqual(file, JSON.parse(snapshot.raw)) &&
      file?.version === 1 &&
      file.socket?.path === undefined &&
      file.socket?.token === undefined,
  );
  const normalized = sdk.resolveExecApprovalsFromFile({ file }).file;
  const defaults = policy(normalized.defaults);
  const agents = Object.values(normalized.agents ?? {});
  const expected = {
    config_key: "current",
    socket_path: null,
    has_socket_token: 0,
    default_security: defaults.security,
    default_ask: defaults.ask,
    default_ask_fallback: defaults.askFallback,
    auto_allow_skills: defaults.autoAllowSkills === null ? null : Number(defaults.autoAllowSkills),
    agent_count: agents.length,
    allowlist_count: agents.reduce((n, a) => n + (a.allowlist?.length ?? 0), 0),
  };
  const stateFile = path.join(stateDir, "state", "openclaw.sqlite");
  const absent = (filePath) => lstatSync(filePath, { throwIfNoEntry: false }) === undefined;
  const legacySourceAbsent = absent(legacyPath);
  const doctorClaimAbsent = absent(legacyPath + ".doctor-importing");
  return readTransaction(stateFile, (db) => {
    requireFact(db.prepare("PRAGMA user_version").get().user_version === schemaVersions.state);
    const rows = db.prepare("SELECT * FROM exec_approvals_config LIMIT 2").all();
    requireFact(
      rows.length === 1 &&
        rows[0].raw_json === snapshot.raw &&
        Number.isSafeInteger(rows[0].updated_at_ms) &&
        rows[0].updated_at_ms >= 0,
    );
    const row = rows[0];
    requireFact(Object.entries(expected).every(([key, value]) => row[key] === value));
    const socket = readTransaction(path.join(stateDir, "client", "credentials.sqlite"), (c) =>
      readLocalSocket(c, path.join(path.dirname(legacyPath), "exec-approvals.sock")),
    );
    const order = verifyAuthOrder(stateDir, expectedOrder, classify, expectedCount, schemaVersions.agent);
    return {
      schemaVersion: 2,
      databasePresent: true,
      rowPresent: true,
      rowCount: rows.length,
      currentKeyOnly: true,
      legacySourceAbsent: legacySourceAbsent && absent(legacyPath),
      doctorClaimAbsent,
      schemaValid: true,
      projectionsValid: true,
      expectedSocketPathMatched: socket,
      tokenPresent: socket,
      agentCount: expected.agent_count,
      allowlistCount: expected.allowlist_count,
      semanticSha256: digest(semanticPolicy(file)),
      rawCasSha256: snapshot.hash,
      authProfileStateReadable: true,
      authProfileStoreReadable: true,
      openAIProfileOrderCount: order.count,
      openAIProfileOrderSha256: order.sha256, openAIProfileOrderCredentialsUsable: true};
  });
}

/** Compare opaque, durable access during the stopped Doctor window. No credential leaves this process. */
export function inspectMigrationAccess(stateDir) {
  const shared = path.join(stateDir, "state", "openclaw.sqlite");
  const main = path.join(stateDir, "agents", "main", "agent", "openclaw-agent.sqlite");
  return readTransaction(shared, (state) =>
    readTransaction(main, (agent) => {
      const sharedCell = (key) =>
        state.prepare("SELECT value_json FROM config_machine_state WHERE state_key=?").get(key)
          ?.value_json;
      const ownership = JSON.parse(
        sharedCell("auth.sharedStore") ?? '{"location":"legacy-main"}',
      ).location;
      requireFact(ownership === "legacy-main" || ownership === "state-db");
      const localStore = agent
        .prepare("SELECT store_json FROM auth_profile_store WHERE store_key='primary'")
        .get()?.store_json;
      const localState = agent
        .prepare("SELECT state_json FROM auth_profile_state WHERE state_key='primary'")
        .get()?.state_json;
      const sharedStore = sharedCell("authProfiles.store"),
        sharedState = sharedCell("authProfiles.state");
      const ownerStore = ownership === "state-db" ? sharedStore : localStore;
      const ownerState = ownership === "state-db" ? sharedState : localState;
      requireFact(ownerStore && ownerState);
      function profiles(raw) {
        if (raw === undefined) return null;
        const value = JSON.parse(raw).profiles;
        requireFact(value && typeof value === "object" && !Array.isArray(value));
        return value;
      }
      function order(raw, optional = false) {
        if (raw === undefined) return null;
        const value = JSON.parse(raw).order?.openai;
        if (optional && value === undefined) return null;
        requireFact(Array.isArray(value) && value.every((id) => typeof id === "string"));
        return value;
      }
      const rows = state
        .prepare("SELECT config_key, raw_json FROM exec_approvals_config LIMIT 2")
        .all();
      requireFact(rows.length === 1 && rows[0].config_key === "current");
      const socket = JSON.parse(rows[0].raw_json).socket;
      const socketToken =
        socket?.token ??
        readTransaction(path.join(stateDir, "client", "credentials.sqlite"), (db) => {
          const rows = db
            .prepare("SELECT socket_key, socket_token FROM native_exec_socket_credentials LIMIT 2")
            .all();
          requireFact(rows.length === 1 && rows[0].socket_key === "current");
          return rows[0].socket_token;
        });
      requireFact(typeof socketToken === "string" && !!socketToken.trim());
      return digest({
        socketToken,
        ownership,
        profiles: profiles(ownerStore),
        localProfiles: profiles(localStore),
        order: order(ownerState),
        localOrder: order(localState, true),
      });
    }),
  );
}
