"""Compare the PID-to-session observation windows without recording any process IDs."""
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

source = Path("scripts/lib/managed-darwin-session.mts")
before = subprocess.check_output(["git", "show", "HEAD:" + str(source)], text=True)
after = source.read_text()
program = re.compile(r"const readSessionIdsProgram = `(.+?)`;", re.S)
old = program.search(before).group(1)
new = program.search(after).group(1)
position = "    count = listpids(buffer, ctypes.sizeof(buffer))"
assert new.count(position) == 1
new = new.replace(position, '    print(time.monotonic_ns(), file=sys.stderr)\n' + position)
tail = '\nprint(time.monotonic_ns(), file=sys.stderr)'
old = 'import time\n' + old + tail
new = 'import time\n' + new + tail

def measure(combined):
    inputs = None
    args = []
    started = time.monotonic_ns()
    if combined:
        args = ["census"]
    else:
        child = subprocess.Popen(["/bin/ps", "-axo", "pid="], stdout=subprocess.PIPE, text=True)
        lines, _ = child.communicate(timeout=1)
        assert child.returncode == 0
        listed = time.monotonic_ns()
        pids = [int(line) for line in lines.splitlines() if int(line) > 1 and int(line) != child.pid]
        inputs = " ".join(map(str, pids))
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", new if combined else old, *args],
        input=inputs, text=True, capture_output=True, check=True, timeout=1,
    )
    marks = [int(stamp) for stamp in result.stderr.splitlines()]
    if combined:
        listed, classified = marks
        pairs = [tuple(map(int, line.split())) for line in result.stdout.splitlines()]
    else:
        classified, = marks
        sessions = list(map(int, result.stdout.splitlines()))
        assert len(pids) == len(sessions)
        pairs = list(zip(pids, sessions))
    sessions = dict(pairs)
    assert len(sessions) == len(pairs) and sessions[os.getpid()] == os.getsid(0)
    return {
        "windowMs": (classified - listed) / 1e6,
        "wallMs": (time.monotonic_ns() - started) / 1e6,
        "rows": len(sessions),
        "zeroSidRows": sum(sid == 0 for sid in sessions.values()),
    }

rows = {"prior": [], "combined": []}
for index in range(12):
    for combined in ([False, True] if index % 2 == 0 else [True, False]):
        rows["combined" if combined else "prior"].append(measure(combined))
print("Census timing", json.dumps({
    key: {"samples": len(r), "medianWindowMs": statistics.median(s["windowMs"] for s in r),
          "medianWallMs": statistics.median(s["wallMs"] for s in r), "observations": r}
    for key, r in rows.items()
}))
