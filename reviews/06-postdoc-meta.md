# The Postdoc — Meta-review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

## The short version

The five reviewers split widely: Reject (Reviewer 2), Major (Advisor, Builder), Minor (Champion, Naturalist). On the facts they mostly agree, though. All five confirm that the engineering is real. The contract test passes, committed rows reproduce bit for bit, and every number traces to JSON. All five also say, in different ways, that three of the headline readings outrun the data.

1. **The hop-count law.** The 1/T part is confirmed. The linear-in-h part is not.
2. **"Maps steer as well as an oracle".** This holds only for the speed of preformed slugs, and speed is a metric that broken maps pass more easily than good ones.
3. **"Failures are mostly recruitment, not maps".** The paired life-cycle data contradict it.

I re-ran the key checks myself and confirmed all three, with one finding stronger than any reviewer reported. A *paired* test on culminated share (not on success) shows the oracle ahead in 28 of 33 non-tied pairs, a mean gap of 9.7 points (sign test p ≈ 7×10⁻⁵). The maps cost the life cycle something real, and the paper says the opposite.

None of this sinks the perspective. The idea is good: the touch graph is both the measurement and the network, and the contract is enforced as a test. The repository is unusually honest and auditable. But the paper currently leads with its three weakest sentences. This is a Major revision because the fixes need new runs, not new wording, and one of them (the rumor-driven cycle jump) is a bug in the brain.

## Where the reviewers agree

- **The contract test and reproducibility are real.** Advisor, Reviewer 2, Champion and Naturalist each reproduced a committed row exactly. Four ran `test_contract.mjs` and saw it pass. Nobody disputes this, and it is the strongest answer to v1.
- **Hop-count law: T yes, h no.** Advisor W1, Reviewer 2 W3 and Champion W2 independently get the same refit: R² 0.886 for h/T, 0.832 for 1/T alone, 0.996 for √h/T, and a log-log fit of h^0.54·T^−1.09.
- **The oracle differs in three ways, not one.** It gets the true COM and size, a different culmination trigger, and an exemption from the give-up rule. Advisor W5, Reviewer 2 W7 and Champion W3 all name the same two lines (`v4:243`, `v4:251`).
- **The success metric is soft.** For own maps, the arrival clause is the culmination trigger counted a second time, and fronts cluster at the 5 r edge (Advisor W4, Reviewer 2 W8, Champion W3).
- **"Failures are recruitment" is overstated.** Advisor W6, Reviewer 2 W2 and Champion W1 locate a loss *after* joining. Naturalist W1 argues that much of the "recruitment" loss is itself a parameter choice (`settleT` = 10 s, less than two wave periods).
- **The sensing contract polices code paths, not channels.** The brain receives `P` (including `n`). Gossip is routed over geometric neighbours, not sensed contacts. Pairing errors are i.i.d. per tick and drawn uniformly from the whole swarm. The light sensor has unlimited range. (Advisor W2, Reviewer 2 W4/W6, Builder W2/W5, Champion W4/W5.)
- **"Only shared medium is physical contact" is still false** (Advisor W3, Reviewer 2 W5). Aggregation runs on 15 r acoustics, migration on a lamp, and gossip on ESP-NOW radio.
- **Pairing error was never run through the life cycle,** although the `pairerr` condition exists in `jobs.mjs:122` (Reviewer 2 W9, Builder W5, Champion W4).
- **Per-N trends from 10 seeds are noise.** The 0.5 Hz row reads 70/20/70/20, and the sentence quoting "70% at N=35" skips N=20 (Advisor W7, Reviewer 2 W8, Champion W6).

## Where they disagree, and who's right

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

## Checking the reviewers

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

## What to ignore (for now)

