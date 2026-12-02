# Reviewer 2 — Review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

## Summary
The submission simulates wheeled robots that act out the *Dictyostelium* cycle: they feed, starve, relay acoustic clicks, stream into a mound, crawl as a "slug" toward a lamp, culminate, and scatter. Each robot estimates the slug's centre of mass (COM) from bearings to its touching neighbours, gossiped only between robots in contact. v2 adds a sensing-contract test, a "hop-count law" for the message rate the maps need, and life-cycle outcome metrics compared with an oracle.

The bookkeeping is much better than in v1. The two central scientific claims still do not hold up when tested:
- "Maps steer as well as an oracle" rests on a metric that broken maps pass, and pass better.
- The "hop-count law" is beaten by a one-parameter alternative that contradicts its form.

The robots also get a global beacon that the paper says they lack, and the "only shared medium is physical contact" framing is still false.

## Strengths
- The engineering hygiene is real. Every number is a generated macro. I re-ran `v4cycle` for N = 50, seed 11, and got the committed row exactly (success false, culminated share 0.18, front 5.1 r). `test_contract.mjs` passes all ten checks (about 60 s).
- Sec. 9 is unusually candid. It concedes toy physics, the reversed slug shape, the token stalk, and that no task is shown.
- The no-relay ablation and the use of Wilson intervals are steps in the right direction.

## Weaknesses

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

## Requests for the next version
1. Add a cohesion requirement (largest component ≥ 90% of N) to `v4slug`, and report the share of the swarm still in the largest component next to speed. Include degraded-map controls (my 0.25 Hz / 60% loss run should fail).
2. Report paired statistics (McNemar, paired differences in culminated share) for own maps vs oracle. Add a retention-among-recruited metric.
3. Refit the knee with free exponents. Test √h/T against h/T on held-out N (for example 35 and 150), and vary p.
4. Make the light sensor local: limited range, occlusion by robots, intensity quantized or saturating. Report how the cycle degrades. Put P under the contract, either by passing only brain-side parameters or by freezing a whitelist.
5. Make the oracle arm identical except for COM and size.
6. Add pairing error at 1, 2 and 5% to the life-cycle sweep, with wrong IDs drawn from nearby robots rather than the whole swarm.
7. Sweep the success thresholds (front radius 3–7 r, culminated share 0.3–0.7) and show the conclusions survive.
8. Cite and position against BEECLUST and the pulse-coupled-oscillator swarm literature.

## Questions for the authors
1. Why is speed over the whole swarm, with no cohesion check, an adequate measure of steering?
2. Given 7:1 discordant pairs, on what basis does the conclusion state equivalence with the oracle?
3. Does any combination of data support exponent 1 on h over 0.5?
4. Robots can recover their distance to the lamp from intensity. In what sense do they "not know where the lamp is"?
5. Why was the `pairerr` cycle condition written and then left out of the sweep?
6. Why is the oracle exempt from the give-up rule?

## Why this should not be accepted
1. **The headline equivalence claim is unfalsifiable as measured.** Deliberately broken maps "beat" the oracle on speed (weakness 1). The one discriminating column, shape, fails at small N.
2. **The life-cycle data contradict the stated diagnosis.** The maps lose 9–13 points of the swarm after recruitment, and the paired comparison leans 7:1 toward the oracle (weakness 2).
3. **The "law" has the wrong exponent on its only spatial variable**, and its loss term is untested (weakness 3). What remains is "knee ∝ 1/T", which is close to trivial.
4. **The decentralization story leans on a global beacon and an acoustic broadcast** that the framing denies (weaknesses 4–5). Strip those out and it is unclear any of the cycle survives.
5. **No novelty in the components and no function in the whole.** The collective is slower and less complete than individual phototaxis with the sensor the robots already have (weakness 10).
6. **Hardware is unbuilt**, and the one risk it names (pairing error) was never put through the life cycle (weakness 9).

As a perspective it hands off a well-organised repository. The ideas it hands off are a known localization scheme and an excitable relay, on top of a light sensor that solves the navigation problem alone.

## What it would take to change my mind
- A cohesion-gated slug metric under which degraded maps fail and own maps still match the oracle at N = 10, 20 and 50.
- Paired life-cycle statistics showing no post-recruitment loss from own maps, or an honest restatement that the maps cost about 10 points.
- A scaling law whose exponents survive held-out N and varied p.
- The full cycle working with a local, occludable light sensor and with ≥ 1% pairing error, under a contract test that also guards P.
- One task where the collective beats a lone robot given the same sensors.

## Scores
- Soundness: 2
- Significance/potential: 2
- Clarity: 4
- Reproducibility & hand-off: 4
- Fidelity to the inspiration: 2
- Practicality/buildability: 2
