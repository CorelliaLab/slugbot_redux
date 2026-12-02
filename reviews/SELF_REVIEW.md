# Self-review: Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold

*December 2, 2026 · Claude Opus 5.5 reviewers, no memory of the project*

## How this review was made

Each review was written by a separate instance of Claude Opus 5.5 started fresh, with no memory of building this project and no access to the conversation that produced it. Reviewers 1–5 worked independently and in parallel on a read-only snapshot of the whole repository at commit 769fa99 (paper, simulations, experiments, hardware, site), following a shared brief and a persona. The meta-reviewer read the repository and the five reviews afterwards. Reviews are published unedited. One caveat: the reviewers are the same model that did the implementation, so they may share its blind spots. Treat this as a rehearsal for human peer review, not a substitute.

Per-review files are in this folder; the page version is at https://corellialab.github.io/slugbot_redux/review.html. The process is described in [`SELF_REVIEW_TEMPLATE.md`](../SELF_REVIEW_TEMPLATE.md).

## Summary

| # | Reviewer | Role | Recommendation | Confidence |
| --- | --- | --- | --- | --- |
| 1 | The Advisor | Lab PI | Major revision | 4 / 5 |
| 2 | Reviewer 2 | Hostile expert | Reject | 4 / 5 |
| 3 | The Champion | Ally reviewer | Minor revision | 4 / 5 |
| 4 | The Builder | Industry engineer | Major revision | 4 / 5 |
| 5 | The Naturalist | Subject-matter expert (Dictyostelium biologist) | Minor revision | 4 / 5 |
| 6 | The Postdoc | Meta-reviewer | Major revision | 4 / 5 |

---

## 1. The Advisor (Lab PI)

*Settles for nothing but the best; red-marks everything to build an exceptional researcher.*

**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

### Summary

v2 rebuilds the slime-mold swarm around one decision function, `makeBrain()`, which receives only an observation object. A test runs that function in an empty VM context. The life cycle now runs in the organism's order: starvation, an excitable click relay with a refractory period, streams, slug onset from a map that has stopped growing, migration to a lamp, and a stalk/spore split. The paper reports four results: own-map slugs match oracle slugs on speed at N = 20 and 50; a "hop-count law" for the gossip rate (constant 0.79, R² 0.89); life-cycle success of 55% on own maps, 70% with an oracle and 5% without relay; and the claim that most failures come from recruitment.

I re-ran the contract test and reproduced one committed life-cycle row bit for bit (I did not run `test_determinism.mjs` or any sweep). I also refit the scaling data and dissected `cycle_outcomes.json`. The engineering is a real step up from v1. The numbers trace to the JSON. Three of the five headline readings, though, say more than the code and data support. The hop-count law's *h*-dependence is contradicted by its own data. The success metric's "arrival" half almost cannot fail. The "oracle" differs from own maps in three ways, not one. And the abstract and conclusion repeat v1's original sin in new words: "only shared medium is physical contact".

### Strengths

- **The contract test is real and it passes.** `node experiments/test_contract.mjs`: all 9 checks PASS in 64 s, with a bit-identical 360 s trace for seeds 3 and 4 and a negative control that throws. This is the right way to answer v1's critique. It fixes the code instead of rewording the paper. Keep it, and make it stricter (W2).
- **Reproducibility holds.** `v4cycle({n:20,seed:11,cond:'default'})` reproduced the committed row exactly (tSlug 68.5, tGrow 78.5, frontDist 4.7896…). Every in-text number is a macro, and I found no number in the text that disagrees with `numbers.tex` or the JSON. The BOM sums to $121.31 for core and $164.07 for core plus decentralized, matching the text.
- **Honest hedging where it matters most.** "A difference within the noise of 40 runs" (abstract) is correct. A Fisher test on 22/40 vs 28/40 is nowhere near significant. Table 3, which scores v1 and v2 against the organism and includes "no" entries, is exemplary.
- **The biology now runs in the right order.** The relay (`makeBrain` stage 1) implements threshold, delay, refractory period and first-pacemaker entrainment much as Sec. 5 describes. The two-microphone ambiguity is resolved with a turn-and-compare trick. That is a genuinely nice idea.
- **Lessons (Sec. 4.1)** is still the most useful prose for a successor. The two v2 additions keep its standard.
- **Uncapped completeness plus a spurious share (Sec. 6.3)** answers my v1 point 11 properly.

### Weaknesses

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

### Requests for the next version

1. Refit Eq. 5 with a free *h* exponent and report it against the 1/T-only null. Add N = 35 and 200 (or a wider range of *h* at fixed N via arena aspect) so the exponent is identifiable. Then either derive the √h, or state the law as f* ∝ g(h)/(T(1−p)) with g measured.
2. Run a three-arm oracle ablation (true COM only; true culmination trigger only; no-dropout only), or state plainly that the oracle bundles all three.
3. Report `stillSlug` in Table 2 and measure shape over slug members only, as `v4maps` already does.
4. Redefine success with a clause that can fail independently of the trigger. For example: front within 2 r of the lamp, or the culminating body ≥ 50% of N (bodyFrac ≥ 0.5 holds in 17/40 own-map runs vs 25/40 for the oracle, which is a sharper and more honest comparison). Report migration distance, and exclude runs with no migration.
5. Harden the contract test: pass the brain a frozen whitelist of parameters with no `n`; gate gossip delivery on sensed contacts; add a persistent, nearest-neighbour pairing-error model and re-derive the hardware budget.
6. Replace "only shared medium is physical contact" everywhere it appears.

### Questions for the authors

1. Did you try any functional form other than linear *h* before writing "consistent with the data"?
2. Why is the lost-robot fallback disabled under the oracle? If a robot with the true COM never gets lost, say so. If it does, the fallback should apply to both arms.
3. In how many own-map runs is the culminating body itself at least half the swarm, as opposed to half the swarm culminating anywhere?
4. What happens to map completeness and the life cycle under a 1% *persistent* pairing error?
5. Is the 9-point gap between culminated share (46%) and joined share (64%) on own maps mostly break-up during migration, or premature culmination at the disc edge?

### Red pen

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

### What would make me proud

A v3 whose headline claims each survive a hostile ablation:
- A scaling law whose exponent is measured, then explained.
- An oracle that differs from own maps in exactly one variable.
- A success metric with two clauses that can each fail.
- A contract test that would catch a brain reading `P.n` or receiving a message it never felt.

Pair that with one bench number, pairing error on two real bumpers, and this stops being a lovely sketch and becomes a paper I would send to a top venue with my name on it. You have already shown you can take criticism and fix the code rather than the wording. Do it once more, and turn the same instruments on your own favourite sentences.

### Scores
- Soundness: 3
- Significance/potential: 4
- Clarity: 4
- Reproducibility & hand-off: 5
- Fidelity to the inspiration: 4
- Practicality/buildability: 3

---

## 2. Reviewer 2 (Hostile expert)

*Brilliant, nitpicking and negative; argues for rejection, but only with true, evidenced points.*

**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

### Summary
The submission simulates wheeled robots that act out the *Dictyostelium* cycle: they feed, starve, relay acoustic clicks, stream into a mound, crawl as a "slug" toward a lamp, culminate, and scatter. Each robot estimates the slug's centre of mass (COM) from bearings to its touching neighbours, gossiped only between robots in contact. v2 adds a sensing-contract test, a "hop-count law" for the message rate the maps need, and life-cycle outcome metrics compared with an oracle.

The bookkeeping is much better than in v1. The two central scientific claims still do not hold up when tested:
- "Maps steer as well as an oracle" rests on a metric that broken maps pass, and pass better.
- The "hop-count law" is beaten by a one-parameter alternative that contradicts its form.

The robots also get a global beacon that the paper says they lack, and the "only shared medium is physical contact" framing is still false.

### Strengths
- The engineering hygiene is real. Every number is a generated macro. I re-ran `v4cycle` for N = 50, seed 11, and got the committed row exactly (success false, culminated share 0.18, front 5.1 r). `test_contract.mjs` passes all ten checks (about 60 s).
- Sec. 9 is unusually candid. It concedes toy physics, the reversed slug shape, the token stalk, and that no task is shown.
- The no-relay ablation and the use of Wilson intervals are steps in the right direction.

### Weaknesses

