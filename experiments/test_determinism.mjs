// Same seed, same result: runs one short job of each kind twice and compares the JSON rows.
// Usage: node experiments/test_determinism.mjs   (exit code 1 on mismatch)
import * as J from './jobs.mjs';

const cases = [
  ['v4slug', { n: 20, seed: 11, oracle: false, skin: 0.08 }],
  ['v4maps', { axis: 'pairerr', value: 5, seed: 11, n: 30, seconds: 25 }],
  ['v4cycle', { n: 20, seed: 11, cond: 'default' }],
];
let fail = 0;
for (const [kind, spec] of cases) {
  const a = JSON.stringify(J[kind](spec)), b = JSON.stringify(J[kind](spec));
  const same = a === b;
  console.log((same ? 'PASS ' : 'FAIL ') + kind + ' ' + JSON.stringify(spec));
  if (!same) fail++;
}
process.exit(fail ? 1 : 0);
