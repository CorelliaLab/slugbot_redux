# The Advisor — Review of "Slugbot: A Touch-Only Swarm That Lives Like a Slime Mold"

**Reviewer:** The Advisor (robotics / multi-robot systems PI)  ·  **Recommendation:** Major revision  ·  **Confidence:** 4 / 5

## Summary

The submission proposes a swarm of disk robots that sense each other through eight bumper sectors. It gives local rules (interior/edge, a contact target m(d) that depends on distance from the center of mass (COM), front settling and tail lag) under which a blob migrates as an elongated "slug". These rules are extended to a staged *Dictyostelium*-like cycle: forage, click-driven aggregation, migration, an LED "stalk" and dispersal. In v3 the oracle COM is replaced by per-robot maps built from contact lists gossiped between touching robots. The repository includes three single-file browser sims, a seeded Node harness that runs the sims' own code, three sweeps behind the figures, a priced mecanum/Velostat hardware design and an agent brief. The evidence is a small number of seeded toy-physics runs, and the paper mostly presents them honestly as such. Below I list where it does not, where the paper and code disagree, and what is missing for this to become a paper I would put my name on.

## Strengths

- **The pipeline is genuinely reproducible.** I re-ran rows from outside the repo using `experiments/harness.mjs` and got bit-identical results. Slug lag 0.95 / seed 11 gave speedFrac 0.1060 and L/W 1.9595, against JSON 0.10597 and 1.95954. Life cycle N=20 / seed 22 gave slug 27.5, grow 46.5, spore 52.5 and done 76.5 s, matching `cycle_vs_n.json` exactly. Keep this design, where the harness runs the sim's own `<script>`. It is the best decision in the repo.
- **The headline numbers in Sec. 4 trace to the JSON.** L/W 1.11 → 1.99, speed 17% → 11%, head/tail about 2× at lag 0.95 (10.9 / 4.7), and the 84–100% slug fraction all check out. The refs checker passes (20 entries, 0 errors).
- **Some claims I checked hold up even though no script backs them.** I scripted the "about 9 contacts" eccentricity: the mean hop eccentricity of a 50-robot v3 slug was 8.5, 8.7 and 8.7 over three seeds. For "chains, not blobs", v1 averaged 3.73 contacts with COM pressing and 1.03 with COM cohesion off, which matches the claimed "about four" vs "under two".
- **The "Lessons" subsection (Sec. 4.1)** is the most valuable prose in the paper. Failure modes, written down with their fixes, are exactly what a successor needs.
- **The map section (Sec. 6.1)** is clearly written. It gives the plain-language version first and then the math. The Gauss–Seidel / least-squares framing is correct for what `computeMap()` does.
- **Fidelity to the original sketches is good.** The touch pixels, the conglomerate, the "initialize common heading" sketch (slide 4) and the COM "magnetic pull" all appear recognizably in the rules. The credit statement is consistent across the paper, README, CITATION.cff and site.

## Weaknesses

1. **[critical] The paper's only quantitative prediction prints without its relation symbol.** `\gtrsim` (tex:200, 202) needs `amssymb`, which is not loaded. My recompile reports "Undefined control sequence" twice. In the shipped PDF, Eq. 7 reads "f   h/(2T(1−p))" and the text reads "this gives f 1.25 Hz". A reader cannot parse the one falsifiable statement in the paper.

2. **[major] The v3 "no central planner" claim leaks ground truth into per-robot decisions.** Sec. 3 says robots sense only "a noisy direction toward a scent". The code does more:
   - The slug axis uses the true food position relative to the robot's COM estimate: `hx=env.f2.x-C.x` (v3:255). That is a range-and-bearing vector, not a direction.
   - Aggregating clickers drive straight to the exact `env.f1` even when they joined by touch far outside smell range (v3:247).
   - Growing robots steer to the exact `env.f2` (v3:261).
   - Spore "dead reckoning" is perfect, because it uses true `u.x - u.sC` (v3:265).
   - Stage-2/1 fallbacks read whether food exists anywhere in the world (`u.noF=env.f2?0:…`, v3:250).
   - The join test uses the known total swarm size N (v3:248). The sim page admits this, but the paper (tex:194) does not.

   None of this breaks the idea, but each item is an unstated assumption, and together they inflate the robustness the paper reports.

