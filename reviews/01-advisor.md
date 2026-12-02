# The Advisor — Review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

## Summary

v2 rebuilds the slime-mold swarm around one decision function, `makeBrain()`, which receives only an observation object. A test runs that function in an empty VM context. The life cycle now runs in the organism's order: starvation, an excitable click relay with a refractory period, streams, slug onset from a map that has stopped growing, migration to a lamp, and a stalk/spore split. The paper reports four results: own-map slugs match oracle slugs on speed at N = 20 and 50; a "hop-count law" for the gossip rate (constant 0.79, R² 0.89); life-cycle success of 55% on own maps, 70% with an oracle and 5% without relay; and the claim that most failures come from recruitment.

I re-ran the contract test and reproduced one committed life-cycle row bit for bit (I did not run `test_determinism.mjs` or any sweep). I also refit the scaling data and dissected `cycle_outcomes.json`. The engineering is a real step up from v1. The numbers trace to the JSON. Three of the five headline readings, though, say more than the code and data support. The hop-count law's *h*-dependence is contradicted by its own data. The success metric's "arrival" half almost cannot fail. The "oracle" differs from own maps in three ways, not one. And the abstract and conclusion repeat v1's original sin in new words: "only shared medium is physical contact".

## Strengths

- **The contract test is real and it passes.** `node experiments/test_contract.mjs`: all 9 checks PASS in 64 s, with a bit-identical 360 s trace for seeds 3 and 4 and a negative control that throws. This is the right way to answer v1's critique. It fixes the code instead of rewording the paper. Keep it, and make it stricter (W2).
- **Reproducibility holds.** `v4cycle({n:20,seed:11,cond:'default'})` reproduced the committed row exactly (tSlug 68.5, tGrow 78.5, frontDist 4.7896…). Every in-text number is a macro, and I found no number in the text that disagrees with `numbers.tex` or the JSON. The BOM sums to $121.31 for core and $164.07 for core plus decentralized, matching the text.
- **Honest hedging where it matters most.** "A difference within the noise of 40 runs" (abstract) is correct. A Fisher test on 22/40 vs 28/40 is nowhere near significant. Table 3, which scores v1 and v2 against the organism and includes "no" entries, is exemplary.
- **The biology now runs in the right order.** The relay (`makeBrain` stage 1) implements threshold, delay, refractory period and first-pacemaker entrainment much as Sec. 5 describes. The two-microphone ambiguity is resolved with a turn-and-compare trick. That is a genuinely nice idea.
- **Lessons (Sec. 4.1)** is still the most useful prose for a successor. The two v2 additions keep its standard.
- **Uncapped completeness plus a spurious share (Sec. 6.3)** answers my v1 point 11 properly.

## Weaknesses

