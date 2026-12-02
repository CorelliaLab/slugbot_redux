# The Champion — Review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

## Summary

The perspective asks how much of the *Dictyostelium* life cycle a swarm can reproduce when its only shared medium is physical contact. Version 2 rebuilds the v1 work around a sensing contract. All robot logic sits in one function, `makeBrain()` (`sims/v4-relay-cycle.html:119–272`), which sees only an observation object, and `experiments/test_contract.mjs` runs that function in an empty VM context and checks that the run is bit-identical. Starvation now triggers an excitable click relay with a refractory period and a first-pacemaker rule. Robots stream into mounds, each robot builds a private map of its body from contact lists gossiped only between touching robots, slugs form when a robot's own map stops growing, and the slug follows a lamp, culminates and splits into stalk and spores. The paper makes three quantitative claims: own-map slugs match an oracle on speed (Table 2); the message rate needed follows a hop-count law (Eq. 5, slope 0.79, R² 0.89); and full life cycles succeed in 55% of runs on own maps vs 70% with an oracle vs 5% without relay, with failures "mostly recruitment, not maps".

I re-ran the contract test, recomputed the statistics from the committed JSON, and made small instrumented runs on a scratch copy. The core idea, the contract and the reproducibility all hold up. Two of the headline interpretations do not hold as worded: the failure attribution and the linear-in-h form of the law. Both can be fixed by rewording and adding one metric, and in both cases the corrected story is more interesting than the current one.

## Strengths

- **The contract is now enforced in code, not just in the prose.** I ran `node experiments/test_contract.mjs` and all checks passed in 52 s: the isolated brain reproduces the in-page run exactly on two seeds, every stage is visited, no oracle data appears while the oracle is off, the observation keys are whitelisted, and the negative control throws. Reading `observe()` (`v4:354–364`) confirms that the brain receives only what Table 1 lists. This is the most direct answer possible to v1's main criticism.
- **The failure metrics are real and the paper reports failure.** The success test (`jobs.mjs` `v4cycle`) uses ground truth and can fail. No relay drops success to 2/40. The paper reports 55%, not "every run completed".
- **The numbers trace exactly to the results.** From `cycle_outcomes.json` I counted 22/40 own-map, 28/40 oracle, 18/40 at 0.5 Hz and 2/40 without relay, matching `numbers.tex`. The scaling R² in `plot.py:227–230` is the honest *centred* R² for a fit through the origin, not the inflated uncentred version.
- **Biology now runs in the right order.** The relay has threshold, delay, refractory period and entrainment by the first pacemaker. The front/back ambiguity of the two microphones is resolved by turning and comparing on the next pulse (`v4:225–228`), a neat embodied trick. Table 3 scores v1 and v2 honestly, with "no" where the answer is no.
- **The v1 reviews were taken seriously.** RESPONSE.md answers each point. The v1 Champion's own-map vs oracle slug check became Table 2, and the provenance of Fig. 2 is now in both the text and the caption.

## Weaknesses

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

## Requests for the next version

1. Add a "joined but did not culminate" column. Fix the cycle accounting: track each robot from its first slug onward, or count culmination in any cycle within the run. Then re-run `cycle`.
2. Make rumor adoption robust to cycle jumps, for example by accepting a higher cycle only from robots in the same stage or only through a local quorum. This is open question 6, and it already affects the metrics.
3. Report the 1/T-only baseline and a free-exponent fit next to Eq. 5. If budget allows, add N = 200 to pin down the h exponent.
4. Separate "oracle COM" from "oracle arrival" as two conditions. Report arrival separately and plot success against the disc threshold.
5. Run and report the `pairerr` cycle condition that already exists in `jobs.mjs`.

## Questions for the authors

1. Was the rumor relabelling (`v4:208`) seen during development? How many cycle-1 robots in the committed runs end the run in cycle ≥ 2 while still slug?
2. In the own-map runs where only a small front group culminates (e.g. N=50 seed 22), what is the culminating robots' own-map size compared with the body size? This would separate "partial map" from "rumor" as the cause.
3. Is the 4 r arrival distance tuned? Because it is below the 5 r disc radius, the own-map front lands right on the success edge.
4. Do you read the sublinear h dependence as parallel paths (news reaching a robot by many routes), or as the 90% completeness criterion forgiving the farthest robots? An N=200 point at T=4 would tell them apart.

## The case for acceptance

This is the kind of work a perspective is for: an unusual constraint turned into a concrete, runnable, falsifiable system. The paper undersells three things.

First, **the body is the network and the network builds the map.** Each robot's private map of the collective is built only from what passes through physical contact, in a shared compass frame, which turns network localization into a linear least-squares problem. That is new in the swarm setting and can be checked: Table 2 shows that a robot steering on its own gossip-built map moves the slug as fast as the true COM does at N=20 and 50. Other work aggregates by touch or by line of sight; here the touch is also the measurement and the communication channel.

Second, **the contract-as-test is a methodological contribution in its own right.** Running the policy in an empty VM context and requiring bit-identical replay is a cheap, general way to prove a swarm sim does not leak global state. Most swarm-simulation papers make that claim on trust, and this test would transfer to them.

Third, **the corrected scaling result is cleaner than the one claimed.** Knee ∝ 1/T is close to exact (R² 0.83 from 1/T alone, with a stable constant across N). Read with a √h-like term, the residual h dependence is a hypothesis about redundant paths in contact graphs, and it hands a theorist something to explain. Even my criticism in W1 is good news for the project: the main failure modes I found are local and fixable (partial-map culmination and rumor relabelling), not a ceiling set by recruitment. The repository is in a state where a reader, or an agent, can test that in an afternoon. I did, on modest compute, from the files as shipped.

## Fixes that get this over the line

1. **Reword the failure claim (abstract, Sec. 7, Conclusion).** Replace "most failures come from recruitment, not maps" with something like: "about a third of the swarm is never recruited, and a further fifth joins a slug but does not culminate — about twice the loss seen with an oracle; we trace part of this to front robots culminating on partial maps and to stage rumors that relabel the cycle." This needs no compute. If time allows, add the joined-vs-culminated column, which is already in the JSON.
2. **Restate Eq. 5 as "knee ∝ 1/T, rising sublinearly with hop count".** Give the 1/T-only R² (0.83) beside the 0.89, and either keep h/(2T(1−p)) as a conservative budget (it overestimates for large N) or report the free exponent. All of this can be computed in `plot.py` from the existing JSON.
3. **Scope "maps steer as well as an oracle" to preformed slugs** in Sec. 1's contribution list. In Sec. 7, state that the oracle also uses the true distance to the lamp, and quote arrival (34/40 vs 40/40) alongside success.
4. **Make the cycle accounting robust to the rumor jump at `v4:208`** (a one-line guard on the cycle number, or counting any-cycle culmination), and re-run `cycle` once. This is the one fix that needs compute (about the cost of the cycle sweep), and it may raise the own-map success rate.
5. **Add "unlimited range" to the light row of Table 1.**

## Scores
- Soundness: 3
- Significance/potential: 4
- Clarity: 4
- Reproducibility & hand-off: 5
- Fidelity to the inspiration: 3
- Practicality/buildability: 3
