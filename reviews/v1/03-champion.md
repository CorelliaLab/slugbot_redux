# The Champion — Review of "Slugbot: A Touch-Only Swarm That Lives Like a Slime Mold"

**Reviewer:** The Champion  ·  **Recommendation:** Minor revision  ·  **Confidence:** 4 / 5

## Summary

The submission asks how much of the *Dictyostelium* life cycle a swarm of wheeled robots can reproduce when each robot senses and communicates only by touch. It gives a compact rule set (interior robots brake; edge robots crawl along the mass toward a scent while pressing toward the COM; a contact target that depends on distance from the COM, Eq. 1; front settling; tail lag). In simulation, these rules make a blob migrate as a teardrop slug. The rules are extended to a full forage → aggregate (click relay plus binaural hearing) → slug → "stalk" → spore cycle. The last central component is then removed: each robot rebuilds the blob from link-state entries that are gossiped only between touching robots and relaxed by four Gauss–Seidel sweeps (Sec. 6.1). The deliverables are three single-file browser sims, a seeded headless harness that runs the sims' own code, sweeps and plots behind every figure, a $118/robot no-custom-PCB hardware design, a project site, and an agent brief. As a perspective it delivers what it promises, and the hand-off engineering is unusually strong.

## Strengths

- **The core idea is unusual and well chosen.** Touch is the only sense and the only channel. That is a tighter constraint than Kilobot-style IR neighbourhoods or the morphogen swarms of Slavkov et al., and it makes the body of the swarm its own communication network. The paper's best single idea is Sec. 6: link-state routing (OSPF) carried by epidemic gossip whose only medium is physical contact, combined with a shared compass frame, so the SLAM-like layout problem reduces to linear least squares over positions alone (Eqs. 3–6). It is simple, cheap, and new to me in this setting.
- **The paper matches the code, and I checked it.** `need()` in `sims/v3-decentralized.html:175` implements Eq. 1, including the asymmetric weight and the tail-stretched break distance. `computeMap()` (`v3:178–190`) is exactly the BFS layout plus four in-place averaging sweeps of Eq. 5, with `LINK=2.05*R` as in Eq. 4. The stage key `sk=cy*5+s` and the rumour rule `maxSk%5>=2` (`v3:165,225`) match Sec. 6.1 "Stage rumors". The defaults in `P` (`v3:101–102`, `v1:88`) match the appendix table.
- **Bit-exact reproducibility.** I re-ran `node experiments/run_sweeps.mjs cycle` on a scratch copy (10 min wall time). The regenerated `cycle_vs_n.json` is byte-identical to the committed file. Independently, I replayed three `maps_vs_comms` rows (mhz 0.5, loss 80, mhz 5; seed 11) with my own driver on the shipped harness. They match the committed JSON to every printed digit (e.g. complete 0.62397, comErr 3.1121 at 0.5 Hz). Few perspectives, and not many full papers, reach this standard.
- **The text's numbers trace to the JSON.** Sec. 4 says 17% / L/W 1.11 at lag 0, 11% / L/W 1.99 at lag 0.95, and a head about twice the tail width. The JSON means are 0.173, 1.11, 0.106 and 1.99, with head/tail 10.91/4.72 = 2.3. "Round preset wider than long": L/W 0.70. "84–100% joined": slugFrac 0.84–1.0. The figures plot these JSON values faithfully; I compared Figs. 2, 3 and 5 by eye.
- **Honest negative knowledge.** "Lessons from building the rules" (Sec. 4.1) records three failure modes (chains, fingers, runaway breakaways) and the fix for each. Other builders need exactly this, and papers rarely include it. The paper also says clearly that the "stalk" is an LED fade because wheeled robots cannot climb (Sec. 5), and that stage logic is the fragile part under heavy loss (Sec. 6.2).
- **The v3 sim does not cheat where it matters.** Under the default `opt.oracle=false`, COM and blob size come only from `u.erel`/`u.en` (`v3:248,253,258`). Heading error is applied to reported link bearings (`v3:220`), and true positions enter only through the physics, the sound field and the admitted scent/at-food sensors. (Small leaks are listed under Weaknesses.)
- **The hand-off is designed as a deliverable.** It includes `AGENTS.md` with rules, house rules and open questions; `HOW_TO_REVIEW.md` with claim→source tables and its own "known soft spots"; one implementation shared by the browser and the harness; and a deterministic reference checker (`check_refs.py`: 20 entries, 0 errors). Credit is consistent across paper, README, `CITATION.cff` and site. The inspirations (Ze Frank video, Burns et al.) are clearly marked as such.
- **The hardware is genuinely buildable.** `bom.csv` sums to $118.31 core. 10×core + $115 shared = $1,298, matching "about $1,300". The decentralized add-on is $39.76, matching "about $40 more". The power budget is internally consistent (4.4 W / 0.9 ≈ 4.9 W; 7.4 Wh / 4.9 W ≈ 1.5 h), and the plan rightly stages a camera oracle before the decentralized build.

## Weaknesses

