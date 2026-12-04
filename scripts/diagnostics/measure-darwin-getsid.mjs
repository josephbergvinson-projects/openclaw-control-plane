import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { performance } from 'node:perf_hooks';

const options = { detached: true, encoding: 'utf8', timeout: 1_000, maxBuffer: 2 * 1024 * 1024 };
const python = execFileSync('/usr/bin/python3', ['-ISB', '-c', 'import sys; print(sys.executable)'], { ...options, timeout: 10_000 }).trim();
const source = readFileSync('scripts/lib/managed-darwin-session.mts', 'utf8');
const getsids = /const readSessionIdsProgram = `(.+?)`;/su.exec(source)[1];
const table = /const listProcessSessionsProgram = `(.+?)`;/su.exec(source)[1];
const measured = table.replace('seen = set()', 'import time\nstarted = time.monotonic_ns()\nseen = set()') +
  '\nprint("DURATION", time.monotonic_ns() - started)';
const self = Number(execFileSync(python, ['-ISB','-c','import os,sys; print(os.getsid(int(sys.argv[1])))',String(process.pid)], options));
const results = { separate: [], combined: [] };
for (let round = 0; round < 12; round++) {
  for (const mode of round%2===0 ? ['separate','combined'] : ['combined','separate']) {
    const start = performance.now();
    let rows, sessions, windowMs;
    if (mode==='separate') {
      const ps = spawnSync('/bin/ps',['-axo','pid='],options);
      assert.equal(ps.status,0);
      const listed = performance.now();
      rows=ps.stdout.trim().split('\n').map(Number).filter(p=>p>1 && p!==ps.pid);
      sessions=execFileSync(python,['-ISB','-c',getsids],{...options,input:rows.join(' ')}).trim().split('\n').map(Number);
      windowMs=performance.now()-listed;
    } else {
      const lines=execFileSync(python,['-ISB','-c',measured],options).trim().split('\n');
      const last=lines.pop().match(/^DURATION (\d+)$/u);
      assert.ok(last);
      windowMs=Number(last[1])/1e6;
      const pairs=lines.map(line=>line.split(' ').map(Number));
      rows=pairs.map(row=>row[0]);
      sessions=pairs.map(row=>row[1]);
    }
    assert.equal(sessions.length,rows.length);
    assert.equal(sessions[rows.indexOf(process.pid)],self);
    results[mode].push({windowMs,totalMs:performance.now()-start,rows:rows.length,unavailable:sessions.filter(sid=>sid===0).length});
  }
}
console.log('Authoritative ps timing',JSON.stringify(results));
