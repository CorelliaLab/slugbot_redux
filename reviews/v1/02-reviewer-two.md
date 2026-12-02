# Reviewer 2 — Review of "Slugbot: A Touch-Only Swarm That Lives Like a Slime Mold"

**Reviewer:** Reviewer 2  ·  **Recommendation:** Reject  ·  **Confidence:** 4 / 5

## Summary
The submission proposes hand-tuned local rules for disk robots with eight bumper sectors: interior robots brake, edge robots circulate, and the contact target depends on distance from the centre of mass (COM). Under these rules a simulated blob drifts toward a scent in a teardrop shape. It then scripts a five-stage "life cycle" (forage, aggregate by clicking, migrate, an LED "stalk", disperse). It also claims to remove central control: each robot floods contact lists to the robots it touches and solves for a private map. The evidence is three browser simulations with toy geometric physics, sweeps over 2–3 seeds, and a $118 hardware design that has not been built or bench-tested. The authors call it a perspective. Read as one, the core question is whether the idea is new, faithful to its biology, and supported well enough to hand off. I do not think it is any of these.

## Strengths
- The numbers trace to code, and the runs are deterministic. I re-ran the v3 life cycle at n = 50, seeds 11 and 22 (`/tmp/scratch-reviewer2/probe.mjs`), and reproduced `cycle_vs_n.json` exactly (slug 48/53 s, grow 189/185 s, done 284/221.5 s).
- The "about 9 contacts" figure in Sec. 6.1, which HOW_TO_REVIEW flags as unscripted, holds up. I measured mean hop eccentricity of 8.5, 8.7 and 8.7 in a 50-robot slug (seeds 11/22/33, `hops.mjs`).
- The BOM arithmetic is correct: core rows sum to $118.31, and ten robots plus shared gear come to $1,298.
- The limitations section is candid about toy physics. I give credit for that, but naming a weakness does not make it go away.

## Weaknesses

1. **[critical] The "decentralized" v3 reads global state in several per-robot decisions that the paper never discloses.** HOW_TO_REVIEW §D says the only admitted environment inputs are "a noisy scent direction and an at-food contact." `sims/v3-decentralized.html` goes well beyond that:
   - l.245: every clicking robot checks whether `env.f1` exists anywhere in the arena and reverts to foraging 5 s after it vanishes. Food 1 is deleted globally the moment the *first* robot anywhere turns slug (l.168). This is an instantaneous broadcast.
   - l.247: a clicking robot drives toward the **exact** food-1 position from any range, with no smell-range check.
   - l.250–252: slug robots read the global existence of `env.f2`.
   - l.255: the slug's heading vector is `env.f2 − C`, the noise-free direction from the estimated COM to the true food position. Computing it needs the food's range as well as its bearing, which is more than the "noisy scent direction" (`gx`, l.254) the paper admits.
   - l.193 and l.268: wall avoidance compares each robot's **absolute arena coordinates** with the arena bounds.
   - l.265: spore "dead reckoning" uses true `u.x, u.y`. The odometry is perfect, even though the robot is shoved by neighbours and receives positional noise at l.273, none of which any encoder would see.
   - l.221 and l.181: entry age is `t − e.born` with a single global clock `t`. Expiry therefore assumes perfectly synchronized clocks across the swarm.
   - l.248 with l.211: the join threshold is `ceil(thr·N)` with `N = U.length`, the true current population. The paper states the threshold (Eq. 7, l.194) but never says robots must be told N. The sim note (l.93) concedes it.

   Some of these could be fixed. Together they mean the headline claim, "remove the last central component" (abstract l.48; Sec. 6), is not established by the code that produced the figures.

2. **[critical] The slug results in Fig. 2 come from the centralized simulator.** `run_sweeps.mjs` `slugSweep` loads `v1-touch-slug.html`. In v1, `step()` calls `com()` over all robots that have not broken away, every tick (v1 l.135, l.140). The paper's central behavioural result (teardrop, L/W 1.99, 11–17 % speed) is therefore an oracle result. Nowhere does the paper measure slug shape or speed under robots' own maps. Fig. 5 measures map error inside a slug driven by the maps, but not the slug itself. v1 also uses unicycle motion while v3 is holonomic (HOW_TO_REVIEW §3), so the two cannot even be compared directly. The "runaway breakaway" fix in Sec. 4.1 ("measure the COM over robots that have not broken away") is likewise global knowledge in v1.

