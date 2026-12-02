// One function per kind of experiment run. Each takes a plain-JSON spec and returns a plain-JSON row,
// so run_sweeps.mjs can farm them out to worker processes. Every run is seeded.
import { loadSim, run, mean } from './harness.mjs';

const q = (a, p) => a[Math.floor(p * (a.length - 1))];

// Length/width and head/tail widths of a set of points along a unit direction (ex, ey).
function shape(pts, c, ex, ey) {
  const along = pts.map((u) => (u.x - c.x) * ex + (u.y - c.y) * ey).sort((a, b) => a - b);
  const across = pts.map((u) => -(u.x - c.x) * ey + (u.y - c.y) * ex).sort((a, b) => a - b);
  const L = q(along, 0.95) - q(along, 0.05), W = q(across, 0.95) - q(across, 0.05);
  const width = (lo, hi) => { const s = pts.filter((u) => { const a = (u.x - c.x) * ex + (u.y - c.y) * ey; return a >= lo && a <= hi; }).map((u) => -(u.x - c.x) * ey + (u.y - c.y) * ex).sort((a, b) => a - b); return s.length > 2 ? q(s, 0.9) - q(s, 0.1) : 0; };
  const f = q(along, 0.95), r = q(along, 0.05);
  return { LW: L / W, head: width(f - 0.35 * L, f), tail: width(r, r + 0.35 * L) };
}

// ---------- v1: slug speed and shape vs tail lag (oracle COM, unicycle, scent at infinity) ----------
export function v1slug({ lag, seed }) {
  const sim = loadSim('v1-touch-slug.html', { seed });
  const pre = lag === 'round' ? { asym: 0, tail: 1, lag: 0, push: 0, leash: 1.5, settle: 2 } : { asym: 2, tail: 5, lag, push: 0.5, leash: 0.4, settle: 3 };
  Object.assign(sim.P, pre);
  sim.opt.wander = false; sim.build(false); sim.S = { x: 3000, y: 0 };
  const shapes = []; let x0 = 0;
  run(sim, 150, 1, (s, t) => {
    if (Math.abs(t - 40) < 1e-6) x0 = s.com().x;
    if (t > 40) {
      const c = s.com(), U = s.U.filter((u) => u.st !== 4), hx = s.S.x - c.x, hy = s.S.y - c.y, hl = Math.hypot(hx, hy) || 1;
      shapes.push({ ...shape(U, c, hx / hl, hy / hl), contacts: mean(U.map((u) => u.n)) });
    }
  });
  const sp = (sim.com().x - x0) / 110, avg = (k) => mean(shapes.map((s) => s[k]));
  return { lag, seed, speed: sp, speedFrac: sp / sim.P.v, LW: avg('LW'), head: avg('head'), tail: avg('tail'), contacts: avg('contacts') };
}

// ---------- v4: a preformed slug, in a long arena with the lamp far to the right ----------
function preformed(seed, params, n) {
  const sim = loadSim('v4-relay-cycle.html', { seed });
  Object.assign(sim.P, { food0: 0, slugmax: 1e9 }, params, { n });
  sim.build();
  sim.AW = 400; sim.AH = 60; sim.env.lamp = { x: 196, y: 0 }; sim.env.foods = []; sim.env.empty = -1e9;
  const pts = [];
  for (let a = -12; a <= 12; a++) for (let b = -12; b <= 12; b++) { const x = 2 * (a + b / 2), y = 2 * b * 0.866; pts.push([x, y, x * x + y * y]); }
  pts.sort((p1, p2) => p1[2] - p2[2]);
  sim.U.forEach((u, i) => { u.x = -150 + pts[i][0]; u.y = pts[i][1]; u.m.h = 1e9; sim.BRAIN.setStage(u.m, 1, 2, sim.P); });
  return sim;
}
const slugMembers = (s) => s.U.filter((u) => u.m.stage === 2 && u.m.st !== 4);
function truthCom(pts) { let x = 0, y = 0; for (const u of pts) { x += u.x; y += u.y; } return { x: x / pts.length, y: y / pts.length }; }

