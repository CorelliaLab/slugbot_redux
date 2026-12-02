// Headless harness: runs a sim's own <script> in a Node VM with a stubbed DOM,
// so experiments use exactly the code that runs in the browser.
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
export const SIMS = path.join(here, '..', 'sims');

// What each sim exposes to experiments. Getters keep `let` bindings live.
const EXPOSE = {
  'v1-touch-slug.html': `globalThis.__sim={P,opt,step,build,com,get U(){return U},get S(){return S},set S(v){S=v},get t(){return t}};`,
  'v2-life-cycle.html': `globalThis.__sim={P,opt,step,build,com,STG,get U(){return U},get G(){return G},get F(){return F},get t(){return t},get cycle(){return cycle}};`,
  'v3-decentralized.html': `globalThis.__sim={P,opt,step,build,setStage,score,components,STG,get U(){return U},get env(){return env},get t(){return t},get AW(){return AW},get AH(){return AH},setTrueComp(c){trueComp=c}};`,
};

function stubs() {
  const ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : () => ({ addColorStop() {} })), set: (t, k, v) => ((t[k] = v), true) });
  const els = {};
  const el = (id) => els[id] || (els[id] = {
    id, style: { setProperty() {} }, classList: { toggle() {} }, value: '1', textContent: '', innerHTML: '',
    clientWidth: 900, clientHeight: 560, width: 0, height: 0,
    addEventListener(e, f) { this['on' + e] = f; }, click() { this.onclick && this.onclick(); },
    getContext: () => ctx, getBoundingClientRect: () => ({ left: 0, top: 0 }),
  });
  return {
    document: { getElementById: el },
    matchMedia: () => ({ matches: true }),
    ResizeObserver: class { constructor(f) { this.f = f; } observe() { this.f(); } },
    devicePixelRatio: 1,
    requestAnimationFrame: () => 0,
    performance: { now: () => 0 },
    console,
    Math, Date, JSON, Map, Set, Float32Array, Array, Object, Number, String, Proxy,
  };
}

// Load a sim by file name. Optional `seed` makes Math.random deterministic.
export function loadSim(file, { seed = null } = {}) {
  const html = fs.readFileSync(path.join(SIMS, file), 'utf8');
  let js = html.split('<script>').pop().split('</script>')[0];
  const boot = js.match(/\n(build\([^)]*\);[^\n]*requestAnimationFrame\(loop\);)/);
  if (!boot) throw new Error('bootstrap line not found in ' + file);
  js = js.replace(boot[1], `build();${EXPOSE[file]}`);
  const sandbox = stubs();
  if (seed !== null) {
    let s = seed >>> 0 || 1;
    const rng = () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
    sandbox.Math = Object.create(Math, { random: { value: rng } });
  }
  vm.createContext(sandbox);
  vm.runInContext(js, sandbox);
  return sandbox.__sim;
}

// Run a sim for `seconds` of sim time at 120 Hz, calling onTick(sim, t) every `every` seconds.
export function run(sim, seconds, every = 1, onTick = null) {
  const dt = 1 / 120, steps = Math.round(seconds / dt), k = Math.max(1, Math.round(every / dt));
  for (let i = 1; i <= steps; i++) { sim.step(dt); if (onTick && i % k === 0) onTick(sim, i * dt); }
}

export const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : NaN);
export const std = (a) => { const m = mean(a); return Math.sqrt(mean(a.map((x) => (x - m) ** 2))); };
