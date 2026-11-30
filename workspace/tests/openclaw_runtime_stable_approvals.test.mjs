import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { DatabaseSync } from "node:sqlite";
import { digest } from "../scripts/openclaw_runtime_auth_continuity.mjs";
import {
  inspectMigrationAccess,
  inspectStableApprovals,
} from "../scripts/openclaw_runtime_stable_approvals.mjs";

function database(file, work) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const db = new DatabaseSync(file);
  try {
    return work(db);
  } finally {
    db.close();
  }
}

function fixture(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), "approval-observation-")));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const state = path.join(root, "state/openclaw.sqlite");
  const agent = path.join(root, "agents/main/agent/openclaw-agent.sqlite");
  const client = path.join(root, "client/credentials.sqlite");
  const file = {
    version: 1,
    defaults: { security: "full", ask: "off" },
    agents: { main: { allowlist: [{ pattern: "/usr/bin/true" }] } },
  };
  const raw = JSON.stringify(file);
  const order = ["openai:fixture"];
  const store = {
    profiles: {
      [order[0]]: {
        type: "oauth",
        provider: "openai",
        access: "synthetic-fixture",
        refresh: "fixture-only",
      },
    },
  };
  database(state, (db) => {
    db.exec(`PRAGMA user_version=40;
      CREATE TABLE config_machine_state(state_key TEXT PRIMARY KEY,value_json TEXT);
      CREATE TABLE exec_approvals_config(config_key TEXT PRIMARY KEY, raw_json TEXT, socket_path TEXT,
        has_socket_token INTEGER, default_security TEXT, default_ask TEXT, default_ask_fallback TEXT,
        auto_allow_skills INTEGER, agent_count INTEGER, allowlist_count INTEGER, updated_at_ms INTEGER);`);
    db.prepare(
      "INSERT INTO exec_approvals_config VALUES ('current',?,NULL,0,'full','off',NULL,NULL,1,1,40)",
    ).run(raw);
    const insert = db.prepare("INSERT INTO config_machine_state VALUES (?,?)");
    insert.run("auth.sharedStore", JSON.stringify({ location: "state-db" }));
    insert.run("authProfiles.store", JSON.stringify(store));
    insert.run("authProfiles.state", JSON.stringify({ order: { openai: order } }));
  });
  database(agent, (db) => {
    db.exec(`PRAGMA user_version=42;
      CREATE TABLE auth_profile_state(state_key TEXT PRIMARY KEY,state_json TEXT);
      CREATE TABLE auth_profile_store(store_key TEXT PRIMARY KEY,store_json TEXT);`);
    db.prepare("INSERT INTO auth_profile_state VALUES ('primary',?)").run(
      JSON.stringify({ order: { openai: order } }),
    );
  });
  database(client, (db) => {
    db.exec(
      "PRAGMA user_version=1; CREATE TABLE native_exec_socket_credentials(socket_key TEXT PRIMARY KEY,socket_path TEXT,socket_token TEXT)",
    );
    db.prepare(
      "INSERT INTO native_exec_socket_credentials VALUES ('current',?,'isolated-fixture')",
    ).run(path.join(root, "exec-approvals.sock"));
  });
  const sdk = {
    async readExecApprovalsSnapshotAsync() {
      const { raw_json: raw } = database(state, (db) =>
        db.prepare("SELECT raw_json FROM exec_approvals_config WHERE config_key='current'").get(),
      );
      return {
        exists: true,
        raw,
        hash: createHash("sha256").update(raw).digest("hex"),
        file: JSON.parse(raw),
      };
    },
    resolveExecApprovalsFromFile: ({ file }) => ({ file }),
  };
  const opts = {
    sdk,
    classify: () => ({ eligible: true, reasonCode: "ok" }),
    stateDir: root,
    legacyPath: path.join(root, "exec-approvals.json"),
    expectedCount: 1,
    expectedOrder: digest(order),
    schemaVersions: { state: 40, agent: 42 },
  };
  return { root, state, agent, client, opts };
}

