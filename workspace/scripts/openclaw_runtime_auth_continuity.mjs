// Read-only native state transactions for the public activation verifier.
import { createHash } from "node:crypto";
import { lstatSync, realpathSync } from "node:fs";
import path from "node:path";
import { DatabaseSync } from "node:sqlite";
import { pathToFileURL } from "node:url";

function requireFact(condition) {
  if (!condition) throw new Error("OAuth continuity evidence unavailable");
}

function isRecord(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

export function digest(value) {
  function sortKeys(item) {
    if (Array.isArray(item)) return item.map(sortKeys);
    if (!isRecord(item)) return item;
    return Object.fromEntries(Object.keys(item).sort().map((key) => [key, sortKeys(item[key])]));
  }
  return createHash("sha256").update(JSON.stringify(sortKeys(value))).digest("hex");
}

function fileIdentity(file) {
  const stat = lstatSync(file, { throwIfNoEntry: false, bigint: true });
  if (!stat) return undefined;
  requireFact(stat.isFile());
  return { inode: stat.ino, device: stat.dev, mtime: stat.mtimeNs, size: stat.size };
}

export function readTransaction(file, read) {
  requireFact(realpathSync(file) === file);
  const original = fileIdentity(file);
  const wal = fileIdentity(file + "-wal");
  const hasWal = !!wal?.size;
  requireFact(!fileIdentity(file + "-journal")?.size && (!hasWal || fileIdentity(file + "-shm")));
  const uri = pathToFileURL(file);
  uri.searchParams.set("mode", "ro");
  // An immutable connection ignores committed WAL frames. The sandbox forbids creating sidecars.
  if (!hasWal) uri.searchParams.set("immutable", "1");
  const db = new DatabaseSync(uri.href, { readOnly: true });
  try {
    db.exec("PRAGMA query_only=ON; BEGIN");
    const result = read(db);
    const after = fileIdentity(file);
    requireFact(after && after.inode === original.inode && after.device === original.device);
    if (!hasWal) {
      requireFact(!fileIdentity(file + "-wal")?.size && !fileIdentity(file + "-journal")?.size &&
        after.mtime === original.mtime && after.size === original.size);
    }
    return result;
  } finally {
    db.close();
  }
}

function cell(db, query, ...parameters) {
  const rows = db.prepare(query).all(...parameters);
  if (!rows.length) return undefined;
  requireFact(rows.length === 1 && typeof rows[0].value === "string");
  const data = JSON.parse(rows[0].value);
  requireFact(isRecord(data));
  return data;
}

function requireUsableProfile(classify, id, credential) {
  requireFact(credential?.type === "oauth" && credential.provider?.trim().toLowerCase() === "openai");
  const result = classify({
    store: {version: 1, profiles: {[id]: credential}}, provider: "openai", profileId: id,
    authAliasLookupParams: {metadataSnapshot: {plugins: []}},
  });
  requireFact(result.eligible === true && result.reasonCode === "ok");
  requireFact(![credential.access, credential.refresh].some((value) =>
    typeof value === "string" && value.trim().startsWith("openclaw-oauth-refresh-fence:")));
}

export function verifyAuthOrder(stateDir, expectedOrderSha256, classify, expectedCount, expectedAgentSchema) {
  return readTransaction(path.join(stateDir, "state", "openclaw.sqlite"), (state) =>
    readTransaction(path.join(stateDir, "agents", "main", "agent", "openclaw-agent.sqlite"), (agent) => {
      requireFact(agent.prepare("PRAGMA user_version").get().user_version === expectedAgentSchema);
      const getShared = (key) => cell(state, "SELECT value_json AS value FROM config_machine_state WHERE state_key=?", key);
      const owner = getShared("auth.sharedStore");
      requireFact(owner === undefined || (Object.keys(owner).length === 1 &&
        ["legacy-main", "state-db"].includes(owner.location)));
      const ownership = owner?.location ?? "legacy-main";
      const localState = cell(agent, "SELECT state_json AS value FROM auth_profile_state WHERE state_key='primary'");
      const localStore = cell(agent, "SELECT store_json AS value FROM auth_profile_store WHERE store_key='primary'");
      const stateRecord = ownership === "legacy-main" ? localState : getShared("authProfiles.state");
      const store = ownership === "legacy-main" ? localStore : getShared("authProfiles.store");
      const order = stateRecord?.order?.openai;
      requireFact(Array.isArray(order) && order.length === expectedCount && new Set(order).size === expectedCount &&
        order.every((id) => typeof id === "string" && id) && digest(order) === expectedOrderSha256);
      requireFact(isRecord(store?.profiles));
      for (const id of order) {
        requireUsableProfile(classify, id, store.profiles[id]);
      }
      return {count: order.length, sha256: digest(order)};
    }));
}