// Slug speed and shape on own maps vs the oracle, and with a thick vs a thin skin.
export function v4slug({ n, seed, oracle, skin }) {
  const sim = preformed(seed, { skin }, n);
  sim.opt.oracle = !!oracle;
  let x0 = 0; const shapes = [];
  run(sim, 50, 0.5, (s, t) => {
    const mem = s.U; // every robot started in the slug; measure the whole swarm
    const c = truthCom(mem);
    if (Math.abs(t - 10) < 1e-6) x0 = c.x;
    if (t > 10) shapes.push(shape(mem, c, 1, 0));
  });
  const c = truthCom(sim.U), sp = (c.x - x0) / 40, avg = (k) => mean(shapes.map((s) => s[k]));
  const stillSlug = sim.U.filter((u) => u.m.stage === 2).length / n;
  return { n, seed, oracle: !!oracle, skin, speedFrac: sp / sim.P.v, LW: avg('LW'), headTail: avg('head') / Math.max(1e-6, avg('tail')), stillSlug };
}

// Map quality in a 50-robot slug vs one communication or sensing parameter.
export function v4maps({ axis, value, seed, n = 50, seconds = 60, extra = {} }) {
  const sim = preformed(seed, { [axis]: value, ...extra }, n);
  const qs = []; let bytes0 = 0;
  run(sim, seconds, 1, (s, t) => {
    if (Math.abs(t - 15) < 1e-6) bytes0 = s.U.reduce((a, u) => a + u.m.bytes, 0);
    if (t <= 15) return;
    const comp = s.components(); s.setTrueComp(comp);
    const mem = s.U.filter((u) => u.m.stage === 2);
    if (!mem.length) return;
    let complete = 0, spurious = 0, comErr = 0, mapErr = 0;
    for (const u of mem) {
      const c = comp.c[u.id], truth = comp.size[c];
      let hit = 0, k = 0; for (const id of u.m.map.keys()) { k++; if (s.U[id] && comp.c[id] === c) hit++; }
      complete += hit / truth; spurious += (k - hit) / k;
      const sc = s.score(u); comErr += sc.comErr; mapErr += sc.mapErr;
    }
    qs.push({ complete: complete / mem.length, spurious: spurious / mem.length, comErr: comErr / mem.length, mapErr: mapErr / mem.length });
  });
  const bytes = (sim.U.reduce((a, u) => a + u.m.bytes, 0) - bytes0) / (seconds - 15) / n;
  const avg = (k) => mean(qs.map((x) => x[k]));
  return { axis, value, seed, n, complete: avg('complete'), spurious: avg('spurious'), comErr: avg('comErr'), mapErr: avg('mapErr'), bytesPerRobotPerS: bytes, ...extra };
}

// Hop eccentricity of the true contact graph: for each robot, the most contacts to any robot in its component.
function eccentricity(s) {
  const U = s.U, ecc = [];
  for (let i = 0; i < U.length; i++) {
    const dist = new Map([[i, 0]]), qq = [i]; let mx = 0;
    while (qq.length) { const a = qq.shift(); for (const j of U[a].nb) if (!dist.has(j)) { const d = dist.get(a) + 1; dist.set(j, d); if (d > mx) mx = d; qq.push(j); } }
    ecc.push(mx);
  }
  return { mean: mean(ecc), max: Math.max(...ecc) };
}

// Map completeness vs message rate, for one (N, T) pair, plus the measured hop eccentricity.
export function v4scaling({ n, ttl, mhz, seed, loss = 10 }) {
  const sim = preformed(seed, { ttl, mhz, loss }, n);
  const qs = [], hs = [];
  run(sim, 45, 1, (s, t) => {
    if (t <= 15) return;
    const comp = s.components();
    let complete = 0, k = 0;
    for (const u of s.U) { if (u.m.stage !== 2) continue; const c = comp.c[u.id]; let hit = 0; for (const id of u.m.map.keys()) if (comp.c[id] === c) hit++; complete += hit / comp.size[c]; k++; }
    if (k) qs.push(complete / k);
    if (t % 5 === 0) hs.push(eccentricity(s).mean);
  });
  return { n, ttl, mhz, loss, seed, complete: mean(qs), hop: mean(hs) };
}