test("stable inspector binds policy, projections, local socket and original account order", async (t) => {
  const { root, state, agent, client, opts } = fixture(t);
  const first = await inspectStableApprovals(opts);
  assert.equal(first.openAIProfileOrderCredentialsUsable, true);
  assert.equal(first.projectionsValid, true);
  assert.equal(first.tokenPresent, true);
  assert.equal(
    first.semanticSha256,
    digest({
      version: 1,
      defaults: { security: "full", ask: "off", askFallback: null, autoAllowSkills: null },
      agents: [
        {
          agentId: "main",
          policy: { security: null, ask: null, askFallback: null, autoAllowSkills: null },
          allowlist: [{ pattern: "/usr/bin/true", argPattern: null, source: null }],
        },
      ],
    }),
  );
  const original = inspectMigrationAccess(root);
  database(client, (db) =>
    db.exec("UPDATE native_exec_socket_credentials SET socket_token='second-synthetic-token'"),
  );
  assert.notEqual(inspectMigrationAccess(root), original);
  database(client, (db) =>
    db.exec("UPDATE native_exec_socket_credentials SET socket_token='isolated-fixture'"),
  );
  database(state, (db) =>
    db.exec(
      `UPDATE config_machine_state SET value_json=json_set(value_json,'$.profiles."openai:fixture".refresh','synthetic-rotation') WHERE state_key='authProfiles.store'`,
    ),
  );
  assert.notEqual(inspectMigrationAccess(root), original);
  assert.equal((await inspectStableApprovals(opts)).openAIProfileOrderCredentialsUsable, true);
  database(state, (db) => db.exec("UPDATE exec_approvals_config SET has_socket_token=1"));
  await assert.rejects(inspectStableApprovals(opts));
  database(state, (db) =>
    db.exec("UPDATE exec_approvals_config SET has_socket_token=0,agent_count=2"),
  );
  await assert.rejects(inspectStableApprovals(opts));
  database(state, (db) => db.exec("UPDATE exec_approvals_config SET agent_count=1"));
  database(agent, (db) => db.exec("PRAGMA user_version=41"));
  await assert.rejects(inspectStableApprovals(opts));
  database(agent, (db) => db.exec("PRAGMA user_version=42"));
  database(client, (db) =>
    db.exec("UPDATE native_exec_socket_credentials SET socket_path='/unrelated'"),
  );
  assert.equal((await inspectStableApprovals(opts)).expectedSocketPathMatched, false);
  database(client, (db) => db.exec("DELETE FROM native_exec_socket_credentials"));
  assert.equal((await inspectStableApprovals(opts)).tokenPresent, false);
  fs.writeFileSync(opts.legacyPath + ".doctor-importing", "");
  assert.equal((await inspectStableApprovals(opts)).doctorClaimAbsent, false);
});

test("stable inspector rejects substituted SDK observations and reordered credentials", async (t) => {
  const { opts } = fixture(t);
  const snapshot = await opts.sdk.readExecApprovalsSnapshotAsync();
  await assert.rejects(
    inspectStableApprovals({
      ...opts,
      sdk: {
        ...opts.sdk,
        readExecApprovalsSnapshotAsync: async () => ({ ...snapshot, file: { version: 1 } }),
      },
    }),
  );
  await assert.rejects(
    inspectStableApprovals({
      ...opts,
      sdk: {
        ...opts.sdk,
        readExecApprovalsSnapshotAsync: async () => ({ ...snapshot, hash: "0".repeat(64) }),
      },
    }),
  );
  await assert.rejects(inspectStableApprovals({ ...opts, expectedOrder: "0".repeat(64) }));
  await assert.rejects(
    inspectStableApprovals({ ...opts, schemaVersions: { state: 39, agent: 42 } }),
  );
});

test("public activation requires every account in the adopter's order to be usable", async (t) => {
  const { opts } = fixture(t);
  await assert.rejects(inspectStableApprovals({
    ...opts, classify: () => ({eligible: false, reasonCode: "expired"}),
  }));
  await assert.rejects(inspectStableApprovals({...opts, expectedCount: 2}));
});

test("a shared-store owner can have no main-local account order", async (t) => {
  const { root, agent, opts } = fixture(t);
  database(agent, db => db.exec("DELETE FROM auth_profile_state"));
  const empty = inspectMigrationAccess(root);
  assert.equal((await inspectStableApprovals(opts)).openAIProfileOrderCredentialsUsable, true);
  database(agent, db => db.prepare("INSERT INTO auth_profile_state VALUES ('primary', ?)").run("{}"));
  assert.equal(inspectMigrationAccess(root), empty);
  assert.equal((await inspectStableApprovals(opts)).openAIProfileOrderSha256, opts.expectedOrder);
});