3. **[critical] The life-cycle "success" metric hides failure.** Fig. 3 says "every decentralized run completed." The criterion (`run_sweeps.mjs` `cycleSweep`) is only that every robot eventually reaches cycle ≥ 2 or is in stage 0. It never checks whether the slug actually reached the food. I logged the true COM–food distance when the first robot entered "grow" (arrival threshold `arrive` = 4 r):

   | Condition (n = 50) | True COM–food distance at "arrival" | Map completeness | Paper's metric |
   | --- | --- | --- | --- |
   | Oracle | 4.0, 4.0 r | — | completed |
   | Default decentralized | 8.6, 7.1 r | — | completed |
   | 0.5 Hz messaging | 12.6, 14.6 r | 0.67–0.68 | completed, *sooner* than default |
   | 5 deg/√s drift | 13.8, 13.8 r | 1.00 | completed (COM error 2.5–2.7 r) |
   | 1 Hz, 60 % loss, 3 deg/√s | 15.5, 17.4 r | — | completed (only 24–44 % ever simultaneously in "grow") |

   So the decentralized swarm "arrives" about twice as far from the food as the oracle under default settings, and three to four times as far when communication degrades. Every one of these runs would still have been plotted as a success. The 0.5 Hz runs finishing *faster* than the default shows the metric rewards breakage.

4. **[major] "Touch-only" is not true.** The conclusion (l.243) says "a swarm that senses only by touch." The robots also hear an acoustic broadcast whose range grows with the number of clickers (l.238, an idealized intensity-weighted vector sum with no occlusion or reverberation). They also use a magnetometer/IMU compass, a long-range scent sensor, and prior knowledge of N. The recommended "touch-only" channel (DESIGN.md l.133–137) is ESP-NOW **radio** that accepts a packet only when a contact coincides. That is a radio swarm with a contact filter, and the pairing protocol that would make it touch-only is left unspecified.

5. **[major] Novelty is thin, and the related work omits the closest precedents.** Sec. 2 explicitly declines to survey. Every component has well-known prior art:
   - Edge-following around a packed group of robots using only neighbour sensing is the core motion primitive of Rubenstein et al. 2014. The paper cites that work only for "shapes from local communication." That work also localizes each robot from its neighbours.
   - Estimating positions from noisy relative-vector measurements on a graph, with a fixed frame and Jacobi or Gauss–Seidel relaxation, is a studied problem (e.g. Barooah & Hespanha, "Estimation on graphs from relative measurements," IEEE Control Systems Magazine, 2007). Bearing-based network localization is another line of work. The paper cites graph SLAM instead and says it derived the step "from first principles" (l.188).
   - Slime-mold-inspired decentralized robots that move toward a goal predate this paper, from Ishiguro's group: Slimebot (cited only as "changing shape") and the *Physarum*-inspired soft robot of Umedachi et al. (Biol. Cybernetics, 2010, to my recollection).
   - Contact-based aggregation and physically connected collectives are uncited: Gauci et al., "Self-organized aggregation without computation," IJRR 2014; the Swarm-bot / s-bot line (Mondada, Dorigo et al.); and Mathews et al., "Mergeable nervous systems for robots," Nat. Commun. 2017.

   Without these comparisons, a reader cannot tell what is new beyond combining existing pieces.

6. **[major] Fidelity to *Dictyostelium* is weak where it matters.** The introduction says aggregation happens "when food runs out" (l.55). The simulation does the opposite: aggregation is triggered by food *appearing* (v3 l.227, l.236). In the organism, the slug tip acts as an organizer that relays cAMP waves, interior cells actively move, and the stalk forms through prestalk cell differentiation and death. Here the interior brakes, there is no tip organizer, and the fruiting body, the most distinctive stage, is an LED colour fade (l.129). The slug migrates to "a second food" rather than toward light or heat to a fruiting site. What remains is the vocabulary of the life cycle without its mechanisms.

