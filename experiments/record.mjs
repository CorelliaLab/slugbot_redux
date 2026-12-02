// Record sim runs to JSON for the teaser figure and the video.
// Usage: node experiments/record.mjs   -> experiments/results/rec_v1.json, rec_v3.json
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadSim, run } from './harness.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(here, 'results');
fs.mkdirSync(OUT, { recursive: true });
const r2 = (x) => Math.round(x * 100) / 100;

// v1: teardrop slug forming and migrating toward a fixed scent
{
  const sim = loadSim('v1-touch-slug.html', { seed: 7 });
  sim.opt.wander = false; sim.build(false); sim.S = { x: 60, y: 6 };
  const frames = [];
  const grab = (s, t) => frames.push({ t: r2(t), S: [s.S.x, s.S.y], u: s.U.map((u) => [r2(u.x), r2(u.y), u.st]) });
  grab(sim, 0);
  run(sim, 180, 0.5, grab);
  fs.writeFileSync(path.join(OUT, 'rec_v1.json'), JSON.stringify({ frames }));
  console.log('v1 frames', frames.length);
}

// v3: one full decentralized life cycle
{
  const seed = +(process.argv[2] || 22);
  const sim = loadSim('v3-decentralized.html', { seed });
  sim.P.n = 50; sim.build();
  const frames = [];
  const grab = (s, t) => {
    const cc = {}; for (const u of s.U) cc[u.cycle] = (cc[u.cycle] || 0) + 1;
    const cyc = +Object.keys(cc).sort((a, b) => cc[b] - cc[a] || b - a)[0];
    const lead = Math.max(...s.U.filter((u) => u.cycle === cyc).map((u) => u.stage));
    frames.push({ t: r2(t), lead, cyc, f1: s.env.f1 && [r2(s.env.f1.x), r2(s.env.f1.y)], f2: s.env.f2 && [r2(s.env.f2.x), r2(s.env.f2.y)],
      u: s.U.map((u) => [r2(u.x), r2(u.y), u.mode, r2(u.gp || 0), r2(u.sT || 0), u.click ? r2(t - u.lastClick) : -1, r2(u.th)]) });
  };
  let done = false, tEnd = 0;
  grab(sim, 0);
  run(sim, 420, 0.2, (s, t) => {
    if (done) return;
    grab(s, t);
    if (s.U.some((u) => u.cycle >= 2) && s.U.filter((u) => u.stage === 0).length >= 0.9 * s.U.length && t > 30) { done = true; tEnd = t; }
  });
  // one robot's believed map, captured mid-slug, for the map figure
  const sim2 = loadSim('v3-decentralized.html', { seed });
  sim2.P.n = 50; sim2.build();
  let snap = null;
  run(sim2, 420, 0.5, (s, t) => {
    if (snap) return;
    const slug = s.U.filter((u) => u.stage === 2);
    if (slug.length > 0.6 * s.U.length) {
      const extra = { a: 0 };
      if (!extra.waited) { /* wait a few seconds into the slug stage */ }
      s.setTrueComp(s.components());
      const pick = slug.reduce((b, u) => (u.en > (b ? b.en : -1) ? u : b), null);
      const sc = s.score(pick);
      if (sc.know >= sc.truth * 0.95) snap = { id: pick.id, x: pick.x, y: pick.y, erel: pick.erel, map: [...pick.map.entries()].map(([id, p]) => [id, r2(p[0]), r2(p[1])]),
        u: s.U.map((u) => [r2(u.x), r2(u.y), u.mode]), tc: sc.tc, comErr: sc.comErr, mapErr: sc.mapErr, know: sc.know, truth: sc.truth, f2: s.env.f2 };
    }
  });
  fs.writeFileSync(path.join(OUT, 'rec_v3.json'), JSON.stringify({ seed, tEnd, AW: sim.AW, AH: sim.AH, frames, snap }));
  console.log('v3 seed', seed, 'frames', frames.length, 'cycle done at', tEnd, 'snap', !!snap);
}
