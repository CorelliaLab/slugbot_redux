// Parameter sweeps behind the paper's figures and tables. Writes experiments/results/*.json.
// Usage: node experiments/run_sweeps.mjs [all|slug|slug4|maps|scaling|cycle] [--jobs N]
// Runs are seeded and farmed out to worker processes; rows are saved in job order, so the
// output does not depend on how many workers ran them.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fork } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import * as jobs from './jobs.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(here, 'results');

// Worker mode: run one job spec and send the row back.
if (process.argv[2] === '--worker') {
  process.on('message', ({ i, kind, spec }) => { process.send({ i, row: jobs[kind](spec) }); });
} else {
  fs.mkdirSync(OUT, { recursive: true });
  const which = process.argv[2] || 'all';
  const ji = process.argv.indexOf('--jobs');
  const NJ = ji > 0 ? +process.argv[ji + 1] : Math.max(1, os.cpus().length);
  const SEEDS = [11, 22, 33, 44, 55, 66, 77, 88, 99, 110];
  const save = (name, data) => { fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(data, null, 1)); console.log('wrote', name, data.length, 'rows'); };

  const sweeps = {
    // v1 tail-lag sweep (Fig. 2): oracle COM, unicycle robots, scent at infinity
    slug_vs_lag: () => [0, 0.25, 0.5, 0.75, 0.85, 0.95, 'round'].flatMap((lag) => SEEDS.map((seed) => ['v1slug', { lag, seed }])),
    // v4 slug on own maps vs oracle, thick vs thin skin
    slug_maps_vs_oracle: () => [10, 20, 50].flatMap((n) => [[false, 0.08], [true, 0.08], [false, 0.35], [true, 0.35]].flatMap(([oracle, skin]) => SEEDS.map((seed) => ['v4slug', { n, seed, oracle, skin }]))),
    // v4 map quality vs comms and sensing
    maps_vs_comms: () => Object.entries({ loss: [0, 20, 40, 60, 80], mhz: [0.5, 1, 2, 5, 10], drift: [0, 1, 2, 3, 5], pairerr: [0, 1, 2, 5, 10, 20] })
      .flatMap(([axis, vals]) => vals.flatMap((value) => SEEDS.map((seed) => ['v4maps', { axis, value, seed }]))),
    // v4 knee of map completeness vs message rate, for several entry lifetimes and swarm sizes
    scaling: () => [20, 50, 100].flatMap((n) => [2, 4, 8].flatMap((ttl) => [0.25, 0.35, 0.5, 0.7, 1, 1.4, 2, 2.8, 4].flatMap((mhz) => SEEDS.slice(0, 5).map((seed) => ['v4scaling', { n, ttl, mhz, seed }])))),
    // v4 full life cycle from starvation, outcome metrics
    cycle_outcomes: () => [20, 35, 50, 80].flatMap((n) => ['default', 'oracle', 'slowcomms', 'norelay'].flatMap((cond) => SEEDS.map((seed) => ['v4cycle', { n, seed, cond }]))),
  };
  const alias = { slug: 'slug_vs_lag', slug4: 'slug_maps_vs_oracle', maps: 'maps_vs_comms', scaling: 'scaling', cycle: 'cycle_outcomes' };
  const todo = which === 'all' ? Object.keys(sweeps) : [alias[which] || which];

  for (const name of todo) {
    const list = sweeps[name]();
    const rows = new Array(list.length); let next = 0, done = 0; const t0 = Date.now();
    await new Promise((resolve) => {
      const workers = Array.from({ length: Math.min(NJ, list.length) }, () => fork(fileURLToPath(import.meta.url), ['--worker']));
      const feed = (w) => { if (next < list.length) { const i = next++; w.send({ i, kind: list[i][0], spec: list[i][1] }); } else w.kill(); };
      for (const w of workers) {
        w.on('message', ({ i, row }) => {
          rows[i] = row; done++;
          if (done % Math.max(1, Math.floor(list.length / 10)) === 0) console.log(`${name}: ${done}/${list.length} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
          if (done === list.length) { workers.forEach((x) => x.kill()); resolve(); } else feed(w);
        });
        feed(w);
      }
    });
    save(name, rows);
  }
}