7. **[major] Statistics are inadequate for the claims made.** Most results use 3 seeds, and the life-cycle results use 2 seeds per size. "Every run we tried completed" (l.131) rests on eight runs. "Grows with swarm size" rests on two points per size. The n = 50 and n = 80 completion times overlap (221–284 s vs 246–304 s). Error bars use the population s.d. (divide by n, `plot.py` l.40; `harness.mjs` `std`). With n = 2–3 this understates the spread by 22–41 %. No oracle-vs-decentralized comparison is plotted, and no sweep goes above n = 80. At n = 120 (the slider maximum), my 600 s runs did not finish within a 200 s wall-clock budget. The O(N²) all-entries gossip and per-robot map solve become a practical limit long before the "hundreds" the paper invokes.

8. **[major] The collective does nothing useful.** The slug moves at 11–17 % of a single robot's wheel speed (`slug_vs_lag.json`). Any lone robot following the same scent gets there 6–9 times faster. No task is shown where the collective outperforms its members: not transport, not coverage, not robustness. The application list (l.238) is speculative.

9. **[major] Paper and code disagree in several places, and some claims are untraced.**
   - Front settling needs `u.n ≥ max(settle, m)` (v3 l.204), not "at least three" (l.100).
   - The staleness bound (Eq. 8) ignores the up-to-1 s republish age (l.220). It predicts collapse at 1.25 Hz, yet maps are 94–97 % complete at 1 Hz. Calling this "consistent" (l.202) is generous; the real transition lies somewhere in the unsampled interval between 0.5 and 1 Hz.
   - "COM error triples" below 1 Hz (l.206): the measured rise is 0.69 → 3.22 r, about 4.7×.
   - "Completeness" is `min(1, know/truth)`, where `know` is the map size. It counts stale ghosts and caps at 1, so it cannot register false members (drift 5 gives completeness 1.00 alongside a COM error of 2.6 r).
   - DESIGN.md l.145 says COM error reaches "4–5 robot-widths" at 50 % loss, 1 Hz and fast drift. No script produces this. My nearest configuration gave 3.6 r (about 1.8 widths).

10. **[major] The hardware is unbuilt, and parts of it contradict the simulation.**
    - The sim's sensing margin `skin` = 0.35 r is 35 mm at r = 100 mm. The specified foam is 5–10 mm (DESIGN.md l.28 calls it "the sim's compliant skin margin"). Contacts are counted at 3.5–7 times the gap the hardware can feel, which inflates contact counts and gossip connectivity.
    - Mecanum rollers make a braked robot easy to push sideways (DESIGN.md l.17), yet the "interior holds still" rule depends on `brake` = 0.25.
    - Pin conflict: IMU SCL is assigned to GPIO 48 (l.88), and the note two lines later says the onboard RGB LED may be on GPIO 48 and to keep the IMU off it (l.93).
    - The DESIGN.md gossip message for 100 robots is about 2 KB (l.127), but the stated ESP-NOW packet is 250 bytes (l.37). Every exchange therefore needs several packets per neighbour at 5 Hz.
    - "Top speed ≈ 5× the sim's slug speed" (l.15) is wrong. 0.75 m/s is about 5× the sim's *wheel* speed (160 mm/s) and about 40× the slug speed (about 18 mm/s).
    - The power budget assumes light-load motors, while the core behaviour is pushing against neighbours.

11. **[minor]** The paper says the work was produced "in one afternoon" (l.57). Offered as a virtue, this undercuts confidence in how carefully the rules and parameters were explored. The 34 hand-set parameters in `P` (v3 l.101–102) have no sensitivity analysis beyond the three communication axes and tail lag.

