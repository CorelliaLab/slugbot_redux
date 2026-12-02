// Record sim runs to JSON for the teaser figure, the snapshot figures and the video.
// Usage: node experiments/record.mjs [seed]
//   -> experiments/results/rec_v1.json (v1 teardrop), rec_v4.json (v4 life cycle + snapshots)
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

// v4: one full life cycle (feed, starve and relay, slug, culminate, stalk and spores)
{
  const seed = +(process.argv[2] || 22);
  const sim = loadSim('v4-relay-cycle.html', { seed });
  sim.P.n = 50; sim.build();
  const frames = [];
  let slugT = null, snap = null, wave = null, maxStream = 0;
  const grab = (s, t) => {
    const cc = {}; for (const u of s.U) cc[u.m.cycle] = (cc[u.m.cycle] || 0) + 1;
    const cyc = +Object.keys(cc).sort((a, b) => cc[b] - cc[a] || b - a)[0];
    const lead = Math.max(...s.U.filter((u) => u.m.cycle === cyc).map((u) => u.m.stage));
    frames.push({ t: r2(t), lead, cyc, lamp: [r2(s.env.lamp.x), r2(s.env.lamp.y)], foods: s.env.foods.map((f) => [r2(f.x), r2(f.y), r2(f.amt / f.max)]),
      u: s.U.map((u) => [r2(u.x), r2(u.y), u.m.mode, r2(u.m.gp || 0), r2(u.m.sT || 0), u.lastClick !== undefined ? r2(t - u.lastClick) : -1, r2(u.th), u.m.pace && u.m.stage === 1 ? 1 : 0]) });
  };
  let done = false, t2 = null;
  grab(sim, 0);
  run(sim, 600, 0.2, (s, t) => {
    if (done) return true;
    grab(s, t);
    const stream = s.U.filter((u) => u.m.mode === 'stream').length;
    if (!slugT && stream > maxStream) { maxStream = stream; wave = frames.length - 1; }
    if (!slugT && s.U.filter((u) => u.m.stage === 2).length >= 0.3 * s.U.length) slugT = t;
    // map snapshot rule: 10 s after the slug forms, one slug member chosen at random (seeded)
    if (slugT && !snap && t >= slugT + 10) {
      const mem = s.U.filter((u) => u.m.stage === 2);
      const pick = mem[Math.floor(s.Math.random() * mem.length)];
      s.setTrueComp(s.components());
      const sc = s.score(pick), c = Math.cos(-pick.yb), sn = Math.sin(-pick.yb);
      snap = { t: r2(t), id: pick.id, x: pick.x, y: pick.y,
        map: [...pick.m.map.entries()].map(([id, p]) => [id, r2(p[0] * c - p[1] * sn), r2(p[0] * sn + p[1] * c)]),
        u: s.U.map((u) => [r2(u.x), r2(u.y), u.m.mode]), tc: sc.tc, ec: sc.ec, comErr: sc.comErr, mapErr: sc.mapErr, know: sc.know, truth: sc.truth };
    }
    // stop 30 s after the first spore starts its next cycle (the first culmination has dispersed)
    if (t2 === null && s.U.some((u) => u.m.cycle >= 2)) t2 = t;
    if (t2 !== null && t >= t2 + 30) done = true;
    return false;
  });
  fs.writeFileSync(path.join(OUT, 'rec_v4.json'), JSON.stringify({ seed, AW: sim.AW, AH: sim.AH, hear: sim.P.hear, siteR: sim.P.siteR, frames, snap, wave }));
  console.log('v4 seed', seed, 'frames', frames.length, 'slug at', slugT, 'snap', !!snap, 'wave frame', wave, frames[wave] && frames[wave].t);
}