3. **[major] The "every run completed" result (Fig. 3, tex:131, 136) is close to unfalsifiable.** `done` only requires that every robot is foraging or in cycle ≥ 2 (`run_sweeps.mjs:104`). Spore ends unconditionally after 30 s (v3:270), and never-joined stragglers count as done. Growth is a fixed 6 s timer, so the "Grow" bars are constant by construction. You also ran 2 seeds per size. I added 4 more seeds at N=35, and all completed. I also ran a stressed case (60% loss, 3°/√s drift, 2 Hz), and both seeds completed, but in one of them only 24 of 35 robots ever reached Grow. That is the metric you should report: the fraction that went through grow together at the correct food, and whether the slug fragmented.

4. **[major] The cause given for migration time is confounded.** "Migration … grows with swarm size, because larger slugs move more slowly" (tex:131). But in v3 the arena area scales as `P.n*90` (v3:157), and `spawnFood2` places the second food more than 0.45·min(AW,AH) away. So migration distance grows like √N. Report migration *speed*, or fix the distance.

5. **[major] The fragility claim has no source.** "In end-to-end runs with heavy loss and drift … the 'arrived at food' rumor reached few robots" (tex:206) has no script, no parameters and no counts. `hardware/DESIGN.md:145` makes the same claim with numbers that appear nowhere in the results: "COM error grew to 4–5 robot-widths" at "50% loss, 1 Hz and fast drift". The worst COM error in `maps_vs_comms.json` is 3.35 r, which is about 1.7 widths. My stressed runs did not reproduce the failure. Either script it or delete it.

6. **[major] The headline slug result does not transfer to the robot you propose to build.**
   - Sec. 4 uses v1, which has unicycle motion, an oracle COM and a scent at infinity (`S={x:3000}`). None of this is stated in Sec. 4.
   - The hardware is holonomic, and the first build has 10 robots. The sweep used 60.
   - Sec. 4's teardrop is at lag 0.95, but the v1 slider caps lag at 0.9 (v1:102), so a reader cannot reproduce the headline shape in the UI.
   - I measured the holonomic v3 slug (preformed, 50 robots, defaults): L/W 1.76 and 1.63, speed 0.14 of wheel speed. That is encouraging, and it belongs in the paper.

7. **[major] The simulated sense of touch is really proximity sensing at the wrong scale.**
   - A "contact" registers whenever a neighbor is within `skin = 0.35 r` (v1/v3 `reach=2R+P.skin`). At r = 100 mm that is 35 mm. DESIGN.md:28 specifies 5–10 mm of foam, so the sim feels 3.5–7× farther than the hardware can.
   - The map assumes every link is exactly ℓ = 2.05 r (tex:175, v3:154), but links register out to 2.35 r. That is a systematic scale error, and it is missing from your "Where the errors come from" paragraph.
   - It probably explains part of the ≈0.65 r COM-error floor, which persists at zero drift and zero loss.

8. **[major] The controller is never written down.** The paper gives m(d) and then says "each missing contact adds inward pull, and a leash grows past the plateau" (tex:98). The actual law is the tangent/scent blend τ, gain `kin = coh + kdef·(m−n) + leash·stretch` and the lag scaling. A robotics reader cannot reimplement it from the paper. The appendix table also omits `leash`, `kdef`, `coh`, `front`, `brake` and `skin`, the last of which is physically the most consequential. Sec. 5 says the join threshold is 70%, but v2 uses 75.

9. **[major] The work is framed as touch-only, but it uses more senses, and it does not engage the literature it actually competes with.** v3 uses sound, a compass, a scent sensor and, per the hardware recommendation, a radio gated by contact. "Touch-only" in the title oversells this.
   - Related work omits the closest neighbors to Sec. 6. These are distributed network localization (e.g., Aspnes et al., "A theory of network localization", IEEE TMC 2006), bearing-based localization (Zhao & Zelazo, IEEE TAC, around 2016; please verify) and cue-based swarm aggregation (BEECLUST, Schmickl et al.).
   - The Cricket citation (tex:79) describes radio+sound ranging, which this work never uses.
   - Kilobot gradient/edge-following localization is directly comparable to your map building, but it is cited only for scale.

10. **[minor] The communication-cost claims are optimistic.** Every robot sends every entry it holds to every touching neighbor at f Hz. At N=50 that is about 1 KB per neighbor per tick, or roughly 20 KB/s per robot. That rules out IR per sector without delta sync and makes "scaling to hundreds" a bandwidth question, not just a map question.

