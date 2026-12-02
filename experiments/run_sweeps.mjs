// Parameter sweeps behind the paper's figures. Writes experiments/results/*.json.
// Usage: node experiments/run_sweeps.mjs [all|slug|maps|cycle]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadSim, run, mean } from './harness.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(here, 'results');
fs.mkdirSync(OUT, { recursive: true });
const which = process.argv[2] || 'all';
const SEEDS = [11, 22, 33];
const save = (name, data) => { fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(data, null, 1)); console.log('wrote', name); };

// ---------- Fig A: slug speed and shape vs tail lag (v1, slime preset otherwise) ----------
function slugShape(sim) {
  const c = sim.com(), U = sim.U.filter((u) => u.st !== 4);
  const hx = sim.S.x - c.x, hy = sim.S.y - c.y, hl = Math.hypot(hx, hy) || 1, ex = hx / hl, ey = hy / hl;
  const along = U.map((u) => (u.x - c.x) * ex + (u.y - c.y) * ey).sort((a, b) => a - b);
  const across = U.map((u) => -(u.x - c.x) * ey + (u.y - c.y) * ex).sort((a, b) => a - b);
  const q = (a, p) => a[Math.floor(p * (a.length - 1))];
  const L = q(along, 0.95) - q(along, 0.05), W = q(across, 0.95) - q(across, 0.05);
  const width = (lo, hi) => { const s = U.filter((u) => { const a = (u.x - c.x) * ex + (u.y - c.y) * ey; return a >= lo && a <= hi; }).map((u) => -(u.x - c.x) * ey + (u.y - c.y) * ex).sort((a, b) => a - b); return s.length > 2 ? q(s, 0.9) - q(s, 0.1) : 0; };
  const f = q(along, 0.95), r = q(along, 0.05);
  return { LW: L / W, head: width(f - 0.35 * L, f), tail: width(r, r + 0.35 * L), contacts: mean(U.map((u) => u.n)), lost: sim.U.length - U.length };
}
function slugSweep() {
  const lags = [0, 0.25, 0.5, 0.75, 0.85, 0.95];
  const rows = [];
  for (const lag of lags) for (const seed of SEEDS) {
    const sim = loadSim('v1-touch-slug.html', { seed });
    Object.assign(sim.P, { asym: 2, tail: 5, lag, push: 0.5, leash: 0.4, settle: 3 });
    sim.opt.wander = false; sim.build(false); sim.S = { x: 3000, y: 0 };
    const shapes = []; let x0 = 0;
    run(sim, 150, 1, (s, t) => { if (Math.abs(t - 40) < 1e-6) x0 = s.com().x; if (t > 40) shapes.push(slugShape(s)); });
    const sp = (sim.com().x - x0) / 110;
    const avg = (k) => mean(shapes.map((s) => s[k]));
    rows.push({ lag, seed, speed: sp, speedFrac: sp / sim.P.v, LW: avg('LW'), head: avg('head'), tail: avg('tail'), contacts: avg('contacts'), lost: avg('lost') });
    console.log('slug lag', lag, 'seed', seed, 'speed', sp.toFixed(3), 'LW', avg('LW').toFixed(2));
  }
  // round preset baseline
  for (const seed of SEEDS) {
    const sim = loadSim('v1-touch-slug.html', { seed });
    Object.assign(sim.P, { asym: 0, tail: 1, lag: 0, push: 0, leash: 1.5, settle: 2 });
    sim.opt.wander = false; sim.build(false); sim.S = { x: 3000, y: 0 };
    const shapes = []; let x0 = 0;
    run(sim, 150, 1, (s, t) => { if (Math.abs(t - 40) < 1e-6) x0 = s.com().x; if (t > 40) shapes.push(slugShape(s)); });
    const sp = (sim.com().x - x0) / 110;
    rows.push({ lag: 'round', seed, speed: sp, speedFrac: sp / sim.P.v, LW: mean(shapes.map((s) => s.LW)), head: mean(shapes.map((s) => s.head)), tail: mean(shapes.map((s) => s.tail)) });
  }
  save('slug_vs_lag', rows);
}

