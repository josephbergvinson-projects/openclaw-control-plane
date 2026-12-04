import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { constants } from 'node:os';
import path from 'node:path';
import { performance } from 'node:perf_hooks';

const options = { detached: true, encoding: 'utf8', timeout: 1_000 };
const source = execFileSync('git', ['show', 'HEAD:scripts/lib/managed-darwin-session.mts'], options);
const program = /const readSessionIdsProgram = `(.+?)`;/su.exec(source)[1];
const python = execFileSync('/usr/bin/python3', ['-I', '-S', '-B', '-c', 'import sys; print(sys.executable)'], { ...options, timeout: 10_000 }).trim();
const koffi = createRequire(path.resolve('package.json'))('koffi');
const getsid = koffi.load('/usr/lib/libSystem.B.dylib').func('int getsid(int)');
const ours = getsid(process.pid);
assert(ours > 0);
function measure(native) {
  const start = performance.now();
  const ps = spawnSync('/bin/ps', ['-axo', 'pid='], options);
  assert.equal(ps.status, 0);
  const listed = performance.now();
  const pids = ps.stdout.trim().split('\n').map(Number).filter(pid => pid > 1 && pid !== ps.pid);
  const sessions = native ? pids.map((pid) => {
    const sid = getsid(pid);
    if (sid >= 0) return sid;
    assert.equal(koffi.errno(), constants.errno.ESRCH);
    return 0;
  }) : execFileSync(python, ['-I','-S','-B','-c',program], { ...options, input: pids.join(' ') }).trim().split('\n').map(Number);
  const end = performance.now();
  assert.equal(sessions.length, pids.length);
  assert.equal(sessions[pids.indexOf(process.pid)], ours);
  return { windowMs: end - listed, totalMs: end - start, rows: pids.length, unavailable: sessions.filter(sid => sid === 0).length };
}
const results = { python: [], native: [] };
for (let round = 0; round < 12; round++) {
  for (const native of round % 2 === 0 ? [false,true] : [true,false]) {
    results[native ? 'native' : 'python'].push(measure(native));
  }
}
console.log('Authoritative ps timing', JSON.stringify(results));