11. **[minor] Several statements are unmeasured.**
    - "Four sweeps … remove most of the disagreement" (tex:188) has no residual vs K reported.
    - Error bars are population s.d. over n = 3 (`plot.py:40`).
    - `complete = min(1, know/truth)` (`run_sweeps.mjs:73`) clips over-inclusion of stale robots. Fig. 4 itself shows 39 robots in a map against 37 true.
    - Eq. 7 ignores the 1 s republish interval and the loss retries, whose per-hop expectation is about (1+p)/(2f(1−p)).
    - The sweep has no points between 0.5 and 2 Hz, so "consistent with" is untested.

12. **[minor] The hardware document has errors.**
    - "Top speed … about 5× the sim's slug speed" (DESIGN:15) is wrong. 0.75 m/s is about 5× the sim's *wheel* speed (1.6 r/s = 0.16 m/s), and about 30–45× its slug speed.
    - The IMU SCL is on GPIO 48 (DESIGN:88), while the note at DESIGN:93 says to keep the IMU off GPIO 48 (the RGB LED on some DevKitC-1 revisions).
    - The mux is powered from the 5 V buck (DESIGN:61) but from 3V3 (DESIGN:94).
    - The decentralized pin plan drops encoders to channel A only (DESIGN:141), which breaks the "encoder position hold" mitigation in the risks table (DESIGN:151).
    - The power budget applies buck efficiency to motors that run from the raw pack.

13. **[minor] There are figure defects.**
    - The Fig. 2 y-label is clipped ("…wheel speed" is cut off).
    - The Fig. 1 panels are tiny inside large whitespace, with no legend or scale. The "Slug" panel does not read as a teardrop, and the "Spore" panel is a ring, an artifact of a fixed `spread` radius.
    - Fig. 3 repeats "N = 20" with no seed label.
    - The Fig. 4 caption says "during migration", but `record.mjs` takes the first frame with more than 60% of robots in slug and picks the robot with the *largest* map. That is the onset of migration and a favorable pick. `record.mjs:53–54` is dead code.

14. **[minor] The harness ties results to a viewport.** Arena aspect comes from `fig.clientWidth/clientHeight` (v3:157), which the harness stubs to 900×560. A browser run at another window size is a different experiment.

## Requests for the next version

1. Load `amssymb`, rebuild the PDF, and add a check to CI that fails on LaTeX errors. (W1)
2. Add a sensing contract to Sec. 3, as a table of what each robot may read, and make the v3 code obey it. Give food a noisy bearing only, give odometry drift, and state the known-N assumption. Then re-run Figs. 3 and 5. (W2, W14)
3. Replace "completed" with outcome metrics: fraction that grew together, arrival at the correct food, slug fragments, and stragglers. Use at least 10 seeds per cell and include a stress grid. Script the rumor-fragility claim or remove it, and fix DESIGN.md:145 to match the results. (W3, W5)
4. Normalize migration distance or report migration speed vs N. (W4)
5. Redo Fig. 2 on holonomic v3 at the first-build size (N = 10) and at N = 50. State the oracle in Sec. 4, and raise the v1 lag slider to 0.95. (W6)
6. Set `skin` from the hardware, about 0.05–0.1 r. Make ℓ consistent with the contact range or estimate it from force, and add link-length error to the error analysis. (W7)
7. Write the full per-robot control law as equations and complete the parameter table. (W8)
8. Retitle or reframe as "touch-first". Add an ablation table showing which stage needs which non-touch channel. Add the localization and aggregation literature, and drop or justify the Cricket citation. (W9)
9. Test Eq. 7 directly. Sweep f finely from 0.5 to 2 Hz, and vary T and N (which changes h) to check that the threshold scales as h/T. Report bytes per second per robot. (W10, W11)
10. Fix the DESIGN.md errata and the figure defects, and choose the Fig. 4 snapshot by a stated rule, such as the median robot at mid-migration. (W12, W13)

## Questions for the authors

1. Which outcome would falsify the claim that touch maps suffice? State it before you run the next sweep.
2. Why build full link-state maps (O(N) memory and bandwidth) rather than a hop-count gradient toward the blob boundary, which also gives an inward direction at O(1) cost? You need that baseline to justify the design.
3. In Fig. 5, is the COM-error floor of about 0.65 r at zero loss and zero drift dominated by quantization or by the ℓ mismatch? A run with `skin` set to 0.05 would tell you.
4. With 10 physical robots, which of the behaviors in Secs. 4 and 5 do you actually expect to see?
5. The introduction promises "we discuss it at the end" (tex:57). Where is that discussion?

## Red pen

