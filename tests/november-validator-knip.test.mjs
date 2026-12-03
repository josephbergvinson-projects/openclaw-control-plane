import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import test from "node:test";
import { compileValidatorDeclaration } from "../scripts/november-validator-knip.mjs";

const declaredPath = "src/plugins/computer-use-validators.generated.d.ts";
const declaration = `export function validateDiagnostic(
  value: unknown,
): value is import("./computer-use-schemas.js").Diagnostic;
export function validateSibling(value: unknown): boolean;
`;
const expectedImport = 'import type { Diagnostic } from "./computer-use-schemas.js";';

test("projects only generated function predicates and retains unrelated declaration text", () => {
  const comment = `/*\n${declaration}*/\n`;
  const unrelated = 'export type Other = import("./computer-use-schemas.js").Other;\n';
  const source = comment + declaration + unrelated;
  const expected = expectedImport + "\n" + comment +
    declaration.replace('import("./computer-use-schemas.js").Diagnostic', "Diagnostic") + unrelated;
  assert.equal(compileValidatorDeclaration(source, declaredPath), expected);
  assert.equal(compileValidatorDeclaration(source, declaredPath.replaceAll("/", "\\")), expected);
  assert.equal(compileValidatorDeclaration(expected, declaredPath), expected);
  assert.equal(compileValidatorDeclaration(source, "src/plugins/other.generated.d.ts"), source);
  assert.equal(compileValidatorDeclaration(comment + unrelated, declaredPath), comment + unrelated);
});

function runKnip(cwd, args) {
  const cli = process.env.NOVEMBER_KNIP_CLI;
  const command = cli ? process.execPath : "npm";
  const prefix = cli ? [cli] : ["exec", "--yes", "--package=knip@6.40.0", "--", "knip"];
  const result = spawnSync(command, [...prefix, ...args], { cwd, encoding: "utf8", timeout: 120_000 });
  if (result.error) throw result.error;
  assert.equal(result.signal, null, result.stderr);
  return result;
}

test("the native Knip gate retains both the declaration and validator-caller controls", () => {
  const root = mkdtempSync(path.join(tmpdir(), "november-validator-audit-"));
  try {
    const version = runKnip(root, ["--version"]);
    assert.equal(version.status, 0, version.stderr);
    assert.equal(version.stdout.trim(), "6.40.0");
    const put = (name, content) => writeFileSync(path.join(root, name), content);
    mkdirSync(path.join(root, "src/plugins"), { recursive: true });
    put("package.json", JSON.stringify({ name: "validator-fixture", type: "module" }));
    put("tsconfig.json", JSON.stringify({ compilerOptions: { module: "NodeNext" }, include: ["src"] }));
    put("src/plugins/computer-use-schemas.ts", `export const version = 1;
export type Diagnostic = { ok: true };
export type UnusedDiagnostic = { never: true };
`);
    put("src/plugins/computer-use-validators.generated.js", `export function validateDiagnostic(value) { return value?.ok === true; }
export function validateSibling(value) { return typeof value === "string"; }
`);
    const helper = new URL("../scripts/november-validator-knip.mjs", import.meta.url).href;
    const useSibling = `import { version } from "./plugins/computer-use-schemas.js";
import { validateSibling } from "./plugins/computer-use-validators.generated.js";
export const ok = validateSibling(version);
`;
    const useDiagnostic = `import { validateDiagnostic } from "./plugins/computer-use-validators.generated.js";
export function inspect(value: unknown) { return validateDiagnostic(value) ? value : undefined; }
`;
    const cases = [
      { name: "unprojected inline predicate", projection: false, caller: true, edge: true, types: ["Diagnostic", "UnusedDiagnostic"], exports: [] },
      { name: "both edges present", projection: true, caller: true, edge: true, types: ["UnusedDiagnostic"], exports: [] },
      { name: "missing declared type predicate", projection: true, caller: true, edge: false, types: ["Diagnostic", "UnusedDiagnostic"], exports: [] },
      { name: "missing validator caller", projection: true, caller: false, edge: true, types: ["UnusedDiagnostic"], exports: ["validateDiagnostic"] },
    ];
    for (const arm of cases) {
      const source = arm.edge ? declaration : declaration.replace('value is import("./computer-use-schemas.js").Diagnostic', "boolean");
      put(declaredPath, source);
      put("src/main.ts", useSibling + (arm.caller ? useDiagnostic : ""));
      put("knip.mjs", `import { compileValidatorDeclaration } from ${JSON.stringify(helper)};
export default { entry: ["src/main.ts!"], project: ["src/**/*.{js,ts}!"],
  compilers: ${arm.projection ? "{ ts: compileValidatorDeclaration }" : "{}"} };
`);
      const run = runKnip(root, ["--config", "knip.mjs", "--production", "--include", "exports,types",
        "--no-progress", "--no-config-hints", "--reporter", "json"]);
      assert.equal(run.status, 1, `${arm.name}: ${run.stderr}`);
      const { issues } = JSON.parse(run.stdout);
      for (const field of ["types", "exports"]) {
        const names = issues.flatMap(issue => issue[field].map(item => item.name)).sort();
        assert.deepEqual(names, arm[field], arm.name);
      }
      assert.equal(readFileSync(path.join(root, declaredPath), "utf8"), source);
    }
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
