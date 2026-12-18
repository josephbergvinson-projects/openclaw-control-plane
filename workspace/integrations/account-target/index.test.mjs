import assert from "node:assert/strict";
import { copyFile, mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { pathToFileURL } from "node:url";

test("a selected target survives handoff, but the active account and outcome still matter", async (t) => {
  // Gateway loads a captured copy. The workspace resolver stays in the registered tree.
  const stage = await mkdtemp(join(tmpdir(), "account-target-"));
  t.after(() => rm(stage, { recursive: true, force: true }));
  const source = join(import.meta.dirname, "index.mjs");
  const entry = join(stage, "index.mjs");
  await copyFile(source, entry);
  const { default: plugin } = await import(pathToFileURL(entry));
  let factory;
  plugin.register({
    source,
    pluginConfig: { portfolios: { main: "personal", team: "company-alpha" } },
    registerTool(value) {
      factory = value;
    },
  });
  let active = true;
  const ctx = {
    agentId: "main",
    senderIsOwner: true,
    assertInvocationCurrent() {
      assert.ok(active);
    },
  };
  assert.equal(factory.create({ ...ctx, senderIsOwner: false }), null);
  assert.equal(factory.create({ ...ctx, agentId: "other" }), null);

  const run = async (args, actor = ctx) => {
    const t = factory.create(actor);
    const result = await t.execute("lookup", args);
    return JSON.parse(result.content[0].text);
  };
  const read = { system: "google-workspace", intent: "read", operation: "calendar-read" };
  const miss = await run({ ...read, operation: "unregistered-read" });
  assert.equal(miss.decision, "require_registered_operation");
  assert.equal(miss.target, undefined);
  assert.ok(miss.alternatives.includes(read.operation));

  const { target } = await run({ ...read, destination: "calendar-a", device: "desktop" });
  assert.ok(target.account && target.principal && target.route);
  const repeat = { ...read, previous: target };
  assert.deepEqual((await run(repeat)).target, target);
  const alternate = { ...repeat, system: "google-calendar", operation: "event-list" };
  const moved = await run(alternate);
  assert.deepEqual(moved.target, { ...target, route: "google-calendar-personal-gog" });
  assert.deepEqual((await run({ ...read, previous: moved.target })).target, target);
  assert.equal((await run({ ...alternate, destination: "calendar-b" })).target, undefined);
  assert.equal((await run({ ...alternate, observedAccount: "different@example.invalid" })).target, undefined);
  assert.equal((await run({ ...repeat, device: "other" })).decision, "reconcile_changed_target");
  assert.equal(
    (await run({ ...repeat, destination: "calendar-b" })).decision,
    "reconcile_changed_target",
  );
  const mismatch = await run({ ...repeat, observedAccount: "different@example.invalid" });
  assert.equal(mismatch.blocker, "blocked_native_account_mismatch");
  assert.equal(mismatch.target, undefined);
  assert.equal((await run({ ...read, system: "no-such-system" })).target, undefined);

  const runUI = (args) => run(args, { ...ctx, agentId: "team" });
  const ui = { system: "vercel", operation: "team-read", intent: "read", destination: "panel" };
  const assisted = await runUI(ui);
  assert.equal(assisted.method, "browser");
  assert.ok(assisted.profile && assisted.target.account && assisted.target.principal);
  assert.equal(assisted.target.destination, ui.destination);
  assert.equal(assisted.server, undefined);
  assert.equal(assisted.decision, "verify_browser_account");
  const handoff = { ...ui, previous: assisted.target };
  assert.deepEqual((await runUI(handoff)).target, assisted.target);
  assert.equal((await runUI({ ...handoff, observedAccount: "different@example.invalid" })).target, undefined);
  assert.equal((await runUI({ ...handoff, destination: "other" })).target, undefined);

  const examples = { system: "google-search-console", operation: "page-indexing-example-urls", intent: "read" };
  const page = await run(examples);
  assert.equal(page.method, "browser");
  assert.ok(page.target.account);
  const retry = { ...examples, previous: page.target };
  assert.deepEqual((await run(retry)).target, page.target);
  assert.equal((await run({ ...retry, observedAccount: "different@example.invalid" })).target, undefined);

  const write = { ...repeat, intent: "write", operation: "calendar-write" };
  assert.equal(
    (await run({ ...write, outcome: "unknown" })).decision,
    "read_destination_before_retry",
  );
  for (const outcome of ["completed", "cancelled"])
    assert.equal((await run({ ...write, outcome })).decision, "stop");
  active = false;
  await assert.rejects(run(repeat), assert.AssertionError);
});