1. **[major] The headline slug result (Fig. 2) comes from the oracle-COM, unicycle sim, and the paper does not say so where the figure appears.** `slugSweep()` uses `v1-touch-slug.html`, whose `step()` computes the true COM `C0=com()` for every robot (`v1:140`) and uses unicycle steering (`v1:168`). The hardware is mecanum with fixed heading, and the decentralized claim rests on v3. A hostile reviewer will say the slug shape was shown only with an omniscient COM. *This is fixable, and I checked that the fix works.* I ran a 50-robot preformed slug in v3 at defaults (lag 0.85) for 30 s after a 10 s settle, 3 seeds each (script `/tmp/scratch-champion/scripts/v3slug.mjs`). Own maps: speed 0.137–0.139 of wheel speed, L/W 1.51–1.62. Oracle: speed 0.128–0.132, L/W 1.50–1.54. So the decentralized maps give slugs at least as fast and as elongated as the oracle, in the holonomic sim. The authors did not report this, and it is probably the most persuasive result available to them.
2. **[major] The map-completeness metric hides over-counting, and one "finding" is true by construction.** `mapQuality()` uses `min(1, know/truth)` (`run_sweeps.mjs:68`). In my replay at defaults, 15.6% of robot-samples held *more* robots than their true contact component: stale or departed robots, as the Fig. 4 caption concedes. The cap scores these as perfect. Completeness is also a pure count, and drift only rotates link bearings (`v3:220`). So "compass drift does not shrink maps" (Sec. 6.2, Fig. 5 top-right) cannot come out any other way and should not be presented as an empirical observation. The COM-error row is the informative one.
3. **[minor] "COM error triples" understates the result.** At 0.5 Hz the mean comErr is 3.22 vs 0.69 at 5 Hz, about 4.7×. "Maps fall apart" at 0.5 Hz means 61% complete. That is accurate, but the 1 Hz point is already 95.6% / 0.96 r, so the knee lies between 0.5 and 1 Hz, and only two points are sampled below 2 Hz.
4. **[minor] The "about 9 contacts" hop estimate is unscripted (as the authors admit), but it holds up.** My script measured mean contact-graph eccentricity over slug members in the 50-robot v3 slug as 8.2–8.9 across 6 runs. That is consistent with "about 9", so the f ≳ 1.25 Hz estimate stands. It should be scripted.
5. **[minor] Small information leaks in v3 beyond the admitted scent and at-food sensors.** (a) Aggregating robots (stage 1) steer to the true food position `env.f1` from any distance once they touch a clicker (`v3:247`), not only within smell range. (b) The head direction `hx,hy` is computed from the estimated COM to the *true* food position (`v3:255`), not from local scent. (c) Growing robots steer to the true `env.f2` (`v3:261`). (d) Spore dead reckoning is perfect (`v3:265`). None of these drives the main claims, and with the food far away (b) is nearly the same as scent. A sceptic will still find them, so they should be gated or disclosed.
6. **[minor] Statistical thinness is acknowledged but should appear in the claim wording.** "Every run we tried completed a full cycle" rests on 8 runs (2 seeds × 4 sizes, Fig. 3). "Migration grows with swarm size" rests on 2 seeds per size, and the variance at N = 80 is large (slug phase 176 s vs 233 s). Also, the `done` criterion counts never-joined stage-0 robots as finished (`run_sweeps.mjs:96`), which is reasonable but should be stated.
7. **[minor] The hardware docs have small inconsistencies.** IMU SDA/SCL is assigned to GPIO 47/48 (`DESIGN.md:88`), yet the note three lines later says the onboard RGB LED may be on GPIO 48 and to "keep the IMU off it" (`DESIGN.md:93`). "Top speed ... about 5× the sim's slug speed" (`DESIGN.md:17`) should say *wheel* speed: 1.6 r/s × 0.1 m = 0.16 m/s vs 0.75 m/s, while slug speed is about 0.02 m/s. The "What the v3 sim says" paragraph (`DESIGN.md:145`) quotes a combined 50% loss / 1 Hz / fast-drift result (COM error 4–5 robot-widths) that no script produces. The abstract pairs "remove the last central component" with "$118-per-robot". That price is the camera-MVP robot; the decentralized one is about $158.
8. **[minor] Eq. 1 leaves w and the stretched distance undefined in symbols.** The code's `w = max(0, 1 + asym·f)` and the use of `dnb` (tail-stretched) for the break test are only described in words. Fig. 2's y-axis label is clipped.

## Requests for the next version