1. **[critical] Slug speed, the evidence for "maps steer as well as an oracle", cannot tell good maps from broken ones.** I used the `preformed()` setup from `jobs.mjs:36-45` (N = 50, seeds 11–55, speed measured as in `v4slug`) and degraded the maps on purpose:

   | Condition | Speed / wheel speed |
   | --- | --- |
   | Defaults (reproduces Table 2's 0.214) | 0.209 |
   | 20% pairing error (COM error 3.6 r per Fig. 4) | 0.228 |
   | 0.5 Hz messages | 0.271 |
   | 0.25 Hz messages, 60% loss | 0.316 |

   In the last condition the swarm ended in 4–6 components, the largest holding only 5–29 of the 50 robots. The defaults ended in 1–2 components with 44–49 robots. So the more the maps fail, the faster the "slug" scores, because the pieces outrun the whole. `v4slug` (`jobs.mjs:51-64`) never checks that the body stays together. Table 2's speed column is therefore not evidence for the abstract's and the conclusion's headline. Shape is the only column that could discriminate, and it disagrees with the oracle at N = 10 (3.84 ± 1.52 vs 2.00 ± 0.21) and at N = 20 (2.06 ± 0.40 vs 1.56 ± 0.06). `RESPONSE.md` §2 still says the comparison is "done for N = 20 and 50".

2. **[critical] The life-cycle data say the maps matter, and the paper reads them the other way.** These are paired analyses of the committed `cycle_outcomes.json`; seeds are shared across conditions, so the initial layouts match.
   - Of the 8 discordant pairs, the oracle wins 7 and own maps win 1. A McNemar exact test gives p ≈ 0.07. Treating the two arms as unpaired (Sec. 7: "within the noise") throws away most of the power.
   - Both arms recruit equally (64% joined), yet the oracle culminates 55% of the swarm and own maps 46%. Among recruited robots that is about 86% vs 72%, a loss that happens *after* recruitment.
   - The culminating body averages 0.52 N with the oracle and 0.39 N with own maps.
   - 3 of 40 own-map runs never culminate at all; no oracle run fails that way.

   "The failures have one main cause, and it is not the maps" (Sec. 7) is therefore not supported. Recruitment is a common floor that both arms share by construction, because the oracle only acts in stage 2 (`v4:363`). The maps cost a further 9–13 points on top of it.

3. **[critical] The hop-count law's form is rejected by its own nine points.** These fits use `tab_scaling.tex`:
   - A free log-log fit gives knee ∝ h^0.54 · T^−1.09. Time scales as the law says; hop distance does not.
   - The one-parameter model √h / T fits with R² = 0.996, against 0.886 for h / T. Both are fitted through the origin with the same method as `plot.py:226-230`.
   - 1/T alone already gives R² = 0.83, so h adds little.
   - The measured/predicted ratio drifts steadily with N: 1.27, 1.06, 0.97 at N = 20; 0.88, 0.79, 0.77 at N = 50; 0.72, 0.67, 0.67 at N = 100. That is a wrong exponent, not scatter around a constant.
   - The (1 − p) factor is never tested. Loss is fixed at 10% in every scaling run (`jobs.mjs:102`, `run_sweeps.mjs:361`). The loss sweep in Fig. 4 runs at 5 Hz, far above any knee.

   "The form of Eq. 5 is consistent with the data" (Sec. 6.4) should be withdrawn.

4. **[major] A hidden global beacon: the light sensor.** `observe()` (`v4:361`) returns the lamp bearing from anywhere in the arena (10° noise). It also returns intensity I = 1/(1+(d/5)⁴) with only 3% multiplicative noise, which a robot can invert to get its distance to the lamp to within about 0.75%. Every robot therefore knows its range and bearing to a fixed world landmark at all times, with no occlusion by other robots. That contradicts Sec. 3 ("Robots do not know … where the food or lamp is") and `AGENTS.md:48`.
   - The slug's direction comes entirely from this beacon (`v4:245`), not from the maps. "Maps steer" is the wrong verb: the maps supply COM and size, and the lamp steers.
   - `atSite` (`v4:200`) is a perfect "within 5 r of the lamp" detector, because I = 0.5 exactly at d = siteR.

5. **[major] "Only shared medium is physical contact" is still false** (abstract, conclusion, `AGENTS.md:9`, `site/index.html:102`). Aggregation, the stage that decides success (weakness 2), is carried by an acoustic broadcast heard 15 r away by robots that are not touching (`v4:359`). The relay ablation shows the acoustic channel is what recruits the swarm. v1 was faulted for "touch-only"; v2 renamed the title and kept the claim in the text.

6. **[major] The contract test is weaker than "proves the decision function reads nothing else" (Sec. 1).**
   - The brain receives the world's whole parameter object `P` (`v4:381`), which includes `n` (the swarm size), `aspect`, `hear`, `loss` and `pairerr`. The empty-context test cannot catch a read of `P.n`. The negative control passes `{}` for P (`test_contract.mjs:320`). I checked that the current brain does not read `P.n`, but the test does not enforce it.
   - Gossiped entries are shared JavaScript objects across robots (`v4:206`, `out.push([id,d.e,a])`), so mutation would leak between robots unnoticed.
   - Messages are delivered to every geometric neighbour within reach (`v4:385`, `u.nb`), including those below the touch threshold, and to the true neighbour even when the reported ID is wrong.
   - The encoder-noise model runs inside the brain (`v4:267`).

7. **[major] The oracle arm differs from own maps in more than the COM.**
   - Oracle robots are exempt from the give-up rule (`v4:243`, `&&!obs.oracle`).
   - They use a different arrival rule (true COM within `siteR`, `v4:251`).

   Neither is stated in Table 1 or Sec. 7, so the comparison is confounded.

8. **[major] The success criterion is close to tautological on arrival and a coin flip on the rest.**
   - Own-map culmination fires only when a robot that reads "lit" is in the map, so the front is in the disc almost by construction. `failNoArrOnlyOwn` = 0.
   - Own-map fronts pile up at 4.8–5.1 r against a 5.0 r threshold (raw `frontDist`).
   - The "half the swarm" bar sits at the median culminated share: 10 of 40 own-map runs fall in [0.4, 0.6).
   - Per-N success for 0.5 Hz messages goes 70%, 20%, 70%, 20% (Table 4), which shows how noisy 10 seeds are.
   - "Success falls with swarm size, from 70% at N = 35" skips N = 20, which is 60%.

9. **[major] Pairing error is never tested in the life cycle**, even though Sec. 6.3 names it "the named open risk". A `pairerr` condition exists (`jobs.mjs:122`) but is not in the sweep (`run_sweeps.mjs:363`). I ran it at N = 50 with 10 seeds:

   | Pairing error | Success | Mean culminated |
   | --- | --- | --- |
   | 0% (committed) | 5/10 | 40% |
   | 1% | 4/10 | 44% |
   | 5% | 2/10 | 25% (one run never culminated; up to 4 slugs) |

   So 1% looks tolerable, but the paper has no evidence either way.
   - Also, "a wrong ID usually names another member of the same body" (Sec. 6.3) is an artefact of the test. Wrong IDs are drawn uniformly from the whole swarm (`v4:358`), and in the preformed test the whole swarm *is* the body. Spurious cross-body links cannot appear there.

10. **[major] Novelty, and no function.**
    - The map is textbook relative-bearing localization (BFS plus Gauss–Seidel) over link-state flooding. The paper concedes this is "a stripped-down cousin" of that literature.
    - The aggregation is a pulse-coupled excitable relay. The related work omits the pulse-coupled-oscillator and firefly-synchronization literature in swarm robotics.
    - It also omits BEECLUST-style work (Schmickl et al.) on robots that use robot-to-robot collisions to aggregate at the brightest spot in a light field. That is the closest prior "touch-based collective seeks light" result.
    - The "combination" novelty claim is therefore an assembly of known parts. The resulting collective is strictly worse than individuals: each robot already has the lamp bearing (weakness 4) and drives at 1.6 r/s, while the slug moves at 0.21–0.33 of that and delivers under half the swarm.

11. **[minor] Toy scale and toy physics.**
    - At most 100 robots in the scaling sweep and 80 in the life cycle.
    - Hex-packed preformed slugs.
    - Bearings quantized to 45° sectors on a 60° lattice.
    - Fixed link length.
    - Overlap-resolution "physics".
    - Five seeds for the law, ten elsewhere.
    - K = 4 relaxation sweeps with no residual reported (`RESPONSE.md` §1.11).

12. **[minor] Paper and code wording drift.**
    - "A fifth of a robot's wheel speed" (Sec. 9) vs a migration speed of 0.33 in the life cycle (`migOwn`).
    - `RESPONSE.md` says "every in-text number is now a generated macro", but $121, $164, 1.4 h, "two thirds" and "a third" are typed by hand.

### Requests for the next version
1. Add a cohesion requirement (largest component ≥ 90% of N) to `v4slug`, and report the share of the swarm still in the largest component next to speed. Include degraded-map controls (my 0.25 Hz / 60% loss run should fail).
2. Report paired statistics (McNemar, paired differences in culminated share) for own maps vs oracle. Add a retention-among-recruited metric.
3. Refit the knee with free exponents. Test √h/T against h/T on held-out N (for example 35 and 150), and vary p.
4. Make the light sensor local: limited range, occlusion by robots, intensity quantized or saturating. Report how the cycle degrades. Put P under the contract, either by passing only brain-side parameters or by freezing a whitelist.
5. Make the oracle arm identical except for COM and size.
6. Add pairing error at 1, 2 and 5% to the life-cycle sweep, with wrong IDs drawn from nearby robots rather than the whole swarm.
7. Sweep the success thresholds (front radius 3–7 r, culminated share 0.3–0.7) and show the conclusions survive.
8. Cite and position against BEECLUST and the pulse-coupled-oscillator swarm literature.

### Questions for the authors
1. Why is speed over the whole swarm, with no cohesion check, an adequate measure of steering?
2. Given 7:1 discordant pairs, on what basis does the conclusion state equivalence with the oracle?
3. Does any combination of data support exponent 1 on h over 0.5?
4. Robots can recover their distance to the lamp from intensity. In what sense do they "not know where the lamp is"?
5. Why was the `pairerr` cycle condition written and then left out of the sweep?
6. Why is the oracle exempt from the give-up rule?

### Why this should not be accepted
1. **The headline equivalence claim is unfalsifiable as measured.** Deliberately broken maps "beat" the oracle on speed (weakness 1). The one discriminating column, shape, fails at small N.
2. **The life-cycle data contradict the stated diagnosis.** The maps lose 9–13 points of the swarm after recruitment, and the paired comparison leans 7:1 toward the oracle (weakness 2).
3. **The "law" has the wrong exponent on its only spatial variable**, and its loss term is untested (weakness 3). What remains is "knee ∝ 1/T", which is close to trivial.
4. **The decentralization story leans on a global beacon and an acoustic broadcast** that the framing denies (weaknesses 4–5). Strip those out and it is unclear any of the cycle survives.
5. **No novelty in the components and no function in the whole.** The collective is slower and less complete than individual phototaxis with the sensor the robots already have (weakness 10).
6. **Hardware is unbuilt**, and the one risk it names (pairing error) was never put through the life cycle (weakness 9).

As a perspective it hands off a well-organised repository. The ideas it hands off are a known localization scheme and an excitable relay, on top of a light sensor that solves the navigation problem alone.

### What it would take to change my mind
- A cohesion-gated slug metric under which degraded maps fail and own maps still match the oracle at N = 10, 20 and 50.
- Paired life-cycle statistics showing no post-recruitment loss from own maps, or an honest restatement that the maps cost about 10 points.
- A scaling law whose exponents survive held-out N and varied p.
- The full cycle working with a local, occludable light sensor and with ≥ 1% pairing error, under a contract test that also guards P.
- One task where the collective beats a lone robot given the same sensors.

### Scores
- Soundness: 2
- Significance/potential: 2
- Clarity: 4
- Reproducibility & hand-off: 4
- Fidelity to the inspiration: 2
- Practicality/buildability: 2

---

## 3. The Champion (Ally reviewer)

*Objective, but wants good work accepted; names what's strong and the smallest fixes that pass review.*

**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

### Summary

The perspective asks how much of the *Dictyostelium* life cycle a swarm can reproduce when its only shared medium is physical contact. Version 2 rebuilds the v1 work around a sensing contract. All robot logic sits in one function, `makeBrain()` (`sims/v4-relay-cycle.html:119–272`), which sees only an observation object, and `experiments/test_contract.mjs` runs that function in an empty VM context and checks that the run is bit-identical. Starvation now triggers an excitable click relay with a refractory period and a first-pacemaker rule. Robots stream into mounds, each robot builds a private map of its body from contact lists gossiped only between touching robots, slugs form when a robot's own map stops growing, and the slug follows a lamp, culminates and splits into stalk and spores. The paper makes three quantitative claims: own-map slugs match an oracle on speed (Table 2); the message rate needed follows a hop-count law (Eq. 5, slope 0.79, R² 0.89); and full life cycles succeed in 55% of runs on own maps vs 70% with an oracle vs 5% without relay, with failures "mostly recruitment, not maps".

I re-ran the contract test, recomputed the statistics from the committed JSON, and made small instrumented runs on a scratch copy. The core idea, the contract and the reproducibility all hold up. Two of the headline interpretations do not hold as worded: the failure attribution and the linear-in-h form of the law. Both can be fixed by rewording and adding one metric, and in both cases the corrected story is more interesting than the current one.

### Strengths

- **The contract is now enforced in code, not just in the prose.** I ran `node experiments/test_contract.mjs` and all checks passed in 52 s: the isolated brain reproduces the in-page run exactly on two seeds, every stage is visited, no oracle data appears while the oracle is off, the observation keys are whitelisted, and the negative control throws. Reading `observe()` (`v4:354–364`) confirms that the brain receives only what Table 1 lists. This is the most direct answer possible to v1's main criticism.
- **The failure metrics are real and the paper reports failure.** The success test (`jobs.mjs` `v4cycle`) uses ground truth and can fail. No relay drops success to 2/40. The paper reports 55%, not "every run completed".
- **The numbers trace exactly to the results.** From `cycle_outcomes.json` I counted 22/40 own-map, 28/40 oracle, 18/40 at 0.5 Hz and 2/40 without relay, matching `numbers.tex`. The scaling R² in `plot.py:227–230` is the honest *centred* R² for a fit through the origin, not the inflated uncentred version.
- **Biology now runs in the right order.** The relay has threshold, delay, refractory period and entrainment by the first pacemaker. The front/back ambiguity of the two microphones is resolved by turning and comparing on the next pulse (`v4:225–228`), a neat embodied trick. Table 3 scores v1 and v2 honestly, with "no" where the answer is no.
- **The v1 reviews were taken seriously.** RESPONSE.md answers each point. The v1 Champion's own-map vs oracle slug check became Table 2, and the provenance of Fig. 2 is now in both the text and the caption.

### Weaknesses

1. **[major] "Most failures come from recruitment, not maps" (abstract, Sec. 7, Conclusion) is not supported at the run level, and part of the failure count is a cycle-accounting artifact.**
   - From the committed JSON: 13 of the 18 failed own-map runs had at least half the swarm join a slug (`joinedFrac ≥ 0.5`) but fewer than half culminate. Across all own-map runs, mean joined is 64% and mean culminated 46%, a gap of 19 points. For the oracle the gap is 9 points. Recruitment caps the outcome, but most of the loss happens *between joining and culminating*, and that loss is twice as large on own maps.
   - Instrumented traces (my `diag.mjs`, stage counts every 5 s) show two mechanisms.
     - (a) Premature partial culmination. In N=50, seed 22, 5 front robots enter stage 3 at t≈75 s while 20–25 slug robots stay in stage 2. The culmination trigger is "a lit robot within 4 r of *my map's* COM" (`v4:251`), so robots at the front with partial maps can fire on their own. That is a map effect.
     - (b) Rumor relabelling. The adoption rule `if(m.maxSk>m.sk&&m.maxSk%5>=2)setStage(...)` (`v4:208`) lets one robot that dropped out, re-entered cycle 2 and turned slug again push κ=12 onto the whole slug. In N=80, seed 77, 44 slug robots jump from cycle 1 to cycle 2 at t≈130 s. `v4cycle` counts only `u.m.cycle === 1` (`jobs.mjs`, `c1`) and stops 10 s after the first spore, so those robots never count as culminated.
   - When I ignore cycle labels and count robots that ever entered stage 3 within 12 r of the lamp in 400 s (a loose upper bound that also includes later re-aggregations), 11 of the 18 failures reach at least 50%. The cycle-1 accounting reports 0–46% for the same runs. I did not re-run the full sweep, so I can't give a corrected success rate. The current attribution is still not safe.
2. **[major] The data support knee ∝ 1/T strongly, but the hop-count (linear in h) part of the law only weakly.** I refit the nine points in `tab_scaling.tex`:

   | Model | R² |
   | --- | --- |
   | h/(2T(1−p)), as in the paper | 0.886 |
   | 1/T alone, no h at all | 0.832 |
   | √h/T | 0.996 |

   An unconstrained log-log fit gives knee ∝ h^0.54 · T^−1.09. Knee·T is about 2.6, 3.6 and 4.6 for h ≈ 4.4, 8 and 12. That is clearly sublinear in h, which is the "parallel paths" explanation the paper already offers in Sec. 6.4. The √h fit is post hoc, on 9 points and 5 seeds, so I do not claim it is the law. It does show that the R² of 0.89 mostly reflects the 1/T dependence, which is the design choice that entries expire.
3. **[major] The oracle comparison in the life cycle changes more than the COM, and the success threshold sits on the own-map distribution's mode.**
   - The oracle also replaces the culmination trigger with the true distance from the body COM to the lamp (`obs.oracle.site<P.siteR`, `v4:251`) and turns off the lost-robot revert (`v4:243`, `!obs.oracle`). Sec. 7 says the first part in words, but "55% vs 70%" is then not a clean test of maps vs truth.
   - On arrival alone, own maps reach the disc in 34/40 runs and the oracle in 40/40 (Fisher exact p ≈ 0.026, my computation). The success difference (22 vs 28) has p ≈ 0.25, so "within the noise" is correct for success but not for arrival.
   - Own-map front distances cluster at 4.8–5.1 r against a 5.0 r threshold. Success at front ≤ 4.5 r would be 17/40 on own maps and 3/40 at 0.5 Hz, compared with 22 and 18 at 5.0 r. The oracle stays at 28 at every threshold.
   - The abstract's "slugs move as fast as with an oracle" is properly scoped to Table 2 (preformed slugs) and holds there. The contribution claim "maps steer as well as an oracle" (Sec. 1) is broader than that evidence.
4. **[minor] Pairing error: the experiment cannot show what the text infers.** A wrong ID is drawn from the whole swarm (`v4:358`), and in the preformed-slug experiment every robot is in the body. So "a wrong ID usually names another member of the same body" (Sec. 6.3) is *always* true in the experiment and says nothing about life cycles with several bodies. `jobs.mjs` defines `pairerr` and `lossy` cycle conditions, but no reported results use them.
5. **[minor] Range of the light sensor.** `observe()` gives the lamp bearing from anywhere in the arena (`v4:361`). HOW_TO_REVIEW §3 flags this, but Table 1 does not. One phrase in the table ("unlimited range") would close it.
6. **[minor] Per-cell noise in Table 4.** The 0.5 Hz rows go 70/20/70/20% across N. That is expected with 10 runs per cell (95% CI about ±30 points), but the text quotes per-N trends for own maps (70% → 40%) without that caveat.

### Requests for the next version

1. Add a "joined but did not culminate" column. Fix the cycle accounting: track each robot from its first slug onward, or count culmination in any cycle within the run. Then re-run `cycle`.
2. Make rumor adoption robust to cycle jumps, for example by accepting a higher cycle only from robots in the same stage or only through a local quorum. This is open question 6, and it already affects the metrics.
3. Report the 1/T-only baseline and a free-exponent fit next to Eq. 5. If budget allows, add N = 200 to pin down the h exponent.
4. Separate "oracle COM" from "oracle arrival" as two conditions. Report arrival separately and plot success against the disc threshold.
5. Run and report the `pairerr` cycle condition that already exists in `jobs.mjs`.

### Questions for the authors

1. Was the rumor relabelling (`v4:208`) seen during development? How many cycle-1 robots in the committed runs end the run in cycle ≥ 2 while still slug?
2. In the own-map runs where only a small front group culminates (e.g. N=50 seed 22), what is the culminating robots' own-map size compared with the body size? This would separate "partial map" from "rumor" as the cause.
3. Is the 4 r arrival distance tuned? Because it is below the 5 r disc radius, the own-map front lands right on the success edge.
4. Do you read the sublinear h dependence as parallel paths (news reaching a robot by many routes), or as the 90% completeness criterion forgiving the farthest robots? An N=200 point at T=4 would tell them apart.

### The case for acceptance

This is the kind of work a perspective is for: an unusual constraint turned into a concrete, runnable, falsifiable system. The paper undersells three things.

First, **the body is the network and the network builds the map.** Each robot's private map of the collective is built only from what passes through physical contact, in a shared compass frame, which turns network localization into a linear least-squares problem. That is new in the swarm setting and can be checked: Table 2 shows that a robot steering on its own gossip-built map moves the slug as fast as the true COM does at N=20 and 50. Other work aggregates by touch or by line of sight; here the touch is also the measurement and the communication channel.

Second, **the contract-as-test is a methodological contribution in its own right.** Running the policy in an empty VM context and requiring bit-identical replay is a cheap, general way to prove a swarm sim does not leak global state. Most swarm-simulation papers make that claim on trust, and this test would transfer to them.

Third, **the corrected scaling result is cleaner than the one claimed.** Knee ∝ 1/T is close to exact (R² 0.83 from 1/T alone, with a stable constant across N). Read with a √h-like term, the residual h dependence is a hypothesis about redundant paths in contact graphs, and it hands a theorist something to explain. Even my criticism in W1 is good news for the project: the main failure modes I found are local and fixable (partial-map culmination and rumor relabelling), not a ceiling set by recruitment. The repository is in a state where a reader, or an agent, can test that in an afternoon. I did, on modest compute, from the files as shipped.

### Fixes that get this over the line

1. **Reword the failure claim (abstract, Sec. 7, Conclusion).** Replace "most failures come from recruitment, not maps" with something like: "about a third of the swarm is never recruited, and a further fifth joins a slug but does not culminate — about twice the loss seen with an oracle; we trace part of this to front robots culminating on partial maps and to stage rumors that relabel the cycle." This needs no compute. If time allows, add the joined-vs-culminated column, which is already in the JSON.
2. **Restate Eq. 5 as "knee ∝ 1/T, rising sublinearly with hop count".** Give the 1/T-only R² (0.83) beside the 0.89, and either keep h/(2T(1−p)) as a conservative budget (it overestimates for large N) or report the free exponent. All of this can be computed in `plot.py` from the existing JSON.
3. **Scope "maps steer as well as an oracle" to preformed slugs** in Sec. 1's contribution list. In Sec. 7, state that the oracle also uses the true distance to the lamp, and quote arrival (34/40 vs 40/40) alongside success.
4. **Make the cycle accounting robust to the rumor jump at `v4:208`** (a one-line guard on the cycle number, or counting any-cycle culmination), and re-run `cycle` once. This is the one fix that needs compute (about the cost of the cycle sweep), and it may raise the own-map success rate.
5. **Add "unlimited range" to the light row of Table 1.**

### Scores
- Soundness: 3
- Significance/potential: 4
- Clarity: 4
- Reproducibility & hand-off: 5
- Fidelity to the inspiration: 3
- Practicality/buildability: 3

---

## 4. The Builder (Industry engineer)

*Doesn't care about acceptance; asks whether it will work in the real world, and where it could pay off.*

**Reviewer:** The Builder (industry engineer: small mobile robots, embedded firmware, consumer hardware, low-cost sensors) · **Recommendation:** Major revision · **Confidence:** 4 / 5

### Summary
v2 swaps v1's oracle-driven life cycle for a decentralized one. Robots starve, relay click pulses, stream into a mound, gossip touch-contact lists into private maps, crawl as a slug toward a lamp, then culminate and scatter. All robot logic sits in `makeBrain()` and sees only `observe()`. The hardware (`hardware/DESIGN.md`, `bom.csv`) is the same 200 mm mecanum, ESP32-S3, Velostat-ring robot, now with the v1 errata fixed, plus a $43 add-on (IMU, two mics, buzzer, light and floor sensors) for the decentralized build.

My test is simple: if I hand this repo to a firmware engineer and a tech, does the sim's robot match the robot they can build? For the touch skin, the answer is now mostly yes, and I checked that by stressing the sim. For three other channels the sim gives the robot something the hardware cannot easily deliver: the click relay (heard while driving), the light sensor (bearing at any range) and the compass (a shared zero at power-up). The ESP-NOW airtime claim also doesn't hold for a 50-robot slug. None of this kills the idea, but the decentralized build is not yet ready for hardware.

### Strengths
- **The BOM sums are right.** Per variant from `bom.csv`: core $121.31, decentralized add-on $42.76, so $164.07 per decentralized robot, which matches `DESIGN.md:3` and paper Sec. 8. Every qty × unit = line row checks out (script in my scratch dir).
- **The v1 hardware errata are actually fixed.** The pin table (`DESIGN.md` Wiring) has no conflicts I can find. It avoids the strapping pins (0/3/45/46), USB (19/20), octal PSRAM (35–37) and console (43/44). The touch mux is on ADC1 (GPIO1). The buzzer takes whichever of 38/48 is free. All four encoders keep quadrature through the MCP23008 move. With 8 touch + battery + 5 light/floor channels the 16-channel mux is full at 14, with 2 spare. The power table now adds up: 3.6 + 1.6/0.9 = 5.38 W, and 7.4 Wh / 5.4 W = 1.37 h, both honestly marked unmeasured. The tag is now 60–80 mm, and the battery now needs a protection circuit.
- **The touch skin finally matches the BOM**, and the rules survive a harsher skin. Default skin is 0.08 r ≈ 8 mm (`v4-relay-cycle.html:279`). I made touch worse and reran the life cycle at N=20 over the paper's 10 seeds. Baseline reproduced at 6/10 (committed `succOwnNTwenty` = 60%). A 4× higher contact threshold (`tthr` 0.4) gave 8/10. Adding 3× the noise (`tnoise` 0.15) gave 6/10. A 5 mm skin gave 7/10. Fully pushable braked robots (`brake` 1) gave 8/10. Given how much I worried about Velostat in v1, this is the best news in the repo: the rules only need a rough "touched or not".
- **The cycle is short enough to demo.** Slug onset is about 55–85 s and spores come at about 90 s at N=20 (my reruns, `tSlug`/`tSpore`). On a ~1.4 h pack that is dozens of cycles per charge.
- The **sense / brain / physics split** with a contract test is exactly what a C++ port needs. `DESIGN.md` Firmware says the recorded observations replay against the port. That is the right way to do sim-to-firmware.

### Weaknesses

1. **[critical] The click relay only works if robots hear while driving, and the hardware plan says they can't.** `DESIGN.md:114` says to "run click detection while the wheels are stopped or slow; the sim's relay only needs a robot to listen between moves." The sim never stops to listen. `observe()` hands every robot the nearest click within `hear` = 15 r, with 10° bearing noise, regardless of speed (`v4-relay-cycle.html:359`), and streaming robots drive at full `v`. I made robots deaf above 0.3 r/s (≈30 mm/s, a world-side change in `observe()` in a scratch copy only) and ran N=20 over 10 seeds. Success fell from **6/10 to 2/10**. Joined share fell from 0.64 to 0.15. Slug onset moved from about 70 s to 316–655 s, or never (6 of 10 seeds formed no slug at all). So the relay as written depends on hearing while moving through brushed-motor and roller noise, which no one has shown is possible. Either show it on the bench or add a stop-and-listen duty cycle to the brain and re-measure.

2. **[major] The light sensor gives a perfect bearing at any distance.** `observe()` returns lamp bearing ±10° anywhere in the arena (`:361`). Intensity falls as 1/(1+(d/5r)^4), yet the bearing never gets worse. At N=50 the arena is about 8.5 × 5.3 m (area = 90 r² per robot, `:345`). Four phototransistors on a cap will not get a 10° bearing on a lamp 6 m away under room lights. I cut the light off beyond 3 × `siteR` (1.5 m). Success went from 6/10 to 4/10 (N=20) and from 7/10 to 6/10 (N=35). That looks tolerable until you see why. When there's no reading, the slug falls back to heading `[1,0]` (`:245`). Every robot's compass starts at zero (`yb:0`, `:348`) and the lamp is always placed on +x (`:349`), so the fallback points at the lamp. When I flipped the fallback to `[-1,0]`, the same range-limited runs went to **1/10 (N=20) and 0/10 (N=35)**. It's harmless at full range, because the fallback is never used. But any study of realistic light range is flattered by a hidden pointer to the lamp. Model range or SNR, and make the fallback carry no information.

3. **[major] Every compass shares a perfect zero at power-up.** `yb` starts at 0 for every robot (`:348`) and only random-walks after that. Maps put neighbors in a common frame using compass bearings, so they need that shared "north". A BNO085 game rotation vector has an arbitrary zero at boot. Its magnetometer is unreliable on a steel-reinforced floor next to four motors. With a ±10° hand-aligned start (5 seeds, 50-robot slug, `v4maps`), COM error went from 0.95 to 1.23 r: tolerable. With an arbitrary start, the spurious share went from 7% to 25%, map error from 0.75 to 3.8 r and COM error to 2.0 r. Neither `DESIGN.md` nor Table 1 mentions an alignment step. This is a one-line fix in the build plan (an alignment jig at boot, or a shared heading reference), but it has to be written down. The v1 question on this was never answered in `RESPONSE.md`.

4. **[major] The ESP-NOW throughput claim ignores the shared air.** `DESIGN.md:148` calls the gossip load "well within ESP-NOW's throughput". The sim counts 10.75 kB/s per robot at 5 Hz (`maps_vs_comms.json`, `mhz`=5). That is per robot, and every robot within radio range shares one 2.4 GHz channel. Fifty robots come to about 540 kB/s ≈ 4.3 Mbit/s of payload. The sim's count is per touching neighbor (`:206`, `bytes+=n*…`), so broadcasting once instead divides it by the contact count. With my estimate of 4–6 contacts in a packed slug, that is still about 0.7–1.1 Mbit/s, roughly the whole ESP-NOW default 1 Mbit/s PHY before headers, collisions and Wi-Fi neighbors. Broadcast ESP-NOW has no ACK, so the sim's flat 10% loss is optimistic under that congestion. Fixes: run at 1–2 Hz (the N=50, T=4 s knee is 0.90 Hz, so 1 Hz is marginal), send deltas, and raise the ESP-NOW PHY rate. Say all of this in the doc.

5. **[major] The pairing-error budget is set on the wrong metric, and the error model doesn't match how hardware fails.** The paper says "about 1% is the number the hardware has to hit" (Sec. 6.3, `slugbot.tex:261`), based on COM error. But `jobs.mjs:122` defines a `pairerr` life-cycle condition that `run_sweeps.mjs:37` never runs. I ran it. At 5% pairing error, success was **8/10 at both N=20 and N=35**, against 6/10 and 7/10 with none. The life cycle tolerates 5×, which is good news for the cheap radio route, and the paper should say so. The model itself also matters. The sim redraws a uniformly random swarm-wide ID on every 120 Hz tick (`:358`). Real pairing confuses *nearby* robots and stays wrong for the life of the contact. I made errors persistent and drawn from robots within 4.5 r. That was actually *gentler* on maps (COM error at 5% fell from 2.63 to 1.46 r, 5 seeds), but N=35 life-cycle success was 4/10 against 7/10 baseline. That is within 10-seed noise, so I can't call it either way. Also, gossip still reaches the *true* neighbors when the ID is wrong (`:385` routes on `u.nb`), whereas a real addressed radio message would go to the wrong robot. And "a wrong ID usually names another member of the same body" is true only because the maps test has one body that contains the whole swarm.

6. **[minor] Arena sizes are gym-scale, and the headline pools them.** The 55%/70%/5% headline averages N = 20, 35, 50 and 80. N=80 needs a 10.7 × 6.7 m floor, plus 80 × $164 ≈ $13k in robots and about 20–27 chargers (by `DESIGN.md:76`'s one per 3–4). The build plan targets 10–20 robots. I ran N=10 myself (not in the committed results): 7/10 success, but in 3 seeds the slug formed only after 170–580 s, and 2 seeds formed none. Report N=10 and N=20 separately as "what your first build will see". For the camera build, a 1080p webcam over an 8.5 m arena gives about 4.4 mm/px, so a 70 mm tag is about 16 px, which is marginal. The tag fix only holds up to about N=20.

7. **[minor] Still no robot mass or push force**, which was v1 question 1. The 0.1 force threshold and the pushability guess (`brake` 0.25) can't be grounded without them. My runs suggest they don't matter much (Strengths), so just state the target and move on.

8. **[minor] BOM gaps.** The lamp (the dispersal site) is missing. Only one charger is listed (`bom.csv:26`), while the text asks for one per 3–4 robots. The optional 74AHCT125, the 470 µF bulk cap and the 100 nF snubbers aren't listed. The IR option row has no price. Eight PWM motor inputs plus a PWM buzzer exceed the S3's 8 LEDC channels unless the motors go on MCPWM; v1 raised this and the doc still doesn't say. Every mux step is an I²C write that shares the bus with the BNO085. At 200 Hz × 8–14 channels that is fine on paper but jittery. My recollection is that the BNO08x can be fussy on ESP32 I²C (I haven't verified this here), so keep a UART-RVC or SPI fallback in mind.

9. **[minor] Food "smell" has no sensor**, but the headline cycle never uses food (`v4cycle` sets `food0: 0`, `regrow: 1e9`). Say that, so nobody thinks smell is on the critical path.

### Requests for the next version
1. Model listening honestly: either deaf above a speed, or a stop-and-listen duty cycle in the brain. Rerun Fig. 6 and Table 4. (W1)
2. Give the light sensor a range or SNR limit, and remove the `[1,0]` fallback that points at the lamp. (W2)
3. Randomize the initial compass offset, or state and model the alignment procedure. (W3)
4. Report total airtime per channel, not bytes per robot. Count broadcast, not per-neighbor unicast. Fix the "well within" line. (W4)
5. Add `pairerr` to the cycle sweep, set the hardware budget on outcome rather than COM error, and add a persistent, local confusion model. (W5)
6. Report N=10 and N=20 success separately, and give the arena size beside each N. (W6)
7. Robot mass, a complete shared BOM (lamp, chargers) and a PWM peripheral plan. (W7, W8)

### Questions for the authors
- Can a robot detect a piezo click 1.5 m away, through its own motors and 10–50 others, while driving? If not, what listen duty cycle keeps the relay working?
- How does a fleet agree on "north" at boot? A jig, a magnetometer, or a beacon?
- What does a pairing error of 5% vs 20% do to *success*, rather than COM error?
- Would you accept dropping the touch gating of gossip on hardware (plain radio flood) if it's cheaper and works better? If not, why is touch gating essential to the claim?

### Will it fly?
| Item | Verdict | Notes |
| --- | --- | --- |
| BOM / cost | **Flies** | $121 / $164 verified. Real cash is +20% for shipping and spares. Add the lamp and 2–3 extra chargers. |
| ESP32-S3 + pin plan | **Flies** | No conflicts found. Put the motors on MCPWM. Expect some mux-over-I²C jitter. |
| N20 + mecanum + DRV8833 | **Flies** | Speed headroom is fine. The sim is insensitive to pushability (brake 0.25 → 1: 6/10 → 8/10), so mecanum slip is not the risk I thought. |
| Power | **Flies on paper** | 1.4 h / 50 min, unmeasured. Check that the pack's continuous discharge covers about 1.3 A when pushing, plus stall spikes. |
| Velostat skin | **Flies for this rule set** | The rules tolerate 4× threshold and 3× noise. Bench drift is still unknown. Keep the microswitch fallback. |
| Contact pairing (radio) | **Probably flies** | The cycle tolerated 5% random error. This is no longer the main risk. Still measure it on persistent contacts. |
| Click relay (2 × INMP441 + piezo) | **Doesn't fly as simulated** | W1. Hearing while driving is assumed; stop-and-listen is untested and the relay collapses without it. |
| Light sensor (4 phototransistors) | **Shaky** | W2. Fine within a meter or two of a bright lamp. Beyond that, use a modulated IR beacon (lock-in detection) instead of a plain lamp. |
| Compass (BNO085) | **Flies with a jig** | W3. Needs a common zero at boot. Gyro drift at the sim's 0.5°/√s is plausible for a short run. |
| ESP-NOW gossip | **Flies at 10–20 robots, chokes at 50+** | W4. Use deltas, 1–2 Hz and a higher PHY rate. |
| Camera oracle | **Flies to about N=20** | The tag gets marginal above an 8 m arena. |
| Floor/food sensor | **Flies** | Reflectance on tape patches is easy, and it isn't on the headline path anyway. |

**Bottom line:** the camera-assisted build of 10–20 robots can be built now. The decentralized build is blocked by sound and light assumptions, not by touch, so it should be retired on the bench first.

### Where this could make money or make noise
1. **Science-museum or gallery installation.** This is the closest, with the strongest viral potential. A 90-second starve-pulse-stream-crawl-scatter loop with clicking, glowing pucks is made for video, and visitors can shove robots safely. *Missing:* auto-docking charge (make "spores go home" the charging step), sealed shells, a dead-robot-as-obstacle mode, and reliable sound in a noisy hall (W1). Swap the clicks for IR or light pulses there.
2. **Classroom kit for emergent behavior and biology.** The browser sims are the curriculum, and the $121 unit fits a classroom budget. *Missing:* a carrier PCB, a snap-fit chassis and a block-coding layer over the behavior core.
3. **Research platform for dense-contact swarms.** Few lab swarms are built around touching. *Missing:* the bench data (open question 2) and the C++ port with replay.
4. **Industrial cooperative pushing / search in clutter.** A pitch slide, not a roadmap, until there is a task where the collective wins (open question 8).

### Small additions with big payoff
1. **Stop-and-listen in the brain** (or relay by modulated IR/LED flashes instead of sound). One parameter, and it removes the biggest sim-to-hardware gap.
2. **A modulated IR beacon as the "lamp"** plus a lock-in on the phototransistors. That costs pennies and gives a bearing at room scale under room lighting.
3. **A boot jig**: a printed strip that lines all robots up to a common heading.
4. **One bench video**: one robot driving at full speed while another clicks 1.5 m away, with the detector output overlaid. If that works, W1 goes away.
5. **A `pairerr` and N=10 row in the cycle table.** These runs are free, and the results are good news for builders.
6. **A carrier PCB and dock** (still open from v1). That is what makes 20 units believable.

### Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness | 3 |
| Significance / potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | n/a |
| Practicality / buildability | 3 |

*Reproduction notes: all runs used a copy at `scratch-builder/repo`. Modified sims (world-side `observe()` or init changes, plus one brain fallback flip for W2) are in `scratch-builder/var_*`. Seeds are 11–110 for cycles and 11–55 for maps. The baselines reproduced the committed numbers (N=20: 6/10; N=35: 7/10).*

---

## 5. The Naturalist (Subject-matter expert (Dictyostelium biologist))

*Checks fidelity to the real slime mold and suggests biology worth borrowing.*

**Reviewer:** The Naturalist · **Recommendation:** Minor revision · **Confidence:** 4 / 5

### Summary
I reviewed v1 as a *Dictyostelium* developmental biologist. My main complaints were that the cycle ran backwards (food triggered aggregation, the slug went to "a second food"), that the "relay" had no refractoriness and so no waves, and that every robot stayed identical. v2 answers most of this in code, not just in wording. Starvation now makes robots competent. Competent robots relay clicks with a delay and a refractory period. Spontaneous firing produces pacemakers. The slug turns phototactic toward a lamp. Slug onset no longer uses N. The front 20% stay behind as a "stalk." I read the brain (`sims/v4-relay-cycle.html:119–272`) line by line against the paper's Sec. 5 and Table 3, reran 21 life cycles, and tallied robot states over time in three of them. Seed 11 at N = 50 reproduced its committed row exactly. The biology is now recognisably right in order and broadly right in mechanism, and I enjoyed seeing it. There are three places where the organism could still help, and two places where the response letter claims more than the code does. The most useful finding for the authors is this: the "recruitment" failure the paper blames for most lost runs looks partly like a timing artefact, because the mound declares itself a slug after less than two wave periods. In the organism, aggregation lasts many waves, and the tip keeps signalling after it.

### Strengths
- **The order of the cycle is now correct.** Hunger rises without food, and competence starts at a threshold (`v4:213–214`). A starving robot that smells food goes back to feeding (`v4:218`). This is a fair analogue of the fact that early-developing cells can still be returned to growth by food. The intro paragraph (`slugbot.tex:58`) is accurate and well cited (Tomchik & Devreotes 1981; Gregor et al. 2010; Kessin 2001; `refs.bib:5–19, 259–265`).
- **The refractory period does real biological work.** A robot takes its bearing only from the first click it hears while non-refractory (`v4:221–228`), and it ignores the click its downstream neighbour emits 0.3 s later. This is the robot's version of how cells avoid the "back of the wave" problem: adaptation stops amoebae from reversing as the wave passes. I am not sure the authors noticed they had built it. It deserves a sentence.
- **Pacemakers arise by stochastic spontaneous firing.** Competent robots fire on a random 12–36 s timer, and that timer is reset by any wave they relay (`v4:229–230`, `slugbot.tex:170`). This is close to Gregor et al.'s picture: sporadic firing becomes collective pulsing, with no dedicated leader cells.
- **The no-relay ablation is the right biological experiment.** Without relay, only robots within earshot are recruited (joined 36% vs 64%, `tab_cycle.tex`). That is exactly why the organism relays: one cell's cAMP pulse reaches a few cell lengths, and relay carries it across a territory.
- **Phototaxis to a dispersal site, and a stalk share of about 20% at the front.** Both proportion and position match prestalk cells, and the paper calls it "a gesture" (`slugbot.tex:189`).
- **Table 3 is an honest scorecard.** It marks slug shape and interior crawling "no" and does not hide them.

### Weaknesses
1. **[major] Aggregation ends far too early relative to the wave period, and this probably drives the "recruitment" failures.** A mound robot turns slug when its map has not grown for `settleT` = 10 s (`v4:240`, `v4:278`). The pacemaker period is 6 s, so the mound closes after fewer than two waves. Each wave moves a robot about 4 s × 1.6 r/s (`chemo`, `v`), so a robot 15 r out needs several waves to arrive. In the organism, aggregation spans many waves and only ends when the tip forms. I changed only `settleT` to 30 s (scratch script calling `jobs.mjs:v4cycle`, N = 50, own maps). On the ten committed seeds (11…110), success went from 5/10 (committed) to 8/10. Mean culminated share went from 0.40 to 0.57, and mean joined share from 0.62 to 0.69. On seeds 1–8 it went from 2/8 to 5/8. Over all 18 seeds that is 13/18 against 7/18, a small sample but a consistent direction. The paper's conclusion that "the reason is recruitment and fragmentation, not the maps" (`slugbot.tex:350`) may stand, but part of that recruitment loss looks like a parameter choice, not a property of the approach.
2. **[major] Centres cannot compete, so fragmentation is built in.** Every pacemaker fires at the same `pace` = 6 s (`v4:230`). In the organism, a faster centre takes over the territory of a slower one because its waves reach and reset the slower centre first. Wave periods also shorten as aggregation proceeds. My state tallies (scratch `diag.mjs`) found 3–8 robots flagged `pace` at once between t = 120 and 160 s (seeds 11, 22 and 66). Some of these are isolated pacemakers that no wave reaches. With equal periods, territories freeze according to phase. Table 3 rates "first or fastest wins" as "partly," which is generous: first-wins is present, fastest-wins is not. Open question 3 asks exactly this. The biology answers it (Borrow #1).
3. **[major] Slugs stop signalling, and lost slugs return to feeding. Both are unlike the organism.** Stage 2 never clicks (`v4:241–252`). Once a slug leaves, latecomers can be reached only by leftover pacemakers. In seed 11, 16–23 cycle-1 robots were still in `stream` mode at t = 160–200 s while the slug had gone. In the organism, the tip continues to emit cAMP waves that propagate back through the slug and organise its movement. Separately, a slug that times out (`slugmax` = 300 s), and a robot that falls off a slug, resets to feeding in a new cycle (`v4:243`). A real slug that does not find light does not go back to vegetative growth. It eventually culminates where it is. This matters for the success metric: a slug in the organism that fails to reach the light still makes a fruiting body.
4. **[minor] The response letter says germination is gated on food, but the code does not do that.** RESPONSE.md:101 says "germination is gated by finding food in the sense that hunger resets only on food." In fact both spores (`v4:264`) and stalk robots (`v4:258`) set `m.h=0` unconditionally when they leave stage 4, so they behave as freshly fed without having eaten. Real spores stay dormant in the sorus, held by self-made germination inhibitors (discadenine is the classic one), and germinate when conditions and food allow. Real stalk cells are dead. The robot "stalk" returning after 20 s as if fed is a fine engineering choice, but please do not describe it as germination on food.
5. **[minor] The response letter says direction comes from "arrival order," but the code uses a turn-and-compare.** RESPONSE.md:96 says "Direction from arrival order is used to resolve the two-microphone ambiguity." The code turns 45° and compares the next pulse's mirror bearings (`v4:225–227`, `slugbot.tex:172`). No use is made of which ear, or which bumper sector, the pulse reached first. That was the cue I suggested in v1. The trick works, but the wording should match the code.
6. **[minor] "Streams: yes" (Table 3) is not yet shown.** Fig. 3 (`fig_waves.png`, t = 48 s) shows two ringed pacemakers, a loose cluster and scattered robots. I could not see head-to-tail chains. The rule for robots in contact is "push toward the bearing at 0.6 v" (`v4:236`). It is not "follow the robot that touched you," so nothing like cell–cell adhesion holds a stream together. Also, a wave crosses the N = 50 arena (about 85 r wide, `v4:345–346`) in roughly 6 hops × 0.3 s ≈ 2 s, against a 6 s period. The arena therefore flashes almost as one, and there are never several fronts, or spirals, in the field at once, as there are in dark-field films of aggregating fields. That does not break function, but "partly" would be the honest grade.
7. **[minor] Fate is decided by position at the end, not specified early and sorted.** Stalk or spore is decided at culmination from map position (`v4:146–150`). In the organism, prestalk and prespore fates appear in the mound, biased by each cell's history, and cells then sort, so prestalk cells collect at the tip and lead the slug. The paper is candid about this ("gesture"). I note it because Borrow #3 is cheap and useful.
8. **[minor] v1 items declined but still visible.** The slug shape (wide head) and interior braking are acknowledged in Sec. 4 and Table 3, which is the right handling for a perspective. The size–speed question (bigger slugs slower) is still open (open question 5).

### Requests for the next version
1. Re-run the cycle sweep with aggregation closed by waves, not seconds. For example, turn slug after K wave periods without map growth, with K ≥ 5, or tie the settle time to `pace`. Report whether "failures are mostly recruitment" survives. (W1)
2. Give each pacemaker a period that shortens with use or with the size of its following, and let waves reset slower centres. Report the number of slugs formed against N. (W2)
3. Let the slug's front keep pulsing, and make lost or timed-out slugs culminate where they are rather than revert to feeding. (W3)
4. Gate the return to feeding on the food sensor, and correct RESPONSE.md:96 and :101. (W4, W5)
5. Show a stream. A panel with robot trails over two or three waves would settle it. Otherwise regrade Table 3. (W6)
6. Add one sentence crediting the refractory period as the back-of-wave solution. It is a genuine match.

### Questions for the authors
1. Was `settleT` = 10 s tuned for anything (speed of the demo, the oracle comparison), or inherited? Did you sweep it?
2. Do several pacemakers ever resolve into one within a run, and if so, by what? Phase luck, or one mound absorbing another?
3. When a robot reverts from a timed-out slug to "cycle 2 feeding," does it later re-aggregate into a second, competing cycle while cycle 1 is still running? My tallies show cycle-1, -2 and -3 robots coexisting at t = 200 s (seed 11).
4. You describe stalk robots as a "landmark" for 20 s. What would a spore robot actually use that landmark for?

### What Dictyostelium actually does

| Real mechanism | What v2 (sim v4) does | Accurate? | Missing |
| --- | --- | --- | --- |
| Starvation triggers development; early cells can be reverted by food | Hunger threshold makes robots competent; food smell reverts stage 1 | Yes | A population cue (see density sensing) so starvation is collective, not per robot |
| Density sensing (conditioned-medium factor needed for cAMP signalling) | None; isolated robots become pacemakers, then give up after 10 periods | No | A quorum gate on competence (Borrow #2) |
| Stochastic firing becomes collective pulsing | Random 12–36 s spontaneous firing, reset by waves | Yes | — |
| Faster centres capture territory; period shortens during aggregation | All centres at a fixed 6 s period | No | Frequency competition (Borrow #1) |
| Relay with threshold, delay, refractory period, outward waves | 0.3 s delay, 4 s refractory, outward waves | Yes | Several wavefronts in a field at once; spirals |
| Chemotaxis on the rising phase; adaptation prevents back-of-wave reversal | Bearing from the first click only; downstream clicks ignored while refractory | Yes (nicely) | Say so in the paper |
| Streams: head-to-tail, held by cell–cell adhesion | Robots in contact push toward the bearing | Partly | Follow the robot that touched you |
| Aggregation lasts many waves; tip formation ends it | Slug after 10 s (< 2 periods) without map growth | No | Wave-counted closure (Borrow #2) |
| Tip is a persistent organiser; cAMP waves run tip-to-rear in the slug | No pulses in the slug; front is whoever faces the light | No | Pulsing tip (Borrow #1) |
| Slug shape: tapered tip; most cells crawl | Wide head; interior brakes | No (acknowledged) | Interior crawling |
| Phototaxis and thermotaxis away from the feeding zone | Every robot reads the lamp bearing | Yes | Sensing concentrated at the tip |
| Slugs that do not find light still culminate | Timed-out slugs revert to feeding | No | Culminate in place (Borrow #4) |
| Prestalk/prespore fates biased by cell history (nutrition, cell-cycle phase), sorted to tip and rear; ratio regulated (DIF) | Front 20% of own map at culmination become stalk | Partly | Early bias, sorting, regulation (Borrow #3) |
| Stalk cells die; spores dormant until conditions allow germination | Stalk returns after 20 s; spores reset hunger without food | No | Food-gated germination (Borrow #4) |

### Borrow these next
Ranked by expected payoff for the robots.

**1. Let centres compete by frequency, and let the tip keep pulsing.** Give each pacemaker a period that falls a little with every wave it sends that is answered by touch or by arrivals. A busy centre then speeds up, and a lonely one stays slow. A slow centre that is reached by a faster centre's wave relays it and loses its pacemaker flag, which the code already does (`v4:229`). So the fast centre's territory grows, and the slow one goes silent. Keep the slug's front robot or robots clicking at a modest rate during migration, as the real tip does. Latecomers still stream to the moving slug, and the pulse can also carry the head direction back through the body (a cheap version of the v1 "persistent tip" borrow). I expect this to cut both "slugs formed" and "never joined," the two failures the paper names.

**2. Close aggregation by counting waves, and gate competence on density.** Replace the 10 s settle with "no map growth over K pulses," which is self-scaling with the pacemaker period. Separately, copy conditioned-medium factor: a robot becomes competent only after it has touched, or heard clicks from, at least a few others recently. Isolated robots then stay foragers instead of becoming orphan pacemakers. That removes the corner-pacemaker problem in Sec. 4.1 at its root, not with the 10-period give-up rule.

**3. Fate bias from history, sorting, and a regulated ratio.** In the organism, nutritional state and cell-cycle phase at starvation bias which cells become prestalk. The robot translation writes itself: the robots with the lowest battery, or those that starved first, take a "prestalk" flag during aggregation. They are the ones that can least afford the journey, and the ones you would sacrifice as infrastructure. Prestalk robots obey a slightly stronger forward rule, so they sort to the front during migration and become the tip of Borrow #1. Regulate the ratio with a DIF-like local rumour: a prespore robot that sees too few prestalk entries in its map converts. This also gives each fragment of a split slug a new tip, which I asked about in v1 and which is still unanswered.

**4. Culminate in place, and germinate only on food.** If `slugmax` expires, culminate where you are; do not revert. End the spore stage only when the food sensor fires or a long dormancy elapses. Until then, a spore sits still and cheap, like a real spore under its germination inhibitors. Score success by the share of the swarm that ends in *any* fruiting body, with arrival at the lamp as a separate score. In nature, several small fruiting bodies are a normal outcome, not a failure.

**5. Interior crawling** (carried over from v1; open question 5). Let interior robots push weakly toward the tip, and test whether speed stops falling with N.

**6. Stream adhesion.** A robot in contact with a streaming robot ahead of it follows that robot's touch sector rather than its own noisy bearing. This copies head-to-tail cell–cell adhesion and should make the streams in Fig. 3 visible.

### Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness | 3 |
| Significance/potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 (seed 11 at N = 50 reproduced exactly; 21 extra runs took about 8 min) |
| Fidelity to the inspiration | 3 (up from 2 in v1) |
| Practicality/buildability | n/a |

---

## 6. The Postdoc (Meta-reviewer)

*Reviews the reviewers and turns them into a plan that lifts the next version to a serious journal.*

**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

### The short version

The five reviewers split widely: Reject (Reviewer 2), Major (Advisor, Builder), Minor (Champion, Naturalist). On the facts they mostly agree, though. All five confirm that the engineering is real. The contract test passes, committed rows reproduce bit for bit, and every number traces to JSON. All five also say, in different ways, that three of the headline readings outrun the data.

1. **The hop-count law.** The 1/T part is confirmed. The linear-in-h part is not.
2. **"Maps steer as well as an oracle".** This holds only for the speed of preformed slugs, and speed is a metric that broken maps pass more easily than good ones.
3. **"Failures are mostly recruitment, not maps".** The paired life-cycle data contradict it.

I re-ran the key checks myself and confirmed all three, with one finding stronger than any reviewer reported. A *paired* test on culminated share (not on success) shows the oracle ahead in 28 of 33 non-tied pairs, a mean gap of 9.7 points (sign test p ≈ 7×10⁻⁵). The maps cost the life cycle something real, and the paper says the opposite.

None of this sinks the perspective. The idea is good: the touch graph is both the measurement and the network, and the contract is enforced as a test. The repository is unusually honest and auditable. But the paper currently leads with its three weakest sentences. This is a Major revision because the fixes need new runs, not new wording, and one of them (the rumor-driven cycle jump) is a bug in the brain.

### Where the reviewers agree

- **The contract test and reproducibility are real.** Advisor, Reviewer 2, Champion and Naturalist each reproduced a committed row exactly. Four ran `test_contract.mjs` and saw it pass. Nobody disputes this, and it is the strongest answer to v1.
- **Hop-count law: T yes, h no.** Advisor W1, Reviewer 2 W3 and Champion W2 independently get the same refit: R² 0.886 for h/T, 0.832 for 1/T alone, 0.996 for √h/T, and a log-log fit of h^0.54·T^−1.09.
- **The oracle differs in three ways, not one.** It gets the true COM and size, a different culmination trigger, and an exemption from the give-up rule. Advisor W5, Reviewer 2 W7 and Champion W3 all name the same two lines (`v4:243`, `v4:251`).
- **The success metric is soft.** For own maps, the arrival clause is the culmination trigger counted a second time, and fronts cluster at the 5 r edge (Advisor W4, Reviewer 2 W8, Champion W3).
- **"Failures are recruitment" is overstated.** Advisor W6, Reviewer 2 W2 and Champion W1 locate a loss *after* joining. Naturalist W1 argues that much of the "recruitment" loss is itself a parameter choice (`settleT` = 10 s, less than two wave periods).
- **The sensing contract polices code paths, not channels.** The brain receives `P` (including `n`). Gossip is routed over geometric neighbours, not sensed contacts. Pairing errors are i.i.d. per tick and drawn uniformly from the whole swarm. The light sensor has unlimited range. (Advisor W2, Reviewer 2 W4/W6, Builder W2/W5, Champion W4/W5.)
- **"Only shared medium is physical contact" is still false** (Advisor W3, Reviewer 2 W5). Aggregation runs on 15 r acoustics, migration on a lamp, and gossip on ESP-NOW radio.
- **Pairing error was never run through the life cycle,** although the `pairerr` condition exists in `jobs.mjs:122` (Reviewer 2 W9, Builder W5, Champion W4).
- **Per-N trends from 10 seeds are noise.** The 0.5 Hz row reads 70/20/70/20, and the sentence quoting "70% at N=35" skips N=20 (Advisor W7, Reviewer 2 W8, Champion W6).

### Where they disagree, and who's right

**Recommendation: Reject vs Minor.** Reviewer 2 reads the same facts as fatal. Champion and Naturalist read them as fixable rewording. I side with the Advisor and the Builder. Most of the fixes are rewording, but three are not:
- the rumor cycle-jump bug;
- a cohesion-gated slug metric;
- the life cycle under pairing error and a range-limited light sensor.

Each needs code and a re-run, and each could move a headline number. A Minor revision would let the abstract keep claims the data contradict. Reject is too harsh for a perspective whose central object, the contract-checked brain, is sound, and whose authors visibly fixed code rather than words after v1.

**Is the light sensor a hidden global beacon (Reviewer 2 W4, major) or a missing table phrase (Champion W5, minor)?** Reviewer 2 is closer on substance. It is not *hidden*: Table 1 lists "lamp bearing and intensity" (`slugbot.tex:111`). But `observe()` (`v4:361`) gives bearing at any range with 10° noise. It also gives intensity 1/(1+(d/5)^4) with only 3% noise, which a robot can invert to get its range. That contradicts `AGENTS.md:48` ("Robots do not know … the food or lamp position").

The Builder (W2) found the sharper problem, and I confirmed it in code:
- Every robot starts with compass bias `yb:0` (`v4:348`).
- The lamp is always on +x (`v4:349`).
- With no light reading, the slug heading defaults to `[1,0]` (`v4:245`, `gx=m.light?…:1`).

So the fallback points at the lamp, and any range-limited light study is flattered. I did not re-run the Builder's flipped-fallback experiment (1/10 and 0/10). The mechanism is unambiguous. Call it **major**.

**Is "most failures come from recruitment" a map effect (Advisor, Reviewer 2, Champion) or a timing artefact (Naturalist)?** Both, and the two do not compete. Joined share is identical across arms (64.4% vs 64.1%), because the oracle only acts in stage 2 (`v4:363`, `u.m.stage===2`). So whatever separates the arms happens after joining, and that is the maps. Independently, `settleT` = 10 s is short relative to `pace` = 6 s. I re-ran N = 50, seeds 11–66, with `settleT` = 30: 4 of 6 succeeded, against 2 of 6 committed on the same seeds. That direction matches the Naturalist's, on overlapping seeds. Take it as a lead, not a result: it is one knob, tuned after the fact.

**Does pairing error matter in the life cycle?** The two runs that exist disagree only on the surface. The Builder got 8/10 at 5% for N = 20 and N = 35. Reviewer 2 got 2/10 at 5% for N = 50. I ran N = 50 at 5% on seeds 11–55 and got 1/5, with seed 44 never culminating (joined 0.94, culminated 0.00). So it plausibly depends on N, and the Builder's "the life cycle tolerates 5×" over-reads two 10-seed cells. Neither reviewer is wrong. The paper simply has no evidence, and that is the point all three make.

**Is the rumor jump an accounting artefact (Champion W1b)?** The mechanism is confirmed, but the "accounting" framing is half right. I instrumented N = 80 seed 77: 49 cycle-1 slug robots jumped straight to cycle ≥ 2 between t = 105 and 194 s. At N = 50 seed 11 there were 11 such jumps. In both runs, counting culmination in *any* cycle within the measured window changes nothing: anyCulm equals c1Culm (0.0375 and 0.16). The run stops 10 s after the first spore, before the relabelled robots could culminate. So this is not just bookkeeping. The rule `if(m.maxSk>m.sk&&m.maxSk%5>=2)setStage(...)` (`v4:208`) lets one lapsed robot drag a migrating slug into a new cycle. That is a behavioural bug, and it costs culmination. Fix the brain, not only the counter. Champion's "11 of 18 reach 50% within 400 s" uses a wider window that also counts re-aggregations, as the Champion says, so it is an upper bound, not a corrected success rate.

**Novelty (Reviewer 2 W10).** The request to position the work against BEECLUST and pulse-coupled-oscillator synchronization is fair and cheap. I could not check citations (no web access), but BEECLUST is the obvious "collision-driven aggregation at a light" neighbour. "The collective is worse than a lone phototaxing robot" is right as a fact and wrong as a verdict on a perspective about re-enacting a life cycle. It becomes fair once the paper claims a function.

### Checking the reviewers

| Claim | Reviewer | Verified? | How I checked |
| --- | --- | --- | --- |
| Hop law: h/T R² 0.886; 1/T alone 0.832; √h/T 0.996; log-log h^0.54 T^−1.09 | Advisor W1, R2 W3, Champion W2 | Confirmed | Refit the 9 rows of `tab_scaling.tex` (`scratch-postdoc/fit.py`): 0.886 / 0.832 / 0.996, exponents 0.543 and −1.088. Fitting √h on N=20,50 predicts N=100 knees 2.30/1.16/0.57 vs measured 2.35/1.14/0.55; linear h predicts 3.05/1.56/0.76. **New:** log N/T fits just as well (R² 0.991), because h and N are collinear. The data cannot separate "√h" from any slowly rising function of N. |
| Measured/predicted ratio drifts 1.27 → 0.67 with N | Advisor W1, R2 W3 | Confirmed | Same script: 1.28, 1.05, 0.95, 0.88, 0.79, 0.77, 0.72, 0.68, 0.68 |
| Loss term (1−p) never varied in the scaling runs | R2 W3 | Unverified | Did not open `run_sweeps.mjs:361`. Plausible: `jobs.mjs` scaling uses fixed loss |
| Own-map success = culminatedFrac ≥ 0.5 in all 40 runs | Advisor W4 | Confirmed | `cycle_outcomes.json`: equality holds 40/40 own, 40/40 oracle, 36/40 slowcomms |
| Arrival 34/40 own vs 40/40 oracle; own fronts pile up at 4.8–5.06 r | Champion W3, R2 W8 | Confirmed | Same JSON: 13 of 37 own fronts lie in 4.79–5.06 r. At front ≤ 4.5 r with culm ≥ 0.5: own 17, oracle 28, slowcomms 3 |
| McNemar discordant pairs 7:1 for the oracle, p ≈ 0.07 | R2 W2 | Confirmed | Paired by (n, seed): own-wins 1, oracle-wins 7, exact p = 0.070 |
| Post-recruitment loss: joined 64 vs 64, culminated 46 vs 55 | Advisor W6, R2 W2, Champion W1 | Confirmed, and stronger | Paired culminated-share difference: mean +0.097, t = 3.5, 28 pairs favour the oracle and 5 favour own maps (sign p ≈ 7×10⁻⁵). Advisor's "9 points lost after joining" means 9 points *more than the oracle*; own maps lose about 19 points after joining |
| 13 of 18 own failures had joinedFrac ≥ 0.5; 3 never culminate | Champion W1, Advisor W6 | Confirmed | JSON: 13/18 and 3/40; oracle never fails to culminate (0/40) |
| Body share 0.39 N vs 0.52 N; bodyFrac ≥ 0.5 in 17 vs 25 runs | R2 W2, Advisor req. 4 | Confirmed | JSON: 0.390 vs 0.524; 17 vs 25 |
| Rumor adoption (`v4:208`) relabels slug robots into cycle 2 | Champion W1b | Confirmed (mechanism); framing partly refuted | Instrumented runs: N=80 s77 had 49 jumps (t 105–194 s); N=50 s11 had 11. Any-cycle counting within the window gives the same culminated share, so it is a behaviour bug, not only accounting |
| Slug speed rises as maps get worse; no cohesion check in `v4slug` | R2 W1 | Confirmed | `jobs.mjs:51–64` measures all robots. My run, N=50, seeds 11/22/33: default 0.216/0.201/0.211 (1–2 components, largest 48–50); oracle 0.20–0.21 (1 component); 0.25 Hz + 60% loss 0.311/0.302/0.314 (10–11 components, largest 33–38) |
| Oracle exempt from give-up; different culmination trigger | Advisor W5, R2 W7, Champion W3 | Confirmed | `v4:243` `&&!obs.oracle`; `v4:251`. Sec. 7 states the trigger difference (`slugbot.tex:298`) but not the exemption |
| Light: unlimited range, invertible intensity; `atSite` ⇔ d ≤ 5 r | R2 W4, Builder W2, Champion W5 | Confirmed | `v4:361`, `siteI:0.5`, `siteR:5` (`v4:280`) |
| Fallback heading `[1,0]` points at the lamp | Builder W2 | Confirmed (code); outcome numbers unverified | `yb:0` for all (`v4:348`), lamp at +x (`v4:349`), `gx=…:1` (`v4:245`). Did not rerun 1/10, 0/10 |
| Shared compass zero at power-up | Builder W3 | Confirmed (code); map-error numbers unverified | `yb:0` at build; Table 1 "Compass: own heading, random-walk drift" omits it |
| Clicks heard while driving at full speed | Builder W1 | Confirmed (code); 6/10 → 2/10 unverified | `observe()` picks nearest click with no speed gate (`v4:359`); `DESIGN.md:114` says listen while stopped |
| Brain receives `P` incl. `n`; current brain never reads `P.n` | Advisor W2, R2 W6 | Confirmed | `BRAIN.step(u.m,obs,P)` (`v4:381`); grep of brain block 119–272 finds no `P.n`; negative control passes `{}` (`test_contract.mjs:85`) |
| Gossip delivered to geometric neighbours, not sensed contacts | Advisor W2, R2 W6, Builder W5 | Confirmed | `v4:385` loops `u.nb` (all within reach) regardless of touch threshold or reported ID |
| Wrong ID drawn uniformly per tick from whole swarm | Advisor W2, R2 W9, Builder W5, Champion W4 | Confirmed | `v4:358` |
| `settleT` 10→30 lifts N=50 success | Naturalist W1 | Confirmed (direction, small n) | My run, seeds 11–66: 4/6 vs committed 2/6 |
| 5% pairing error in life cycle: 2/10 at N=50 (R2) vs 8/10 at N=20,35 (Builder) | R2 W9, Builder W5 | Partly confirmed | My N=50, seeds 11–55: 1/5; one run never culminated |
| Gossip ≈ 10.75 kB/s per robot at 5 Hz → ~4.3 Mbit/s for 50 | Builder W4 | Confirmed (arithmetic) | `maps_vs_comms.json`, mhz=5: 10.2–11.3 kB/s; `numbers.tex` `\bytesDefault` 10.8. Counted per contact, so broadcast divides it, as the Builder notes |
| "Only shared medium is physical contact" | Advisor W3, R2 W5 | Confirmed | `slugbot.tex:51`, `:350`; `AGENTS.md:9` |
| Response letter mis-describes germination and direction cue | Naturalist W4, W5 | Unverified | Did not read RESPONSE.md lines; code at `v4:258,264` and `v4:225–227` is cited plausibly |
| BOM sums $121.31 / $164.07 | Advisor, Builder | Unverified | Two reviewers agree independently; not rechecked |

My total compute was about 4 minutes: 9 slug runs and 18 cycle runs.

### What to ignore (for now)

- **"The collective is worse than a lone robot"** (Reviewer 2 W10, change-my-mind item 5). It is a fair question for a future full paper that claims function, but out of scope for a perspective whose claim is fidelity to a life cycle. Acknowledge it in one sentence in Sec. 9.
- **"Toy physics, toy scale"** (Reviewer 2 W11). Sec. 9 already concedes it. Fix only the K = 4 residual, which costs two lines.
- **Builder W7–W9 and the LEDC/I²C/BNO085 notes.** These are good build-doc hygiene but not paper issues. Batch them into `DESIGN.md` in one pass. The Builder flags the BNO085 point as unverified recollection.
- **Naturalist W6–W8** (streams, fate sorting, slug shape). Downgrade Table 3 "Streams" to "partly" and leave the rest as open questions. Borrows #3 and #6 belong to v3+.
- **Gym-scale arenas for N = 80** (Builder W6). Report N ≤ 20 separately, but don't drop N = 80 from the science.
- **Arguments about how big the hand-typed numbers are** (Reviewer 2 W12). Macro-ize them, but it is trivial.

### The revision plan

#### Must

1. **Fix the rumor cycle jump at `v4:208`, then re-run `cycle`.** Accept a higher cycle only from robots in stage ≤ 1, or only if the robot itself is not mid-slug. Count culmination in any cycle, and end runs on a fixed horizon rather than "10 s after the first spore". Effort M (about the cost of the cycle sweep). Answers Champion W1, R2 W2, Advisor W6. Done when the 160 cycle rows are regenerated, a diagnostic "cycle jumps per run" column reads 0 (or is reported), and the abstract numbers come from the new rows.
2. **Rewrite the life-cycle comparison as paired, with a metric that can fail.** Report McNemar on success, the paired difference in culminated share, retention among recruited robots, and bodyFrac ≥ 0.5. Add a threshold sweep (front 3–7 r, share 0.3–0.7). Replace "it is not the maps" with the measured post-recruitment gap. Effort S (analysis only, in `plot.py`). Answers R2 W2/W8, Advisor W4/W6, Champion W1/W3. Done when Sec. 7 and the abstract state a paired effect size with CI, and the arrival clause is either independent of the trigger or explicitly noted as redundant.
3. **Make the oracle differ in one variable.** Remove the `!obs.oracle` give-up exemption, or run three oracle arms: COM only, trigger only, no-dropout only. Effort M. Answers Advisor W5, R2 W7, Champion W3. Done when Table 1 and Sec. 7 describe an oracle that differs only in COM and size, or the three-arm table is in the paper.
4. **Cohesion-gate the slug metric.** Restrict speed and L/W to slug members in the largest component, report `stillSlug` and largest-component share, and include a degraded-map control (0.25 Hz, 60% loss) that must fail. Effort S–M. Answers R2 W1, Advisor W5. Done when Table 2 has a cohesion column, the degraded control is visibly worse, and the claim is scoped to what survives (my bet: N ≥ 20, preformed).
5. **Restate the scaling law.** Report the 1/T null, the free-exponent fit, and √h/T. Say that h and N are collinear in this design (log N/T fits as well). Add points that break the collinearity: vary h at fixed N through arena aspect, and add N = 35 and 200. Vary p at least once. Effort M (a few dozen `v4maps` runs). Answers Advisor W1, R2 W3, Champion W2. Done when Eq. 5 is either confirmed on held-out points or rewritten as "knee ∝ g(h)/T" with g measured, and "consistent with the data" is gone.
6. **Remove "only shared medium is physical contact"** from the abstract, conclusion, `README.md`, `AGENTS.md:9` and `site/index.html`. Use "whose only map-building channel is physical contact". Effort S. Answers Advisor W3, R2 W5. Done when a grep for "only shared medium" returns nothing.
7. **Close the light-sensor loopholes.** Make the no-light fallback carry no information (hold the last heading, or a random one). Add range or SNR limits and saturating, quantized intensity. Re-run a cycle subset. Effort M. Answers R2 W4, Builder W2, Champion W5. Done when Table 1 states range, `AGENTS.md:48` is true, and the cycle results under the range-limited sensor are reported.

#### Should

8. **Pairing error in the life cycle, with a realistic error model.** Errors persist per contact and are drawn from nearby robots. Gossip follows the *reported* ID. Run 1/2/5% at N = 20 and 50 with at least 20 seeds. Restate the "1% budget" with the error model named. Effort M. Answers R2 W9, Builder W5, Advisor W2, Champion W4. Done when Sec. 6.3/8 quote a life-cycle tolerance with its error model.
9. **Harden the contract to channels.** Pass a frozen whitelist of parameters with no `n`. Deliver gossip only over sensed contacts. Deep-copy messages. Add a test that fails if the brain reads `P.n`. Effort S–M. Answers Advisor W2, R2 W6. Done when `test_contract.mjs` has those negative controls and passes.
10. **Hardware-honest relay and compass.** Add a stop-and-listen duty cycle (or a deafness-while-moving model) and a boot-time heading-alignment model. Re-run the cycle at N = 20. Document alignment and ESP-NOW airtime (broadcast once, deltas, 1–2 Hz) in `DESIGN.md`. Effort M. Answers Builder W1/W3/W4. Done when both appear in Table 1 and the cycle results include them.
11. **Test the aggregation timing.** Sweep `settleT` against `pace` on held-out seeds, and let slugs keep signalling from the tip (Naturalist W1, W3). Effort M. Done when Sec. 7 says how much of the "recruitment" loss is a parameter.
12. **Related work.** Add BEECLUST, pulse-coupled-oscillator/firefly synchronization, and one sentence contrasting the link model with Barooah–Hespanha. Effort S. Answers R2 W10, Advisor red pen. Done when Sec. 2 positions against them.

#### Nice

13. Fastest-wins pacemaker competition and culminate-in-place on timeout (Naturalist W2/W3). Effort M. Done when Table 3 rows move from "partly" to "yes" with evidence.
14. Report per-N results for N ≤ 20 as "first-build expectations". Pool or drop the per-N trend sentence. Effort S (Builder W6, Advisor W7).
15. Fix the response-letter wording on germination and arrival-order cues. Effort S (Naturalist W4/W5).
16. Fig. 6: move the legend, add Wilson CIs on the bars, add a bodyFrac panel. Report the K = 4 residual. Effort S (Advisor W9/W10).
17. One bench number: the pairing-error rate on two real bumpers. Effort L. This is the single datum that would most raise the hardware story's credibility.

### Reframing the story

**One-sentence claim.** A robot swarm can re-enact the *Dictyostelium* life cycle in the organism's order, with every decision behind a tested sensing contract, and contact-gossiped maps recover most, but measurably not all, of an oracle's performance at a message rate that scales as 1/T and sublinearly with body size.

**Framing that survives Reviewer 2.**
- Lead with what is solid: the contract-as-test as a transferable method; the excitable relay as the recruiter (the 2/40 no-relay ablation is the cleanest result in the paper); the touch graph doubling as measurement and network.
- Present the maps-vs-oracle gap as a *measured cost*, about 10 points of the swarm. That is a more interesting finding than "no difference", and it hands successors a target.
- State the scaling law as the empirical 1/T result plus an open sublinear-h question that a theorist can pick up.
- Name the non-touch channels (sound, light, radio) in the first paragraph. Then Reviewer 2 has nothing to unmask.

**Target venues.** As a perspective: *Bioinspiration & Biomimetics* or *Artificial Life* (perspective or letter format). After the Must and Should items plus a bench pairing number, it becomes a full paper for *Swarm Intelligence* or the ALIFE/ANTS conference track. A *Science Robotics*-level paper would need real robots running at least aggregation and slug.

### Note to the author

Hey. First, the good news, and I mean it. Five people tried hard to break this, and the contract test, the determinism and the number provenance came through every time. That almost never happens, and it's because you fixed the code after v1 instead of the prose. Keep doing that.

The hard news is that you've done what we all do: you wrote the abstract from the results you hoped for, and then measured carefully enough to prove yourself wrong. Your own JSON says the oracle beats your maps in 28 of 33 paired runs. Your own nine points say √h, not h. Your own slug-speed metric goes *up* when the maps break. None of that is embarrassing. It's the most interesting stuff in the repo, and it is all *yours*: nobody had to run anything you didn't ship.

Fix the rumor bug first, since it's quietly eating your success rate. Then pair the stats, cohesion-gate the speed, and let the law have the exponent the data want. I'd bet the v3 abstract reads more honest *and* more exciting.

Hang in there. This is close.
