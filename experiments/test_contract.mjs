// Sensing-contract test for sims/v4-relay-cycle.html.
//
// Claim: every robot decision in v4 is made by makeBrain(), and makeBrain() reads nothing
// but its arguments (the observation object, its own memory, the parameters) and Math.
//
// How this checks it:
//  1. Static: the brain block is cut out of the page between the BRAIN BEGIN/END markers
//     and evaluated in a fresh, empty VM context that holds only Math. Any reference to a
//     world variable (U, env, t, AW, opt, trueCom, ...) would throw a ReferenceError.
//  2. Dynamic: a full run (feeding, starvation, aggregation, slug, culmination, spores) is
//     done twice from the same seed, once with the page's own brain and once with the
//     isolated copy. Every robot's position must match bit for bit.
//  3. Oracle gate: with the oracle switch off, no observation carries an `oracle` field.
//  4. Observation keys: observations contain only the documented channels.
//
// Usage: node experiments/test_contract.mjs      (exit code 1 on failure)
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { loadSim, run, SIMS } from './harness.mjs';

const FILE = 'v4-relay-cycle.html';
const html = fs.readFileSync(path.join(SIMS, FILE), 'utf8');
const m = html.match(/\/\/ =+ BRAIN BEGIN =+\n([\s\S]*?)\/\/ =+ BRAIN END =+/);
let fail = 0;
const ok = (cond, msg) => { console.log((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) fail++; };
ok(!!m, 'brain block found between BRAIN BEGIN/END markers');
const src = m[1];

// 1. evaluate in an empty context (only Math, shared with the sim so the RNG stream matches)
function isolatedBrain(sharedMath) {
  const ctx = vm.createContext({ Math: sharedMath });
  vm.runInContext(src + '\nglobalThis.__brain = makeBrain();', ctx);
  return ctx.__brain;
}
const ALLOWED_OBS = new Set(['dt', 'touch', 'contacts', 'heading', 'inbox', 'pulse', 'food', 'light', 'oracle']);
const SECONDS = +(process.argv[2] || 360);

function trace(useIsolated, seed) {
  const sim = loadSim(FILE, { seed });
  Object.assign(sim.P, { n: 30 });
  if (useIsolated) sim.BRAIN = isolatedBrain(sim.Math);
  sim.build();
  const stages = new Set(), keys = new Set();
  let oracleSeen = false;
  const pos = [];
  run(sim, SECONDS, 1, (s) => {
    for (const u of s.U) { stages.add(u.m.stage); }
    // peek at one observation per robot without disturbing the RNG of the main run
    pos.push(s.U.map((u) => [u.x, u.y]));
  });
  // observation check on a fresh copy (uses its own RNG; does not affect the traces above)
  const probe = loadSim(FILE, { seed: seed + 1 });
  Object.assign(probe.P, { n: 30, food0: 0 });
  probe.build();
  run(probe, 120, 2, (s) => {
    for (const u of s.U) {
      const o = s.observe(u, 1 / 120, null);
      for (const k of Object.keys(o)) keys.add(k);
      if (o.oracle) oracleSeen = true;
    }
  });
  return { pos, stages, keys, oracleSeen };
}

for (const seed of [3, 4]) {
  const a = trace(false, seed), b = trace(true, seed);
  let same = a.pos.length === b.pos.length;
  for (let i = 0; same && i < a.pos.length; i++) for (let j = 0; same && j < a.pos[i].length; j++) {
    if (a.pos[i][j][0] !== b.pos[i][j][0] || a.pos[i][j][1] !== b.pos[i][j][1]) same = false;
  }
  ok(same, `seed ${seed}: isolated brain reproduces the in-page run exactly (${a.pos.length} s, 30 robots)`);
  ok([0, 1, 2, 3, 4].every((s) => a.stages.has(s)), `seed ${seed}: run visited every stage (${[...a.stages].sort().join(',')})`);
  ok(!a.oracleSeen, `seed ${seed}: no observation carries oracle data while the oracle is off`);
  ok([...a.keys].every((k) => ALLOWED_OBS.has(k)), `seed ${seed}: observation keys are only ${[...ALLOWED_OBS].join(', ')}`);
}

// 5. negative control: a brain that peeks at the world must fail in the empty context
{
  let threw = false;
  try {
    const ctx = vm.createContext({ Math });
    vm.runInContext(src.replace("const dt=obs.dt;", "const dt=obs.dt;if(U.length<0)return;") + '\nglobalThis.__brain = makeBrain();', ctx);
    const mem = ctx.__brain.init(0, { h0: 1, mhz: 5, maphz: 4 });
    ctx.__brain.step(mem, { dt: 0.01, touch: new Float32Array(8), contacts: [], heading: 0, inbox: [], pulse: null, food: { here: false, smell: null }, light: null }, {});
  } catch (e) { threw = e && e.name === 'ReferenceError' && /\bU is not defined/.test(e.message); } // errors from another VM realm are not instanceof Error here
  ok(threw, 'negative control: a brain that reads U throws in the empty context');
}

console.log(fail ? `\n${fail} check(s) failed` : '\nall contract checks passed');
process.exit(fail ? 1 : 0);