- **"The collective is worse than a lone robot"** (Reviewer 2 W10, change-my-mind item 5). It is a fair question for a future full paper that claims function, but out of scope for a perspective whose claim is fidelity to a life cycle. Acknowledge it in one sentence in Sec. 9.
- **"Toy physics, toy scale"** (Reviewer 2 W11). Sec. 9 already concedes it. Fix only the K = 4 residual, which costs two lines.
- **Builder W7–W9 and the LEDC/I²C/BNO085 notes.** These are good build-doc hygiene but not paper issues. Batch them into `DESIGN.md` in one pass. The Builder flags the BNO085 point as unverified recollection.
- **Naturalist W6–W8** (streams, fate sorting, slug shape). Downgrade Table 3 "Streams" to "partly" and leave the rest as open questions. Borrows #3 and #6 belong to v3+.
- **Gym-scale arenas for N = 80** (Builder W6). Report N ≤ 20 separately, but don't drop N = 80 from the science.
- **Arguments about how big the hand-typed numbers are** (Reviewer 2 W12). Macro-ize them, but it is trivial.

## The revision plan

### Must

1. **Fix the rumor cycle jump at `v4:208`, then re-run `cycle`.** Accept a higher cycle only from robots in stage ≤ 1, or only if the robot itself is not mid-slug. Count culmination in any cycle, and end runs on a fixed horizon rather than "10 s after the first spore". Effort M (about the cost of the cycle sweep). Answers Champion W1, R2 W2, Advisor W6. Done when the 160 cycle rows are regenerated, a diagnostic "cycle jumps per run" column reads 0 (or is reported), and the abstract numbers come from the new rows.
2. **Rewrite the life-cycle comparison as paired, with a metric that can fail.** Report McNemar on success, the paired difference in culminated share, retention among recruited robots, and bodyFrac ≥ 0.5. Add a threshold sweep (front 3–7 r, share 0.3–0.7). Replace "it is not the maps" with the measured post-recruitment gap. Effort S (analysis only, in `plot.py`). Answers R2 W2/W8, Advisor W4/W6, Champion W1/W3. Done when Sec. 7 and the abstract state a paired effect size with CI, and the arrival clause is either independent of the trigger or explicitly noted as redundant.
3. **Make the oracle differ in one variable.** Remove the `!obs.oracle` give-up exemption, or run three oracle arms: COM only, trigger only, no-dropout only. Effort M. Answers Advisor W5, R2 W7, Champion W3. Done when Table 1 and Sec. 7 describe an oracle that differs only in COM and size, or the three-arm table is in the paper.
4. **Cohesion-gate the slug metric.** Restrict speed and L/W to slug members in the largest component, report `stillSlug` and largest-component share, and include a degraded-map control (0.25 Hz, 60% loss) that must fail. Effort S–M. Answers R2 W1, Advisor W5. Done when Table 2 has a cohesion column, the degraded control is visibly worse, and the claim is scoped to what survives (my bet: N ≥ 20, preformed).
5. **Restate the scaling law.** Report the 1/T null, the free-exponent fit, and √h/T. Say that h and N are collinear in this design (log N/T fits as well). Add points that break the collinearity: vary h at fixed N through arena aspect, and add N = 35 and 200. Vary p at least once. Effort M (a few dozen `v4maps` runs). Answers Advisor W1, R2 W3, Champion W2. Done when Eq. 5 is either confirmed on held-out points or rewritten as "knee ∝ g(h)/T" with g measured, and "consistent with the data" is gone.
6. **Remove "only shared medium is physical contact"** from the abstract, conclusion, `README.md`, `AGENTS.md:9` and `site/index.html`. Use "whose only map-building channel is physical contact". Effort S. Answers Advisor W3, R2 W5. Done when a grep for "only shared medium" returns nothing.
7. **Close the light-sensor loopholes.** Make the no-light fallback carry no information (hold the last heading, or a random one). Add range or SNR limits and saturating, quantized intensity. Re-run a cycle subset. Effort M. Answers R2 W4, Builder W2, Champion W5. Done when Table 1 states range, `AGENTS.md:48` is true, and the cycle results under the range-limited sensor are reported.

### Should