- **Title.** "Touch-Only" is not true of v3. Use "Touch-First", or defend the term in Sec. 3.
- **Abstract, "a $118-per-robot hardware design".** That is the camera-oracle build. The decentralized robot the paper is about costs about $158. Quote that figure, or both.
- **Abstract, "maps stay complete until messages become rarer than about one per second".** At 1 Hz maps are 96% complete; at 0.5 Hz they are 61%. Say "between 0.5 and 1 Hz (coarse sweep)".
- **tex:57, "produced in one afternoon … we discuss it at the end".** The conclusion never discusses it. Either write the promised paragraph on how early ideas should be shared, or cut the promise. The afternoon detail belongs in the AI note, not in the motivation of a science paper.
- **tex:79, "Pairing a radio packet with a sound … comes from Cricket".** Nothing in the work does this. Delete it, or say it is a future option for acoustic ranging.
- **tex:83, "reports a force in [0,1]".** The code clips at 1.5 (`Math.min(1.5,…)`). Fix one or the other.
- **tex:85–102.** Give the controller as equations, not adjectives (W8). Add "Sec. 4 uses an oracle COM" here.
- **tex:107, "migrates toward a scent".** Say "a point scent at effectively infinite distance (oracle COM, unicycle model)".
- **tex:112, "mean ± s.d.".** Say "population s.d., n = 3", or better, plot the individual seeds.
- **tex:129, "(70%)".** v2 uses 75%. Make them agree.
- **tex:131, "every run we tried".** Say "8 of 8 runs (2 seeds × 4 sizes)", and then define what "complete" means.
- **tex:131, "because larger slugs move more slowly".** This is confounded with arena size (W4).
- **tex:145, "robots hold a fixed compass heading".** Listeners rotate in stage 0. What the map needs is a known heading, not a fixed one.
- **tex:153, "during migration".** The snapshot is at slug onset, and the robot was picked for having the largest map. Say so.
- **tex:188, "remove most of the disagreement".** Measure residual vs K or soften the claim.
- **tex:194, "⌈thr·N⌉".** Add "N, the swarm size, is known a priori". This is a global assumption.
- **tex:198, "Three sources dominate".** There are four. Add link-length error (ℓ vs the contact range).
- **tex:200.** Add `amssymb`. Include the republish period in the estimate.
- **tex:202, "is consistent with".** Your sweep cannot distinguish 0.6 Hz from 1.9 Hz. Say "does not contradict" until you test it.
- **tex:206, "slugs still moved, but…".** Cite a script and numbers, or delete it.
- **tex:218, "about 1.5 hours".** Fine as order of magnitude. Add "estimate; untested".
- **tex:260–276 (table).** Add `leash` (0.4), `kdef`, `coh`, `front`, `brake` and `skin`, with physical units at r = 100 mm.
- **Fig. 1.** Crop the whitespace, add a mode legend and a 1 m scale bar, and pick a slug frame that actually shows the teardrop.
- **Fig. 2.** The left y-label is clipped. Add a third panel for head/tail width ratio, because the "teardrop" claim rests on it and L/W alone cannot distinguish a teardrop from a finger.
- **Fig. 3.** Label the seeds, mark that Grow is a fixed timer, and add a column for the fraction that grew together.
- **Fig. 5.** Add the 0.7, 1.4 and 1.7 Hz points. Show "map over-inclusion" separately instead of clipping it at 100%.
- **Code.** The one-line, minified style of `step()` is unreviewable and will not port to the C++ core you propose. Split sensing, policy and physics into named functions, and make the policy function's arguments the robot's observation vector. That gives you the sensing contract (Request 2) for free.

## What would make me proud

The version I would sign is the same idea, made honest and sharp. It has a one-table sensing contract, enforced in code, so that "decentralized" means exactly what it says. It states the control law as equations, and every parameter has a physical value at a 100 mm robot. It runs one holonomic sim with skin and pushability calibrated from a bench test on one real robot. Its results are outcome metrics with 10+ seeds, not timelines that cannot fail. It tests Eq. 7 directly by varying T and N, so the perspective contains a verified scaling law and not a back-of-envelope estimate. And it reports an ablation saying which stages of the cycle touch alone can carry, and which need sound, compass or scent. Add one bold step toward the biology: let listeners relay clicks after a refractory period, and show whether aggregation *streams* emerge. Or give front and rear robots different fates (prestalk and prespore) so the "stalk" is a behavior rather than an LED timer. Then you have a perspective that hands off a real, testable question and not just a demo. The machinery to do all of this is already in the repo, and that is the strongest argument that you can.

## Scores

| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 3 |
| Significance / potential | 4 |
| Clarity | 3 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | 4 |
| Practicality / buildability | 3 |