1. Add a v3 slug-shape panel or table: speed and L/W for own maps vs oracle, for a few lag values, ≥3 seeds. Say explicitly in Sec. 4 that Fig. 2 uses v1's true-COM, unicycle sim. *(W1)*
2. Report map *precision* alongside completeness (robots in the map that are not in the true component), or drop the `min(1,·)` cap. Reword the drift sentence to "drift leaves map size unchanged by construction; it bends maps, which shows up as COM error". *(W2)*
3. Change "triples" to "rises nearly fivefold". Add 0.75 Hz and 1.5 Hz points to the rate axis so the knee, and the 1.25 Hz prediction, can be tested directly. *(W3, W4)*
4. Script the hop-eccentricity measurement into `run_sweeps.mjs` (my 15-line BFS reproduces about 8.4). *(W4)*
5. Gate stage-1 and stage-3 food steering by `P.smell`, use the robot's own noisy scent for the head direction, and add encoder-like noise to spore dead reckoning. Then re-run `cycle`. Or list these simplifications in Sec. 3. *(W5)*
6. Increase cycle seeds to 5 per size and state the `done` criterion in the Fig. 3 caption. *(W6)*
7. Fix the IMU pin conflict, the "5× slug speed" wording, the unscripted DESIGN.md claim, and the abstract's price framing. *(W7)*
8. Write w(f) and the stretched distance explicitly under Eq. 1, and fix the clipped axis label. *(W8)*

## Questions for the authors

1. Did you try the full v3 cycle with the oracle on, for comparison? If the decentralized cycle times match the oracle's, as my slug-only check suggests, that is a strong sentence for the abstract.
2. How sensitive is the 70% join threshold to knowing N? Robots read the global swarm size (`thrN`, `v3:230`); the sim's note says so, but the paper does not. Is there a size-free trigger (for example, map growth plateauing)?
3. For radio-plus-contact pairing, how many simultaneous contacts per robot per second do you expect in a packed slug? That is the ambiguity budget a bench test should target.
4. Does the K = 4 relaxation matter? A one-line run at K = 1 and K = 20 would show whether COM error is dominated by layout or by staleness.

## The case for acceptance

**To the editor:** this is the kind of perspective the format exists for. It poses a crisp, unusual question: can a swarm sense, talk and coordinate *only through touch* and still run a multi-stage collective life cycle? It answers with working artifacts rather than speculation. I would make the case on four grounds.

*First, the decentralized mapping idea is the real contribution, and it is undersold.* Touch-gossiped link-state entries in a shared compass frame make self-localisation of a blob a cheap least-squares problem that a microcontroller can solve. The paper shows maps tolerate 60% message loss (99.4% complete, COM error 0.84 r) and identifies message rate as the binding constraint, with a back-of-envelope bound (Eq. 7) that matches both the measured knee and my independent measurement of hop eccentricity (about 8.4 vs the claimed 9). My additional run shows the decentralized maps drive the slug as well as an oracle does: 0.138 vs 0.130 of wheel speed, L/W 1.57 vs 1.52. That result belongs in the paper and would answer the most obvious objection.

*Second, the evidence chain is verifiable end to end.* Every figure regenerates from seeded scripts that execute the browser sims' own code. I reproduced a full sweep byte-for-byte and three map rows exactly. Every number I checked in the text traces to JSON. That is better provenance than most results papers offer.

*Third, it lowers the barrier to building.* A $118 off-the-shelf robot, with a staged camera-oracle-first build plan and a priced, mostly sourced BOM, means a lab or a well-equipped class could reproduce a 10-robot version. The risks it lists (mecanum slip under push, Velostat drift) are the right ones.

*Fourth, it is honest.* Limitations are stated in context, not only at the end. Failure modes are recorded. The stalk is called a stand-in. The AI collaboration is disclosed plainly and consistently. The weaknesses I found are framing and metric issues, not wrong results. None of them overturns a claim, and each can be fixed in a day.

## Fixes that get this over the line

Ordered by how much hostile-review risk each removes per hour of work:

1. **Add a "maps vs oracle" slug comparison in v3 (about 1 hour, mostly compute).** This neutralises "the slug only works with an omniscient COM". The harness already exposes `opt.oracle`; my 30-line script does it. Put one sentence plus a small table in Sec. 6.2, and a clause in the abstract.
2. **Disclose Fig. 2's provenance in one sentence.** "Fig. 2 uses the v1 sim with a true COM and unicycle motion; Sec. 6.2 repeats the key point in the decentralized, holonomic v3." This costs nothing and stops a reviewer from treating the gap as hidden.
3. **Fix the completeness metric and the drift sentence.** Add map precision, or report over-count share. Reframe drift as affecting accuracy, not size. This prevents the charge that the metric was built to look good.
4. **Close the small v3 leaks or list them in Sec. 3.** Either gate stage-1/3 food steering by smell range and use local scent for the head direction, or add a sentence: "the sim also gives aggregating and growing robots the food direction; a smell-range-limited version is future work." Re-run `cycle`.
5. **Script the hop count and add two rate points (0.75, 1.5 Hz).** This turns the back-of-envelope estimate into a tested prediction. That is a nice, falsifiable result for a perspective.
6. **Tighten wording:** "triples" → "nearly fivefold"; "every run we tried" → "all 8 runs (2 seeds × 4 sizes)"; the abstract price → "$118 (camera-assisted) to about $158 (fully decentralized)". Fix the GPIO 48 conflict and the "5× slug speed" line in `DESIGN.md`.

With items 1–3 done, I would argue for acceptance without reservation.

## Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 4 |
| Significance / potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 5 |
| Fidelity to the inspiration | 4 |
| Practicality / buildability | 4 |