1. **[critical] The hop-count law's *h*-dependence is contradicted by the data; the R² is carried by *T*.** I refit the nine points in `generated/tab_scaling.tex` (script in `scratch-advisor/fit.py`):
   - knee ∝ h/T (the paper's form): R² = 0.886.
   - knee ∝ 1/T, ignoring *h* entirely: R² = **0.832**.
   - knee ∝ √h/T: R² = **0.996**.
   - A free log-log fit gives knee ∝ h^0.54 · T^−1.09.

   The ratio of measured to predicted knee falls monotonically with N: 1.27, 1.06, 0.97 at N = 20; 0.88, 0.79, 0.77 at N = 50; 0.72, 0.67, 0.67 at N = 100. The colour banding in Fig. 5 (right) shows the same thing. Nine points spanning only three *h* values cannot settle an exponent. Still, "the *form* of Eq. 5 is consistent with the data" (Sec. 6.4) is not what these data say. The *T*-dependence is confirmed; the linear *h* is not. Sec. 6.4's explanation ("parallel paths … need not hear from the farthest robot") is a hypothesis about exactly this misfit, and it deserves to be tested, not used as a footnote. The abstract states the law without any hedge. Its "follows a hop-count law" even differs from the site's "roughly follows" (`site/index.html:102`).

2. **[major] The sensing contract is enforced for code paths, not for channels.** The test proves that `makeBrain` reads no free globals. It does not prove the brain sees only what Table 1 lists:
   - The brain receives the whole `P` object, including `P.n`, the swarm size. Today it does not read `P.n` (I grepped every `P.*` inside the brain block), but nothing stops a future edit. "Robots do not know the swarm size" (Sec. 3) holds by convention, not by test.
   - Gossip is delivered to every *geometric* neighbor `u.nb` (`v4-relay-cycle.html:385`). It is not limited to the contacts the robot actually sensed after noise and threshold (`:356–358`). The message channel is gated by ground truth.
   - Pairing error is redrawn independently on every observation (`:358`). A wrong ID therefore flickers for one tick and averages out. The hardware failure mode named in `DESIGN.md:154` ("several start at once") gives *persistent*, *local* mis-pairings. The "1% is the number the hardware must hit" budget (Sec. 6.3, Sec. 8) comes from an error model that is probably optimistic. I did not run a persistent-error variant, so I cannot say by how much.

3. **[major] "Only shared medium is physical contact" is v1's "touch-only" in new clothes.** It appears in the abstract (`slugbot.tex:51`), the conclusion (`:350`), `README.md:5` and `AGENTS.md:9`. Yet aggregation runs entirely on sound broadcast up to 15 r. Migration is steered by a lamp every robot senses from anywhere. And the proposed gossip carrier is ESP-NOW radio (`DESIGN.md:148,154`). AGENTS.md's own house rule (`:72`) forbids exactly this kind of claim. The accurate sentence is "whose only *map-building* channel is physical contact".

4. **[major] For own maps, the "arrived" half of the success test almost cannot fail.** A robot flags itself at-site when its intensity reading is ≥ 0.5. With `I = 1/(1+(d/siteR)^4)` (`:361`), that means d ≤ 5 r, within 3% noise. Culmination requires such a robot in the map. Success then asks whether the closest body robot is within `siteR` = 5 r (`jobs.mjs:159`). These are the same threshold twice. In `cycle_outcomes.json`, own maps had 37 culminations and 34 "arrivals". The 3 misses sit at 5.0–5.06 r, which is sensor noise. More telling: own-map success equals `culminatedFrac ≥ 0.5` in **all 40 runs** (22 = 22). The metric is in effect "did half the swarm culminate". That is not dishonest, but the paper should say so. It also makes "failures are mostly recruitment" close to true by construction (W6). v1's sin was a metric that could not fail. In v2, one of the two clauses cannot fail.

5. **[major] The oracle differs from own maps in three ways, so "maps steer as well as an oracle" is under-controlled.** With `obs.oracle` set, the robot gets the true COM and size (`:247`). Culmination is triggered by the true COM within 5 r of the lamp rather than a lit robot within 4 r (`:251`). And the lost-robot fallback is disabled (`:243`, `&&!obs.oracle`). The third difference contaminates Table 2. At N = 10, only **81%** of own-map robots are still slug at the end, against 100% for the oracle (`stillSlug` in `slug_maps_vs_oracle.json`, which Table 2 does not report). `v4slug` measures L/W and speed over *all* robots, including the ones that left and are wandering (`jobs.mjs:56`). So the N = 10 own-map "L/W 3.84 ± 1.52" partly measures wanderers, not "a map that lags behind reality lets the rear string out" (Sec. 6.2). Per-seed L/W runs from 1.8 to 7.6. The speed claim holds at N = 20 and 50 for a preformed slug on a straight 50 s run toward a distant lamp. The abstract, intro bullet and conclusion generalize it to steering in the life cycle, which the data do not test.

6. **[major] "Failures are mostly recruitment, not maps" is weaker than stated.** Of 18 own-map failures, 12 were low-culmination only. The other 6 included 3 runs that never culminated, and the oracle never fails to culminate (0 of 40). Given W4 and W5, the clean comparison is culminated share: 46% on own maps vs 55% with the oracle (`numbers.tex`). Joined share is identical (64% vs 64%). So roughly 9 points of the swarm are lost *after* joining on own maps. That loss is a map effect, and the paper never names it.

7. **[minor] Trend claims from 10 seeds per cell.** "Success falls with swarm size, from 70% at N=35 to 40% at N=80" (Sec. 7) starts at the convenient cell. N = 20 is 60%. The 0.5 Hz row reads 70/20/70/20, which shows what 10-seed binomial cells can do. Either pool or drop the trend sentence.

8. **[minor] Degenerate cases pass silently.** Run N = 80, seed 88 "succeeds" under both own maps and oracle with `tSlug = null`: no ≥3-robot slug was ever detected. Success does not require migration. Separately, slowcomms has a `migSpeed` of 32.4 (wheel speeds), an artifact of the `max(1, …)` denominator (`jobs.mjs:157`).

9. **[minor] Fig. 6.** The legend covers the N = 20 bars in the Success panel. Success bars carry no CIs, although the text quotes CIs. The right panel shows W4 graphically, with own-map points pressed against the dashed line, but the caption calls it "by design" without saying it also decides the metric.

10. **[minor] Gauss–Seidel residual for K = 4** is still unreported. RESPONSE.md marks it "Partly" for v1 item 11, which is fine, but it is a two-line addition to `v4maps`.

## Requests for the next version

1. Refit Eq. 5 with a free *h* exponent and report it against the 1/T-only null. Add N = 35 and 200 (or a wider range of *h* at fixed N via arena aspect) so the exponent is identifiable. Then either derive the √h, or state the law as f* ∝ g(h)/(T(1−p)) with g measured.
2. Run a three-arm oracle ablation (true COM only; true culmination trigger only; no-dropout only), or state plainly that the oracle bundles all three.
3. Report `stillSlug` in Table 2 and measure shape over slug members only, as `v4maps` already does.
4. Redefine success with a clause that can fail independently of the trigger. For example: front within 2 r of the lamp, or the culminating body ≥ 50% of N (bodyFrac ≥ 0.5 holds in 17/40 own-map runs vs 25/40 for the oracle, which is a sharper and more honest comparison). Report migration distance, and exclude runs with no migration.
5. Harden the contract test: pass the brain a frozen whitelist of parameters with no `n`; gate gossip delivery on sensed contacts; add a persistent, nearest-neighbour pairing-error model and re-derive the hardware budget.
6. Replace "only shared medium is physical contact" everywhere it appears.

## Questions for the authors

1. Did you try any functional form other than linear *h* before writing "consistent with the data"?
2. Why is the lost-robot fallback disabled under the oracle? If a robot with the true COM never gets lost, say so. If it does, the fallback should apply to both arms.
3. In how many own-map runs is the culminating body itself at least half the swarm, as opposed to half the swarm culminating anywhere?
4. What happens to map completeness and the life cycle under a 1% *persistent* pairing error?
5. Is the 9-point gap between culminated share (46%) and joined share (64%) on own maps mostly break-up during migration, or premature culmination at the disc edge?

## Red pen

**Abstract.** "only shared medium is physical contact": wrong, see W3. "follows a hop-count law": the data say the T-dependence holds and the h-dependence does not. Standard: one hedged clause per headline number, as you already do for success rates.

**Sec. 1, bullet 3.** "Maps that steer as well as an oracle": scope it to "preformed slugs, N ≥ 20, speed". A reader should never have to find the qualifier in Table 2.

**Sec. 2, "What is new here."** Good, and properly modest. Keep "a stripped-down cousin of it". Add one sentence on how your link model differs from Barooah and Hespanha (fixed length, quantized bearing). That is where a localization reviewer will push.

**Sec. 3, contract paragraph.** "If the function read the world's state, the empty context would throw." That is true only for free variables. State what the test does *not* cover: `P`, the shared memory objects, and geometric message delivery.

**Table 1.** "Touch messages … finite rate" omits the carrier. Name it (radio gated by contact pairing) and add a column for physical medium.

**Sec. 4.** Fig. 2 still comes from v1. Fine for a perspective, but now that Table 2 exists, regenerate the lag sweep in v4 so one robot model carries the whole paper.

**Sec. 5, Stream.** "That click comes from the robot upstream." The sim hands each robot the *nearest* clicker that tick (`:359`), with no echoes or overlap. Say so.

**Sec. 6.2.** "a map that lags behind reality lets the rear string out": unsupported, see W5. Report dropout first, then interpret.

**Sec. 6.3.** "A pairing error of about 1%": qualify with "i.i.d. per-tick errors". Standard: every hardware budget names the error model it came from.

**Sec. 6.4.** Replace "The *form* … is consistent" with the refit and the null model. "Nine points and five seeds are enough to see the trend" is right. The trend you can see is √h.

**Sec. 7, para 1.** Say explicitly that for own maps the arrival clause is met whenever culmination happens.

**Sec. 7, para 2.** "it is not the maps": replace with the joined-vs-culminated comparison and own the 9-point gap.

**Sec. 7, para 3.** "by design": good candour. Add "and therefore the arrival clause cannot discriminate".

**Fig. 6.** Move the legend, add Wilson CIs to the bars, and add a fourth panel showing bodyFrac.

**Sec. 8.** Clear and correctly modest about the pairing risk. Keep it.

**Sec. 9.** "Rumors are trusted blindly": excellent. That is the kind of sentence that earns trust.

**Conclusion.** It restates the two weakest claims (W1, W3, W5) as its first sentence. Lead with the contract, the relay and the recruitment finding instead. Those are solid.

**AI note.** Consistent across paper, README, CITATION.cff and site. Good.

## What would make me proud

A v3 whose headline claims each survive a hostile ablation:
- A scaling law whose exponent is measured, then explained.
- An oracle that differs from own maps in exactly one variable.
- A success metric with two clauses that can each fail.
- A contract test that would catch a brain reading `P.n` or receiving a message it never felt.

Pair that with one bench number, pairing error on two real bumpers, and this stops being a lovely sketch and becomes a paper I would send to a top venue with my name on it. You have already shown you can take criticism and fix the code rather than the wording. Do it once more, and turn the same instruments on your own favourite sentences.

## Scores
- Soundness: 3
- Significance/potential: 4
- Clarity: 4
- Reproducibility & hand-off: 5
- Fidelity to the inspiration: 4
- Practicality/buildability: 3