## Requests for the next version
1. Remove every global read listed in W1, or gate each behind the oracle toggle. Rerun all v3 figures and report which ones survive. (W1)
2. Measure slug shape and speed in v3 under own-map control, next to the oracle, with the same metrics as Fig. 2. (W2)
3. Redefine life-cycle success to require that the true COM be within `arrive` of food 2 when growth begins, and that a stated fraction of the swarm grow together. Report this alongside the oracle. (W3)
4. Rename or rescope "touch-only," and specify and simulate the contact-pairing channel, including false pairings. (W4, W10)
5. Add a related-work comparison against Rubenstein 2014 edge-following and localization, graph-based relative localization, Ishiguro-group slime-mold robots, and contact-based aggregation. State the delta precisely. (W5)
6. Use at least 10–20 seeds, report sample s.d. or confidence intervals, and scale n to at least 200. (W7)
7. Show one task where the collective beats a lone robot. (W8)
8. Fix the mismatches in W9 and W10, script the DESIGN.md claim, and make `skin` match the foam thickness. (W9, W10)

## Questions for the authors
1. With `env.f1` deletion, the food-existence checks and absolute wall avoidance removed, does aggregation still converge?
2. Why is the life cycle triggered by food appearing, when the organism aggregates under starvation?
3. What happens if 20 % of robots fail mid-cycle, given that `thrN` is computed from the true live N?
4. How is the entry age computed on hardware without a shared clock?
5. Which mecanum pushability did you assume, and what happens to "interior holds still" at `brake` = 0.8?

## Why this should not be accepted
1. **The decentralization claim is not supported by the code that produced the figures** (W1). At least eight global reads drive per-robot decisions, including instantaneous food deletion that every clicking robot observes, exact food coordinates, absolute arena position, perfect odometry, a global clock and the true population size.
2. **The flagship slug result is centralized** (W2). Fig. 2 is v1, with a global COM every tick.
3. **"Every run completed" is an artefact of the metric** (W3). Under default settings the decentralized slug declares arrival 7–9 r from the food, compared with 4 r for the oracle, and 13–17 r when communication degrades. All of these count as successes, and broken communication finishes faster.
4. **The title's "touch-only" claim is false** (W4). The robots hear, smell, use a compass and know N, and the recommended channel is radio.
5. **Novelty is unestablished** (W5). Edge-following around a robot aggregate, relative-vector graph localization and slime-mold-inspired decentralized robots all exist. The paper sidesteps the comparison by declining to survey.
6. **The biology is reproduced in name only** (W6), with an inverted trigger and an LED in place of the fruiting body.
7. **Statistics are thin** (W7). The claims rest on 2–3 seeds and stop at n ≤ 80.
8. **There is no functional payoff** (W8). The swarm is 6–9 times slower than one of its own robots.
9. **The hardware is a parts list, not a validated design** (W10). It contains a pin conflict, a sensing margin that does not match the sim, and a drive train that undermines its own key rule.

A perspective may be preliminary. It may not describe its own code inaccurately, and items 1–3 do.

## What it would take to change my mind
- A v3 with every per-robot decision provably restricted to local sensing, enforced by a test that runs robot logic against a per-robot view object, and the full cycle still succeeding under an arrival-at-food criterion measured against ground truth.
- The Fig. 2 slug metrics reproduced under own-map control, within stated tolerance of the oracle, at n from 20 to at least 200, with at least 10 seeds and confidence intervals.
- A precise novelty statement against Rubenstein 2014, graph-based relative localization and the Ishiguro-group slime-mold robots, showing a capability none of them has.
- At least a bench measurement of contact detection and mecanum pushability on one or two real robots, with the sim's `skin` and `brake` parameters set from it.
- One task where the collective measurably beats a single robot.

## Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 2 |
| Significance / potential | 2 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | 2 |
| Practicality / buildability | 2 |

*Commands run:* `node /tmp/scratch-reviewer2/probe.mjs <n> <mhz> <loss> <drift> <oracle> <seed> 600` for the configurations in W3 (n = 120 timed out); `node /tmp/scratch-reviewer2/hops.mjs`; `python3 paper/tools/check_refs.py` (20 entries, 0 errors); BOM summed by hand. External citations in W5 are from memory and unverified here (network off). I am confident of Rubenstein 2014, Gauci 2014, Mathews 2017 and Barooah & Hespanha 2007, and less certain of the exact venue for Umedachi et al.
