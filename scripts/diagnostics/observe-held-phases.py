"""Record only fixture phases, counts and elapsed times from the public receiver."""
from pathlib import Path

def replace_one(source, previous, replacement):
    if source.count(previous) != 1:
        raise ValueError(previous)
    return source.replace(previous, replacement)

test = Path("test/scripts/managed-child-process.darwin.test.ts")
source = test.read_text()
start = source.index('    "retires a managed exit with a held zombie')
end = source.index('  it("requires a later complete', start)
case = source[start:end]
case = replace_one(case, "      const parent = spawn(", """
      const start = Date.now();
      const parent = spawn(""")
case = replace_one(case, "q=ctypes.CDLL", """time.sleep(${Number(process.env.FIXTURE_START_DELAY_MS ?? 0) / 1000})
q=ctypes.CDLL""")
case = replace_one(case, '        fixture = JSON.parse', '''        console.info("HELD_READY", Date.now() - start);
        fixture = JSON.parse''')
case = replace_one(case, "        if (fixture) {", '''        const observed = JSON.parse(fs.readFileSync(ready, "utf8"));
        expect(JSON.parse(output.trim())).toEqual({ reapedPid: observed.zombiePid, status: 0 });
        expect(queryTerminalKernel(observed.zombiePid)).toEqual({ bytes: 0, errno: 3 });
        console.info("HELD_FIXTURE_REAP", JSON.stringify({ childAbsent: true, parentAbsent: true, elapsed: Date.now() - start }));
        if (fixture) {''')
if '        if (outcome instanceof Error)' in case:
    case = replace_one(case, '        if (outcome instanceof Error)', '''        console.info("HELD_EFFECTS", JSON.stringify({ managedAbsent: true, foreignParentLive: true, foreignTerminalIntact: true,
          retained: fs.existsSync(path.join(admission, "owner.json")), success: outcome === 0 }));
        if (outcome instanceof Error)''')
test.write_text(source[:start] + case + source[end:])

owner = Path("scripts/lib/managed-darwin-session.mts")
source, rest = owner.read_text().split("// proc-safe brackets", 1)
anchor = "  const snapshot = (deadlineAt: number): DarwinProcessIdentity[] => {"
source = replace_one(source, anchor, '''  let cleanupAttempt = false;
  let complete = 0;
  let natural = 0;
  const boundedWindow = process.env.OBSERVE_TWO_COMPLETIONS === "yes";
''' + anchor + '''
    const began = Date.now();
    if (boundedWindow && (cleanupAttempt ? complete >= 2 : ++natural > 1)) {
      throw new Error("Controlled census unavailable");
    }''')
source = replace_one(source, "    return members;\n  };", '''    if (cleanupAttempt) complete++;
    console.info("HELD_SNAPSHOT", JSON.stringify({ cleanupAttempt, count: members.length, elapsed: Date.now() - began,
      left: deadlineAt - Date.now(), complete }));
    return members;
  };''')
source = replace_one(source, "    signal: (signal, deadlineAt) => {", '''    signal: (signal, deadlineAt) => {
      cleanupAttempt = true;
      console.info("HELD_ATTEMPT", JSON.stringify({ left: deadlineAt - Date.now() }));''')
owner.write_text(source + "// proc-safe brackets" + rest)