// One full life cycle from starvation. Outcome metrics are measured against ground truth.
export function v4cycle({ n, seed, cond, over: extra = {} }) {
  const sim = loadSim('v4-relay-cycle.html', { seed });
  const over = { food0: 0, n, regrow: 1e9 };
  if (cond === 'slowcomms') over.mhz = 0.5;
  if (cond === 'lossy') over.loss = 60;
  if (cond === 'pairerr') over.pairerr = 5;
  if (cond === 'norelay') over.relay = 0;
  Object.assign(sim.P, over, extra);
  sim.build();
  if (cond === 'oracle') sim.opt.oracle = true;
  const L = sim.env.lamp, marks = {}; let maxGrow = 0, maxSlugs = 0, slugCom0 = null, arrival = null, frontDist = null, growCount = 0;
  const everSlug = new Set(), everGrow = new Set();
  const comps = (sel) => { // bodies among the selected robots: linked by gaps under one robot-width (4 r centre to centre)
    const idx = sim.U.map((u, i) => (sel(u) ? i : -1)).filter((i) => i >= 0), seen = new Set(), out = [];
    for (const i of idx) { if (seen.has(i)) continue; const c = [i]; seen.add(i); for (let k = 0; k < c.length; k++) { const a = sim.U[c[k]]; for (const j of idx) if (!seen.has(j) && Math.hypot(sim.U[j].x - a.x, sim.U[j].y - a.y) < 4) { seen.add(j); c.push(j); } } out.push(c); }
    return out;
  };
  const T = 900;
  run(sim, T, 0.5, (s, t) => {
    const U = s.U, c1 = (u) => u.m.cycle === 1;
    if (!marks.pace && U.some((u) => u.m.pace && u.m.stage === 1)) marks.pace = t;
    for (const u of U) { if (c1(u) && u.m.stage >= 2) everSlug.add(u.id); if (c1(u) && u.m.stage >= 3) everGrow.add(u.id); }
    const slugs = comps((u) => c1(u) && u.m.stage === 2).filter((c) => c.length >= 3);
    if (slugs.length > maxSlugs) maxSlugs = slugs.length;
    if (!marks.slug && slugs.length) { marks.slug = t; }
    if (marks.slug && !slugCom0 && t - marks.slug >= 5) { const big = slugs.sort((a, b) => b.length - a.length)[0]; if (big) slugCom0 = truthCom(big.map((i) => U[i])); }
    const grow = U.filter((u) => c1(u) && u.m.stage === 3);
    if (grow.length / n > maxGrow) maxGrow = grow.length / n;
    if (!marks.grow && grow.length) {
      marks.grow = t;
      // the body that culminated: the touching component (stage 2 or 3) that holds the first grow robot
      const body = comps((u) => c1(u) && (u.m.stage === 2 || u.m.stage === 3)).find((c) => c.some((i) => U[i].m.stage === 3)) || [];
      const bc = truthCom(body.map((i) => U[i]));
      growCount = body.length;
      arrival = Math.hypot(bc.x - L.x, bc.y - L.y);
      frontDist = Math.min(...body.map((i) => Math.hypot(U[i].x - L.x, U[i].y - L.y)));
    }
    if (!marks.spore && U.some((u) => c1(u) && u.m.stage === 4)) marks.spore = t;
    return !!(marks.spore && t - marks.spore > 10); // cycle 1 is decided; stop early
  });
  const migSpeed = marks.grow && slugCom0 ? (Math.hypot(slugCom0.x - L.x, slugCom0.y - L.y) - arrival) / Math.max(1, marks.grow - marks.slug - 5) / sim.P.v : null;
  // arrived: the culminating body's front is inside the lit disc (culmination at the site, not on the way)
  const arrived = frontDist !== null && frontDist <= sim.P.siteR, culminatedFrac = everGrow.size / n;
  return {
    n, seed, cond, tPace: marks.pace ?? null, tSlug: marks.slug ?? null, tGrow: marks.grow ?? null, tSpore: marks.spore ?? null,
    arrival, frontDist, arrived, bodySize: growCount, maxGrowFrac: maxGrow, culminatedFrac, maxSlugs, joinedFrac: everSlug.size / n, migSpeed,
    success: !!(arrived && culminatedFrac >= 0.5),
  };
}