// ---------- Fig B: map quality vs message loss, rate and compass drift (v3) ----------
function preformedSlug(seed, params) {
  const sim = loadSim('v3-decentralized.html', { seed });
  Object.assign(sim.P, params);
  sim.build();
  const U = sim.U, n = U.length, pts = [];
  for (let q = -10; q <= 10; q++) for (let r = -10; r <= 10; r++) { const x = 2 * (q + r / 2), y = 2 * r * 0.866; pts.push([x, y, x * x + y * y]); }
  pts.sort((a, b) => a[2] - b[2]);
  const cx = -sim.AW / 4;
  U.forEach((u, i) => { u.x = cx + pts[i][0]; u.y = pts[i][1]; });
  U.forEach((u) => sim.setStage(u, 1, 2));
  sim.env.f1 = null; sim.env.f2 = { x: sim.AW / 2 - 4, y: 0 };
  return sim;
}
function mapQuality(sim) {
  sim.setTrueComp(sim.components());
  const mem = sim.U.filter((u) => u.stage === 2);
  if (!mem.length) return null;
  const sc = mem.map((u) => sim.score(u));
  return { complete: mean(sc.map((s) => Math.min(1, s.know / s.truth))), comErr: mean(sc.map((s) => s.comErr)), mapErr: mean(sc.map((s) => s.mapErr)), members: mem.length };
}
function mapSweep() {
  const base = { n: 50, mhz: 5, loss: 10, drift: 0.5, ttl: 4 };
  const axes = { loss: [0, 20, 40, 60, 80], mhz: [0.5, 1, 2, 5, 10], drift: [0, 1, 2, 3, 5] };
  const rows = [];
  for (const [k, vals] of Object.entries(axes)) for (const v of vals) for (const seed of SEEDS) {
    const sim = preformedSlug(seed, { ...base, [k]: v });
    const qs = [];
    run(sim, 60, 1, (s, t) => { if (t > 15) { const q = mapQuality(s); if (q) qs.push(q); } });
    const r = { axis: k, value: v, seed, complete: mean(qs.map((q) => q.complete)), comErr: mean(qs.map((q) => q.comErr)), mapErr: mean(qs.map((q) => q.mapErr)) };
    rows.push(r);
    console.log('maps', k, v, seed, r.complete.toFixed(2), r.comErr.toFixed(2));
  }
  save('maps_vs_comms', rows);
}

// ---------- Fig C: full decentralized life cycle vs swarm size (v3) ----------
function cycleSweep() {
  const sizes = [20, 35, 50, 80];
  const rows = [];
  for (const n of sizes) for (const seed of SEEDS.slice(0, 2)) {
    const sim = loadSim('v3-decentralized.html', { seed });
    sim.P.n = n; sim.build();
    const marks = {}; let maxSlug = 0;
    run(sim, 600, 0.5, (s, t) => {
      const st = s.U.map((u) => u.stage), c1 = s.U.filter((u) => u.cycle === 1);
      if (!marks.food && s.env.f1) marks.food = t;
      if (!marks.slug && st.includes(2)) marks.slug = t;
      if (!marks.grow && st.includes(3)) marks.grow = t;
      if (!marks.spore && st.includes(4)) marks.spore = t;
      if (!marks.done && marks.spore && s.U.every((u) => u.cycle >= 2 || u.stage === 0)) marks.done = t;
      maxSlug = Math.max(maxSlug, c1.filter((u) => u.stage === 2).length / n);
    });
    const r = { n, seed, ...marks, slugFrac: maxSlug, completed: !!marks.done };
    rows.push(r);
    console.log('cycle', JSON.stringify(r));
  }
  save('cycle_vs_n', rows);
}

if (which === 'all' || which === 'slug') slugSweep();
if (which === 'all' || which === 'maps') mapSweep();
if (which === 'all' || which === 'cycle') cycleSweep();
