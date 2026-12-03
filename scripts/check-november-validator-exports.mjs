import { readFile, writeFile } from "node:fs/promises";
import { spawnSync } from "node:child_process";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

// Run the frozen checkout's own production, full-tree and script export scans.
// Knip reads its TypeScript compiler from the production config. Its full-tree
// config inherits the same compiler. Only the analysis input is projected.
const config = resolve("config/knip.config.ts");
const original = await readFile(config, "utf8");
const anchor = "  compilers: {\n";
if (original.split(anchor).length !== 2) {
  throw new Error("The runtime Knip configuration has an unexpected compiler declaration");
}
const compiler = fileURLToPath(new URL("./november-validator-knip.mjs", import.meta.url));
const configured =
  `import { compileValidatorDeclaration } from ${JSON.stringify(compiler)};\n` +
  original.replace(anchor, anchor + "    ts: compileValidatorDeclaration,\n");

let result;
try {
  await writeFile(config, configured);
  result = spawnSync(process.execPath, ["--import", "tsx", "scripts/check-deadcode-exports.mts"], {
    stdio: "inherit",
  });
} finally {
  await writeFile(config, original);
}
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
