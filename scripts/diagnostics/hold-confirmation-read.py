"""Delay only the confirmation read in a synthetic held-zombie test on macOS."""
from pathlib import Path


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(old)
    return source.replace(old, new)


owner = Path("scripts/lib/managed-darwin-session.mts")
source = owner.read_text()
source = replace_once(source, "/** The detached spawn owns", "let delayConfirmationRead = false;\n\n/** The detached spawn owns")
source = replace_once(source, "  let retired = false;", "  let retired = false;\n  let forced = false;\n  let natural = 0;")
anchor = "  const snapshot = (deadlineAt: number): DarwinProcessIdentity[] => {"
source = replace_once(source, anchor, anchor + """
    if (!forced && ++natural > 1) {
      throw new Error("Controlled natural observation unavailable");
    }""")
source = replace_once(source, "    signal: (signal, deadlineAt) => {", "    signal: (signal, deadlineAt) => {\n      forced = true;")
source = replace_once(source, "    const remaining = snapshot(deadlineAt);", """    const remaining = (() => {
      delayConfirmationRead = forced;
      try {
        return snapshot(deadlineAt);
      } catch (error) {
        if (delayConfirmationRead && error instanceof Error && "code" in error && error.code === "ETIMEDOUT") {
          console.info("CONFIRMATION_NATIVE_TIMEOUT", JSON.stringify({ firstEmptyComplete: true, remainingMs: deadlineAt - Date.now() }));
        }
        throw error;
      } finally {
        delayConfirmationRead = false;
      }
    })();""")
source = replace_once(source, "[...rubyOptions, rubyProcessSessions]", '[...rubyOptions, (delayConfirmationRead ? "sleep 1.25\\n" : "") + rubyProcessSessions]')
owner.write_text(source)

fixture = Path("test/scripts/managed-child-process.darwin.test.ts")
source = fixture.read_text()
start = source.index("managedPid = child.pid;")
end = source.index('  it("requires a later complete census', start)
case = source[start:end]
anchor = "          await expectRetainedAdmission(admission, owner);"
case = replace_once(case, anchor, anchor + """
          console.info("HELD_REGRESSION_EFFECTS", JSON.stringify({ managedAbsent: true, foreignParentLive: true, foreignTerminalIntact: true, retainedExclusive: true }));""")
case = replace_once(case, "          expect(queryTerminalKernel(fixture.zombiePid)).toEqual({ bytes: 0, errno: 3 });",
                    "          expect(queryTerminalKernel(fixture.zombiePid)).toEqual({ bytes: 0, errno: 3 });\n          console.info(\"HELD_REGRESSION_REAP\", JSON.stringify({ parentAbsent: true, childAbsent: true }));")
fixture.write_text(source[:start] + case + source[end:])