8. **Pairing error in the life cycle, with a realistic error model.** Errors persist per contact and are drawn from nearby robots. Gossip follows the *reported* ID. Run 1/2/5% at N = 20 and 50 with at least 20 seeds. Restate the "1% budget" with the error model named. Effort M. Answers R2 W9, Builder W5, Advisor W2, Champion W4. Done when Sec. 6.3/8 quote a life-cycle tolerance with its error model.
9. **Harden the contract to channels.** Pass a frozen whitelist of parameters with no `n`. Deliver gossip only over sensed contacts. Deep-copy messages. Add a test that fails if the brain reads `P.n`. Effort S–M. Answers Advisor W2, R2 W6. Done when `test_contract.mjs` has those negative controls and passes.
10. **Hardware-honest relay and compass.** Add a stop-and-listen duty cycle (or a deafness-while-moving model) and a boot-time heading-alignment model. Re-run the cycle at N = 20. Document alignment and ESP-NOW airtime (broadcast once, deltas, 1–2 Hz) in `DESIGN.md`. Effort M. Answers Builder W1/W3/W4. Done when both appear in Table 1 and the cycle results include them.
11. **Test the aggregation timing.** Sweep `settleT` against `pace` on held-out seeds, and let slugs keep signalling from the tip (Naturalist W1, W3). Effort M. Done when Sec. 7 says how much of the "recruitment" loss is a parameter.
12. **Related work.** Add BEECLUST, pulse-coupled-oscillator/firefly synchronization, and one sentence contrasting the link model with Barooah–Hespanha. Effort S. Answers R2 W10, Advisor red pen. Done when Sec. 2 positions against them.

### Nice

13. Fastest-wins pacemaker competition and culminate-in-place on timeout (Naturalist W2/W3). Effort M. Done when Table 3 rows move from "partly" to "yes" with evidence.
14. Report per-N results for N ≤ 20 as "first-build expectations". Pool or drop the per-N trend sentence. Effort S (Builder W6, Advisor W7).
15. Fix the response-letter wording on germination and arrival-order cues. Effort S (Naturalist W4/W5).
16. Fig. 6: move the legend, add Wilson CIs on the bars, add a bodyFrac panel. Report the K = 4 residual. Effort S (Advisor W9/W10).
17. One bench number: the pairing-error rate on two real bumpers. Effort L. This is the single datum that would most raise the hardware story's credibility.

## Reframing the story

**One-sentence claim.** A robot swarm can re-enact the *Dictyostelium* life cycle in the organism's order, with every decision behind a tested sensing contract, and contact-gossiped maps recover most, but measurably not all, of an oracle's performance at a message rate that scales as 1/T and sublinearly with body size.

**Framing that survives Reviewer 2.**
- Lead with what is solid: the contract-as-test as a transferable method; the excitable relay as the recruiter (the 2/40 no-relay ablation is the cleanest result in the paper); the touch graph doubling as measurement and network.
- Present the maps-vs-oracle gap as a *measured cost*, about 10 points of the swarm. That is a more interesting finding than "no difference", and it hands successors a target.
- State the scaling law as the empirical 1/T result plus an open sublinear-h question that a theorist can pick up.
- Name the non-touch channels (sound, light, radio) in the first paragraph. Then Reviewer 2 has nothing to unmask.

**Target venues.** As a perspective: *Bioinspiration & Biomimetics* or *Artificial Life* (perspective or letter format). After the Must and Should items plus a bench pairing number, it becomes a full paper for *Swarm Intelligence* or the ALIFE/ANTS conference track. A *Science Robotics*-level paper would need real robots running at least aggregation and slug.

## Note to the author

Hey. First, the good news, and I mean it. Five people tried hard to break this, and the contract test, the determinism and the number provenance came through every time. That almost never happens, and it's because you fixed the code after v1 instead of the prose. Keep doing that.

The hard news is that you've done what we all do: you wrote the abstract from the results you hoped for, and then measured carefully enough to prove yourself wrong. Your own JSON says the oracle beats your maps in 28 of 33 paired runs. Your own nine points say √h, not h. Your own slug-speed metric goes *up* when the maps break. None of that is embarrassing. It's the most interesting stuff in the repo, and it is all *yours*: nobody had to run anything you didn't ship.

Fix the rumor bug first, since it's quietly eating your success rate. Then pair the stats, cohesion-gate the speed, and let the law have the exponent the data want. I'd bet the v3 abstract reads more honest *and* more exciting.

Hang in there. This is close.
