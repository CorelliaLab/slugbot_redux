# Self-review: Slugbot: A Touch-Only Swarm That Lives Like a Slime Mold

*December 2, 2026 · Claude Opus 5.5 reviewers, no memory of the project*

## How this review was made

Each review was written by a separate instance of Claude Opus 5.5 started fresh, with no memory of building this project and no access to the conversation that produced it. Reviewers 1–5 worked independently and in parallel on a read-only snapshot of the whole repository at commit 8033e97 (paper, simulations, experiments, hardware, site), following a shared brief and a persona. The meta-reviewer read the repository and the five reviews afterwards. Reviews are published unedited. One caveat: the reviewers are the same model that did the implementation, so they may share its blind spots. Treat this as a rehearsal for human peer review, not a substitute.

Per-review files are in this folder; the page version is at https://corellialab.github.io/slugbot/review.html. The process is described in [`SELF_REVIEW_TEMPLATE.md`](../SELF_REVIEW_TEMPLATE.md).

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

**Reviewer:** The Advisor (robotics / multi-robot systems PI)  ·  **Recommendation:** Major revision  ·  **Confidence:** 4 / 5

### Summary

The submission proposes a swarm of disk robots that sense each other through eight bumper sectors. It gives local rules (interior/edge, a contact target m(d) that depends on distance from the center of mass (COM), front settling and tail lag) under which a blob migrates as an elongated "slug". These rules are extended to a staged *Dictyostelium*-like cycle: forage, click-driven aggregation, migration, an LED "stalk" and dispersal. In v3 the oracle COM is replaced by per-robot maps built from contact lists gossiped between touching robots. The repository includes three single-file browser sims, a seeded Node harness that runs the sims' own code, three sweeps behind the figures, a priced mecanum/Velostat hardware design and an agent brief. The evidence is a small number of seeded toy-physics runs, and the paper mostly presents them honestly as such. Below I list where it does not, where the paper and code disagree, and what is missing for this to become a paper I would put my name on.

### Strengths

- **The pipeline is genuinely reproducible.** I re-ran rows from outside the repo using `experiments/harness.mjs` and got bit-identical results. Slug lag 0.95 / seed 11 gave speedFrac 0.1060 and L/W 1.9595, against JSON 0.10597 and 1.95954. Life cycle N=20 / seed 22 gave slug 27.5, grow 46.5, spore 52.5 and done 76.5 s, matching `cycle_vs_n.json` exactly. Keep this design, where the harness runs the sim's own `<script>`. It is the best decision in the repo.
- **The headline numbers in Sec. 4 trace to the JSON.** L/W 1.11 → 1.99, speed 17% → 11%, head/tail about 2× at lag 0.95 (10.9 / 4.7), and the 84–100% slug fraction all check out. The refs checker passes (20 entries, 0 errors).
- **Some claims I checked hold up even though no script backs them.** I scripted the "about 9 contacts" eccentricity: the mean hop eccentricity of a 50-robot v3 slug was 8.5, 8.7 and 8.7 over three seeds. For "chains, not blobs", v1 averaged 3.73 contacts with COM pressing and 1.03 with COM cohesion off, which matches the claimed "about four" vs "under two".
- **The "Lessons" subsection (Sec. 4.1)** is the most valuable prose in the paper. Failure modes, written down with their fixes, are exactly what a successor needs.
- **The map section (Sec. 6.1)** is clearly written. It gives the plain-language version first and then the math. The Gauss–Seidel / least-squares framing is correct for what `computeMap()` does.
- **Fidelity to the original sketches is good.** The touch pixels, the conglomerate, the "initialize common heading" sketch (slide 4) and the COM "magnetic pull" all appear recognizably in the rules. The credit statement is consistent across the paper, README, CITATION.cff and site.

### Weaknesses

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

### Requests for the next version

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

### Questions for the authors

1. Which outcome would falsify the claim that touch maps suffice? State it before you run the next sweep.
2. Why build full link-state maps (O(N) memory and bandwidth) rather than a hop-count gradient toward the blob boundary, which also gives an inward direction at O(1) cost? You need that baseline to justify the design.
3. In Fig. 5, is the COM-error floor of about 0.65 r at zero loss and zero drift dominated by quantization or by the ℓ mismatch? A run with `skin` set to 0.05 would tell you.
4. With 10 physical robots, which of the behaviors in Secs. 4 and 5 do you actually expect to see?
5. The introduction promises "we discuss it at the end" (tex:57). Where is that discussion?

### Red pen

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

### What would make me proud

The version I would sign is the same idea, made honest and sharp. It has a one-table sensing contract, enforced in code, so that "decentralized" means exactly what it says. It states the control law as equations, and every parameter has a physical value at a 100 mm robot. It runs one holonomic sim with skin and pushability calibrated from a bench test on one real robot. Its results are outcome metrics with 10+ seeds, not timelines that cannot fail. It tests Eq. 7 directly by varying T and N, so the perspective contains a verified scaling law and not a back-of-envelope estimate. And it reports an ablation saying which stages of the cycle touch alone can carry, and which need sound, compass or scent. Add one bold step toward the biology: let listeners relay clicks after a refractory period, and show whether aggregation *streams* emerge. Or give front and rear robots different fates (prestalk and prespore) so the "stalk" is a behavior rather than an LED timer. Then you have a perspective that hands off a real, testable question and not just a demo. The machinery to do all of this is already in the repo, and that is the strongest argument that you can.

### Scores

| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 3 |
| Significance / potential | 4 |
| Clarity | 3 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | 4 |
| Practicality / buildability | 3 |

---

## 2. Reviewer 2 (Hostile expert)

*Brilliant, nitpicking and negative; argues for rejection, but only with true, evidenced points.*

**Reviewer:** Reviewer 2  ·  **Recommendation:** Reject  ·  **Confidence:** 4 / 5

### Summary
The submission proposes hand-tuned local rules for disk robots with eight bumper sectors: interior robots brake, edge robots circulate, and the contact target depends on distance from the centre of mass (COM). Under these rules a simulated blob drifts toward a scent in a teardrop shape. It then scripts a five-stage "life cycle" (forage, aggregate by clicking, migrate, an LED "stalk", disperse). It also claims to remove central control: each robot floods contact lists to the robots it touches and solves for a private map. The evidence is three browser simulations with toy geometric physics, sweeps over 2–3 seeds, and a $118 hardware design that has not been built or bench-tested. The authors call it a perspective. Read as one, the core question is whether the idea is new, faithful to its biology, and supported well enough to hand off. I do not think it is any of these.

### Strengths
- The numbers trace to code, and the runs are deterministic. I re-ran the v3 life cycle at n = 50, seeds 11 and 22 (`/tmp/scratch-reviewer2/probe.mjs`), and reproduced `cycle_vs_n.json` exactly (slug 48/53 s, grow 189/185 s, done 284/221.5 s).
- The "about 9 contacts" figure in Sec. 6.1, which HOW_TO_REVIEW flags as unscripted, holds up. I measured mean hop eccentricity of 8.5, 8.7 and 8.7 in a 50-robot slug (seeds 11/22/33, `hops.mjs`).
- The BOM arithmetic is correct: core rows sum to $118.31, and ten robots plus shared gear come to $1,298.
- The limitations section is candid about toy physics. I give credit for that, but naming a weakness does not make it go away.

### Weaknesses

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

### Requests for the next version
1. Remove every global read listed in W1, or gate each behind the oracle toggle. Rerun all v3 figures and report which ones survive. (W1)
2. Measure slug shape and speed in v3 under own-map control, next to the oracle, with the same metrics as Fig. 2. (W2)
3. Redefine life-cycle success to require that the true COM be within `arrive` of food 2 when growth begins, and that a stated fraction of the swarm grow together. Report this alongside the oracle. (W3)
4. Rename or rescope "touch-only," and specify and simulate the contact-pairing channel, including false pairings. (W4, W10)
5. Add a related-work comparison against Rubenstein 2014 edge-following and localization, graph-based relative localization, Ishiguro-group slime-mold robots, and contact-based aggregation. State the delta precisely. (W5)
6. Use at least 10–20 seeds, report sample s.d. or confidence intervals, and scale n to at least 200. (W7)
7. Show one task where the collective beats a lone robot. (W8)
8. Fix the mismatches in W9 and W10, script the DESIGN.md claim, and make `skin` match the foam thickness. (W9, W10)

### Questions for the authors
1. With `env.f1` deletion, the food-existence checks and absolute wall avoidance removed, does aggregation still converge?
2. Why is the life cycle triggered by food appearing, when the organism aggregates under starvation?
3. What happens if 20 % of robots fail mid-cycle, given that `thrN` is computed from the true live N?
4. How is the entry age computed on hardware without a shared clock?
5. Which mecanum pushability did you assume, and what happens to "interior holds still" at `brake` = 0.8?

### Why this should not be accepted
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

### What it would take to change my mind
- A v3 with every per-robot decision provably restricted to local sensing, enforced by a test that runs robot logic against a per-robot view object, and the full cycle still succeeding under an arrival-at-food criterion measured against ground truth.
- The Fig. 2 slug metrics reproduced under own-map control, within stated tolerance of the oracle, at n from 20 to at least 200, with at least 10 seeds and confidence intervals.
- A precise novelty statement against Rubenstein 2014, graph-based relative localization and the Ishiguro-group slime-mold robots, showing a capability none of them has.
- At least a bench measurement of contact detection and mecanum pushability on one or two real robots, with the sim's `skin` and `brake` parameters set from it.
- One task where the collective measurably beats a single robot.

### Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 2 |
| Significance / potential | 2 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | 2 |
| Practicality / buildability | 2 |

*Commands run:* `node /tmp/scratch-reviewer2/probe.mjs <n> <mhz> <loss> <drift> <oracle> <seed> 600` for the configurations in W3 (n = 120 timed out); `node /tmp/scratch-reviewer2/hops.mjs`; `python3 paper/tools/check_refs.py` (20 entries, 0 errors); BOM summed by hand. External citations in W5 are from memory and unverified here (network off). I am confident of Rubenstein 2014, Gauci 2014, Mathews 2017 and Barooah & Hespanha 2007, and less certain of the exact venue for Umedachi et al.

---

## 3. The Champion (Ally reviewer)

*Objective, but wants good work accepted; names what's strong and the smallest fixes that pass review.*

**Reviewer:** The Champion  ·  **Recommendation:** Minor revision  ·  **Confidence:** 4 / 5

### Summary

The submission asks how much of the *Dictyostelium* life cycle a swarm of wheeled robots can reproduce when each robot senses and communicates only by touch. It gives a compact rule set (interior robots brake; edge robots crawl along the mass toward a scent while pressing toward the COM; a contact target that depends on distance from the COM, Eq. 1; front settling; tail lag). In simulation, these rules make a blob migrate as a teardrop slug. The rules are extended to a full forage → aggregate (click relay plus binaural hearing) → slug → "stalk" → spore cycle. The last central component is then removed: each robot rebuilds the blob from link-state entries that are gossiped only between touching robots and relaxed by four Gauss–Seidel sweeps (Sec. 6.1). The deliverables are three single-file browser sims, a seeded headless harness that runs the sims' own code, sweeps and plots behind every figure, a $118/robot no-custom-PCB hardware design, a project site, and an agent brief. As a perspective it delivers what it promises, and the hand-off engineering is unusually strong.

### Strengths

- **The core idea is unusual and well chosen.** Touch is the only sense and the only channel. That is a tighter constraint than Kilobot-style IR neighbourhoods or the morphogen swarms of Slavkov et al., and it makes the body of the swarm its own communication network. The paper's best single idea is Sec. 6: link-state routing (OSPF) carried by epidemic gossip whose only medium is physical contact, combined with a shared compass frame, so the SLAM-like layout problem reduces to linear least squares over positions alone (Eqs. 3–6). It is simple, cheap, and new to me in this setting.
- **The paper matches the code, and I checked it.** `need()` in `sims/v3-decentralized.html:175` implements Eq. 1, including the asymmetric weight and the tail-stretched break distance. `computeMap()` (`v3:178–190`) is exactly the BFS layout plus four in-place averaging sweeps of Eq. 5, with `LINK=2.05*R` as in Eq. 4. The stage key `sk=cy*5+s` and the rumour rule `maxSk%5>=2` (`v3:165,225`) match Sec. 6.1 "Stage rumors". The defaults in `P` (`v3:101–102`, `v1:88`) match the appendix table.
- **Bit-exact reproducibility.** I re-ran `node experiments/run_sweeps.mjs cycle` on a scratch copy (10 min wall time). The regenerated `cycle_vs_n.json` is byte-identical to the committed file. Independently, I replayed three `maps_vs_comms` rows (mhz 0.5, loss 80, mhz 5; seed 11) with my own driver on the shipped harness. They match the committed JSON to every printed digit (e.g. complete 0.62397, comErr 3.1121 at 0.5 Hz). Few perspectives, and not many full papers, reach this standard.
- **The text's numbers trace to the JSON.** Sec. 4 says 17% / L/W 1.11 at lag 0, 11% / L/W 1.99 at lag 0.95, and a head about twice the tail width. The JSON means are 0.173, 1.11, 0.106 and 1.99, with head/tail 10.91/4.72 = 2.3. "Round preset wider than long": L/W 0.70. "84–100% joined": slugFrac 0.84–1.0. The figures plot these JSON values faithfully; I compared Figs. 2, 3 and 5 by eye.
- **Honest negative knowledge.** "Lessons from building the rules" (Sec. 4.1) records three failure modes (chains, fingers, runaway breakaways) and the fix for each. Other builders need exactly this, and papers rarely include it. The paper also says clearly that the "stalk" is an LED fade because wheeled robots cannot climb (Sec. 5), and that stage logic is the fragile part under heavy loss (Sec. 6.2).
- **The v3 sim does not cheat where it matters.** Under the default `opt.oracle=false`, COM and blob size come only from `u.erel`/`u.en` (`v3:248,253,258`). Heading error is applied to reported link bearings (`v3:220`), and true positions enter only through the physics, the sound field and the admitted scent/at-food sensors. (Small leaks are listed under Weaknesses.)
- **The hand-off is designed as a deliverable.** It includes `AGENTS.md` with rules, house rules and open questions; `HOW_TO_REVIEW.md` with claim→source tables and its own "known soft spots"; one implementation shared by the browser and the harness; and a deterministic reference checker (`check_refs.py`: 20 entries, 0 errors). Credit is consistent across paper, README, `CITATION.cff` and site. The inspirations (Ze Frank video, Burns et al.) are clearly marked as such.
- **The hardware is genuinely buildable.** `bom.csv` sums to $118.31 core. 10×core + $115 shared = $1,298, matching "about $1,300". The decentralized add-on is $39.76, matching "about $40 more". The power budget is internally consistent (4.4 W / 0.9 ≈ 4.9 W; 7.4 Wh / 4.9 W ≈ 1.5 h), and the plan rightly stages a camera oracle before the decentralized build.

### Weaknesses

1. **[major] The headline slug result (Fig. 2) comes from the oracle-COM, unicycle sim, and the paper does not say so where the figure appears.** `slugSweep()` uses `v1-touch-slug.html`, whose `step()` computes the true COM `C0=com()` for every robot (`v1:140`) and uses unicycle steering (`v1:168`). The hardware is mecanum with fixed heading, and the decentralized claim rests on v3. A hostile reviewer will say the slug shape was shown only with an omniscient COM. *This is fixable, and I checked that the fix works.* I ran a 50-robot preformed slug in v3 at defaults (lag 0.85) for 30 s after a 10 s settle, 3 seeds each (script `/tmp/scratch-champion/scripts/v3slug.mjs`). Own maps: speed 0.137–0.139 of wheel speed, L/W 1.51–1.62. Oracle: speed 0.128–0.132, L/W 1.50–1.54. So the decentralized maps give slugs at least as fast and as elongated as the oracle, in the holonomic sim. The authors did not report this, and it is probably the most persuasive result available to them.
2. **[major] The map-completeness metric hides over-counting, and one "finding" is true by construction.** `mapQuality()` uses `min(1, know/truth)` (`run_sweeps.mjs:68`). In my replay at defaults, 15.6% of robot-samples held *more* robots than their true contact component: stale or departed robots, as the Fig. 4 caption concedes. The cap scores these as perfect. Completeness is also a pure count, and drift only rotates link bearings (`v3:220`). So "compass drift does not shrink maps" (Sec. 6.2, Fig. 5 top-right) cannot come out any other way and should not be presented as an empirical observation. The COM-error row is the informative one.
3. **[minor] "COM error triples" understates the result.** At 0.5 Hz the mean comErr is 3.22 vs 0.69 at 5 Hz, about 4.7×. "Maps fall apart" at 0.5 Hz means 61% complete. That is accurate, but the 1 Hz point is already 95.6% / 0.96 r, so the knee lies between 0.5 and 1 Hz, and only two points are sampled below 2 Hz.
4. **[minor] The "about 9 contacts" hop estimate is unscripted (as the authors admit), but it holds up.** My script measured mean contact-graph eccentricity over slug members in the 50-robot v3 slug as 8.2–8.9 across 6 runs. That is consistent with "about 9", so the f ≳ 1.25 Hz estimate stands. It should be scripted.
5. **[minor] Small information leaks in v3 beyond the admitted scent and at-food sensors.** (a) Aggregating robots (stage 1) steer to the true food position `env.f1` from any distance once they touch a clicker (`v3:247`), not only within smell range. (b) The head direction `hx,hy` is computed from the estimated COM to the *true* food position (`v3:255`), not from local scent. (c) Growing robots steer to the true `env.f2` (`v3:261`). (d) Spore dead reckoning is perfect (`v3:265`). None of these drives the main claims, and with the food far away (b) is nearly the same as scent. A sceptic will still find them, so they should be gated or disclosed.
6. **[minor] Statistical thinness is acknowledged but should appear in the claim wording.** "Every run we tried completed a full cycle" rests on 8 runs (2 seeds × 4 sizes, Fig. 3). "Migration grows with swarm size" rests on 2 seeds per size, and the variance at N = 80 is large (slug phase 176 s vs 233 s). Also, the `done` criterion counts never-joined stage-0 robots as finished (`run_sweeps.mjs:96`), which is reasonable but should be stated.
7. **[minor] The hardware docs have small inconsistencies.** IMU SDA/SCL is assigned to GPIO 47/48 (`DESIGN.md:88`), yet the note three lines later says the onboard RGB LED may be on GPIO 48 and to "keep the IMU off it" (`DESIGN.md:93`). "Top speed ... about 5× the sim's slug speed" (`DESIGN.md:17`) should say *wheel* speed: 1.6 r/s × 0.1 m = 0.16 m/s vs 0.75 m/s, while slug speed is about 0.02 m/s. The "What the v3 sim says" paragraph (`DESIGN.md:145`) quotes a combined 50% loss / 1 Hz / fast-drift result (COM error 4–5 robot-widths) that no script produces. The abstract pairs "remove the last central component" with "$118-per-robot". That price is the camera-MVP robot; the decentralized one is about $158.
8. **[minor] Eq. 1 leaves w and the stretched distance undefined in symbols.** The code's `w = max(0, 1 + asym·f)` and the use of `dnb` (tail-stretched) for the break test are only described in words. Fig. 2's y-axis label is clipped.

### Requests for the next version

1. Add a v3 slug-shape panel or table: speed and L/W for own maps vs oracle, for a few lag values, ≥3 seeds. Say explicitly in Sec. 4 that Fig. 2 uses v1's true-COM, unicycle sim. *(W1)*
2. Report map *precision* alongside completeness (robots in the map that are not in the true component), or drop the `min(1,·)` cap. Reword the drift sentence to "drift leaves map size unchanged by construction; it bends maps, which shows up as COM error". *(W2)*
3. Change "triples" to "rises nearly fivefold". Add 0.75 Hz and 1.5 Hz points to the rate axis so the knee, and the 1.25 Hz prediction, can be tested directly. *(W3, W4)*
4. Script the hop-eccentricity measurement into `run_sweeps.mjs` (my 15-line BFS reproduces about 8.4). *(W4)*
5. Gate stage-1 and stage-3 food steering by `P.smell`, use the robot's own noisy scent for the head direction, and add encoder-like noise to spore dead reckoning. Then re-run `cycle`. Or list these simplifications in Sec. 3. *(W5)*
6. Increase cycle seeds to 5 per size and state the `done` criterion in the Fig. 3 caption. *(W6)*
7. Fix the IMU pin conflict, the "5× slug speed" wording, the unscripted DESIGN.md claim, and the abstract's price framing. *(W7)*
8. Write w(f) and the stretched distance explicitly under Eq. 1, and fix the clipped axis label. *(W8)*

### Questions for the authors

1. Did you try the full v3 cycle with the oracle on, for comparison? If the decentralized cycle times match the oracle's, as my slug-only check suggests, that is a strong sentence for the abstract.
2. How sensitive is the 70% join threshold to knowing N? Robots read the global swarm size (`thrN`, `v3:230`); the sim's note says so, but the paper does not. Is there a size-free trigger (for example, map growth plateauing)?
3. For radio-plus-contact pairing, how many simultaneous contacts per robot per second do you expect in a packed slug? That is the ambiguity budget a bench test should target.
4. Does the K = 4 relaxation matter? A one-line run at K = 1 and K = 20 would show whether COM error is dominated by layout or by staleness.

### The case for acceptance

**To the editor:** this is the kind of perspective the format exists for. It poses a crisp, unusual question: can a swarm sense, talk and coordinate *only through touch* and still run a multi-stage collective life cycle? It answers with working artifacts rather than speculation. I would make the case on four grounds.

*First, the decentralized mapping idea is the real contribution, and it is undersold.* Touch-gossiped link-state entries in a shared compass frame make self-localisation of a blob a cheap least-squares problem that a microcontroller can solve. The paper shows maps tolerate 60% message loss (99.4% complete, COM error 0.84 r) and identifies message rate as the binding constraint, with a back-of-envelope bound (Eq. 7) that matches both the measured knee and my independent measurement of hop eccentricity (about 8.4 vs the claimed 9). My additional run shows the decentralized maps drive the slug as well as an oracle does: 0.138 vs 0.130 of wheel speed, L/W 1.57 vs 1.52. That result belongs in the paper and would answer the most obvious objection.

*Second, the evidence chain is verifiable end to end.* Every figure regenerates from seeded scripts that execute the browser sims' own code. I reproduced a full sweep byte-for-byte and three map rows exactly. Every number I checked in the text traces to JSON. That is better provenance than most results papers offer.

*Third, it lowers the barrier to building.* A $118 off-the-shelf robot, with a staged camera-oracle-first build plan and a priced, mostly sourced BOM, means a lab or a well-equipped class could reproduce a 10-robot version. The risks it lists (mecanum slip under push, Velostat drift) are the right ones.

*Fourth, it is honest.* Limitations are stated in context, not only at the end. Failure modes are recorded. The stalk is called a stand-in. The AI collaboration is disclosed plainly and consistently. The weaknesses I found are framing and metric issues, not wrong results. None of them overturns a claim, and each can be fixed in a day.

### Fixes that get this over the line

Ordered by how much hostile-review risk each removes per hour of work:

1. **Add a "maps vs oracle" slug comparison in v3 (about 1 hour, mostly compute).** This neutralises "the slug only works with an omniscient COM". The harness already exposes `opt.oracle`; my 30-line script does it. Put one sentence plus a small table in Sec. 6.2, and a clause in the abstract.
2. **Disclose Fig. 2's provenance in one sentence.** "Fig. 2 uses the v1 sim with a true COM and unicycle motion; Sec. 6.2 repeats the key point in the decentralized, holonomic v3." This costs nothing and stops a reviewer from treating the gap as hidden.
3. **Fix the completeness metric and the drift sentence.** Add map precision, or report over-count share. Reframe drift as affecting accuracy, not size. This prevents the charge that the metric was built to look good.
4. **Close the small v3 leaks or list them in Sec. 3.** Either gate stage-1/3 food steering by smell range and use local scent for the head direction, or add a sentence: "the sim also gives aggregating and growing robots the food direction; a smell-range-limited version is future work." Re-run `cycle`.
5. **Script the hop count and add two rate points (0.75, 1.5 Hz).** This turns the back-of-envelope estimate into a tested prediction. That is a nice, falsifiable result for a perspective.
6. **Tighten wording:** "triples" → "nearly fivefold"; "every run we tried" → "all 8 runs (2 seeds × 4 sizes)"; the abstract price → "$118 (camera-assisted) to about $158 (fully decentralized)". Fix the GPIO 48 conflict and the "5× slug speed" line in `DESIGN.md`.

With items 1–3 done, I would argue for acceptance without reservation.

### Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 4 |
| Significance / potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 5 |
| Fidelity to the inspiration | 4 |
| Practicality / buildability | 4 |

---

## 4. The Builder (Industry engineer)

*Doesn't care about acceptance; asks whether it will work in the real world, and where it could pay off.*

**Reviewer:** The Builder (industry robotics engineer: drivetrains, firmware, sensors, batteries, manufacturing, field reliability)  ·  **Recommendation:** Major revision  ·  **Confidence:** 4 / 5

### Summary
The repo proposes a swarm of small robots that sense each other only through a bumper ring and reproduce the slime-mold life cycle: forage, gather, crawl as a slug, "grow", scatter. It ships three browser sims, a sweep harness, and a hardware starting point (`hardware/DESIGN.md`, `hardware/bom.csv`). That design is a 200 mm mecanum robot on an ESP32-S3 with an 8-sector Velostat skin, about $118 a unit, built from breakout boards on protoboard. A $115 overhead camera "oracle" fills in for the senses touch can't give yet. A $40-per-robot add-on (IMU, two mics, buzzer) drops the camera from the control loop. I judged the hardware as a build package: will ten of these drive, feel each other, talk, and survive a day of demos? Mostly yes for a single bench unit and the camera MVP. The touch skin and the "who am I touching?" problem are not retired, and the sim assumes both away.

### Strengths
- **The BOM math is right.** I summed `bom.csv` per variant: core $118.31, shared $115.00, decentralized add-on $39.76. That gives 10 × 118.31 + 115 = $1,298.10, which matches "about $1,300" (`DESIGN.md:3`, paper Sec. 7), and $158.07 per decentralized unit matches `DESIGN.md:143`. Every qty × unit = line row checks out. Prices are dated (`DESIGN.md:5`) and estimates are flagged. That's better than most BOMs I get from startups.
- **The pin map was done by someone who has been bitten before.** It avoids the strapping pins, USB pins and octal-PSRAM pins, puts the touch mux on ADC1 because ADC2 is unreliable with the radio on, and warns about 3.3 V data into the NeoPixel (`DESIGN.md:90–97`). Four quadrature encoders fit the S3's four pulse-counter units exactly.
- **The drive numbers hold up.** 300 rpm × π × 48 mm = 0.754 m/s (`DESIGN.md:15`). N20 stall at about 0.42 A is far inside the DRV8833's per-channel rating. A 7.4–8.4 V bus with PWM capped at 80% gives about 6.7 V peak on 6 V motors, which is acceptable.
- **The firmware architecture is right.** One pure behavior core compiled into both firmware and a desktop harness (`DESIGN.md:101`), a 300 ms comms watchdog, and stops on low battery and over-force (`DESIGN.md:112`).
- **The build plan is staged sensibly** (`DESIGN.md:159–164`): one robot on the bench, measure, update the sim, then 3, then 10. The risks table names the real problems (mecanum slip, Velostat drift, sector seams).
- **The camera-MVP-first strategy is smart.** It separates "can the robots physically do this" from "can they work out where they are". That is how you de-risk a product.

### Weaknesses

1. **[critical] The sim assumes each robot knows exactly who it's touching. Hardware has no way to do that yet.** In `sims/v3-decentralized.html:215–216`, a contact pushes the true neighbor index `j` into `a.nb`. Gossip (`:224`) then only drops messages at rate `loss`. No message is ever attributed to the wrong neighbor. The recommended hardware channel is "radio + contact pairing", matched on contact timing (`DESIGN.md:133,137`). That approach works for *events*, but in a packed blob most contacts are *persistent*: interior robots brake and hold (AGENTS.md rule 1), so no fresh onset exists to pair on. Contact onset through 5–10 mm of foam, a 200 Hz scan and a baseline-tracking filter will also jitter by tens of ms, while several neighbors touch at once. Wrong edges in the contact graph corrupt every map built on top of it, and Fig. 5 / Sec. 6 never test that. This is the core risk of the decentralized story, and it's listed only as "Watch for: ambiguity" in a table.

2. **[major] The touch skin in the sim is not the touch skin in the BOM.** The sim's compliant margin is `skin: 0.35` r (`sims/v3-decentralized.html:102`, `v1:88`), which is 35 mm on a 100 mm-radius robot, and its contact force is a clean geometric ramp (`v3:214`) with no noise, threshold or drift. The hardware foam is 5–10 mm (`DESIGN.md:28`), or 0.05–0.1 r. That is below the slider minimum of 0.1 (`v1:109`). `DESIGN.md:28` calls the foam "the sim's compliant skin margin", so the doc itself claims a match that the numbers don't show. I ran v1's slug at the tail-lag default with a thinner skin, 2 seeds each (`/tmp/scratch-builder/skin.mjs`). Slug speed as a fraction of v went 0.12 (skin 0.35) → 0.17 (0.1) → 0.22 (0.05), and no robots were lost. So the rules seem to survive a realistic skin, which is good news. Still, the docs claim a correspondence that the default parameters don't have, and no run has injected sensor noise or false contacts.

3. **[major] The Velostat sandwich is the weakest physical link.** Per robot, it's 8 hand-made strips, about 75 × 20 mm, with copper tape, behind foam and an outer shell (`DESIGN.md:22–31`). Issues from experience:
   - **Low signal.** A 300–400 g robot (my estimate; no mass is given anywhere) pushing through mecanum rollers makes contact forces of maybe 1–3 N. Spread over 15 cm² behind foam, that's about 1 kPa, at the bottom of Velostat's useful range, where drift and hysteresis dominate.
   - **Preload.** The shell's tension and the curved wall press on the sandwich at rest. The baseline then varies per sector and per robot, and the fixed 10 kΩ divider (`:31`) may sit near the rail.
   - **Wear.** Copper tape peels and solder joints to the tape crack after a few thousand bumps. Velostat creeps.
   - **Geometry doesn't close.** A 200 mm outer bumper minus 2 × (5–10 mm foam + shell) leaves the wall at about 170–180 mm diameter, roughly 535–565 mm around. Eight 75 mm strips need 600 mm. The strips overlap, and the risk table's "overlap sector edges slightly" (`:153`) would short adjacent sectors' electrodes unless they are insulated.
   Nothing here is fatal for one bench unit. It's a big problem for ten units that must read the same.

4. **[major] Battery safety and charging logistics won't pass a public demo.** The design uses unprotected packs, a firmware cutoff only, and one shared balance charger (`DESIGN.md:62,155`; `bom.csv:22`). Robots that ram each other all day are exactly where you want a protection board, and a firmware cutoff does nothing for a short. One charger at about 1 h a pack means about 10 h to recharge the swarm for a 1.5 h run. Please verify that the SparkFun 7.4 V 1000 mAh pack (`bom.csv:11`) actually has a balance lead. I couldn't check offline, but I recall SparkFun's 2-cell Li-ion packs shipping with a 2-pin JST and a built-in protection circuit. If so, the doc is wrong in either direction: either the pack is protected (good, and the text should say so) or there's no balance lead and the specified charger won't balance it.

5. **[major] The decentralized pin change breaks position hold.** Freeing pins for I²S by going to single-channel encoders (`DESIGN.md:141`) removes direction sensing. The design's main mitigation for being shoved is "encoder position hold" (`:151`), and a single-channel encoder can't tell which way it's being back-driven, which is exactly the case when you're shoved. Find another route: an I²C GPIO expander for the mux select lines frees 4 pins, or move the mux select to a 74HC595.

6. **[major] The ArUco tag is probably too small for the camera.** The tag sits "in the center" of a 37 mm 12-LED ring (`DESIGN.md:72`), so the usable area is under about 23 mm. The 10-robot sim arena is 38 × 24 r, about 3.8 × 2.4 m (I measured `AW`/`AH` via the harness). Seen through a 1080p wide-angle webcam, that's about 2 mm per pixel, so the tag is about 10 px across. A 4×4 ArUco needs 6 cells across, so that's under 2 px per cell. Detection will drop out and yaw will be noisy, and yaw is the heading-hold input in the camera MVP. Use a 60–80 mm tag on the cap and put the LEDs around it or beside it.

7. **[minor] The IMU pin is contradicted by its own note.** IMU SCL is on GPIO 48 (`DESIGN.md:88`), but `:93` says the onboard RGB LED may be on 48 and to "keep the IMU off it". Pick 38/47, or say which board revision you assume.

8. **[minor] Power-budget bookkeeping.** The 90% buck efficiency is applied to the motors (`DESIGN.md:58`), but the motors run straight off the pack (`:60`). "18 mA per LED at full brightness" (`:57`) is one color channel; white is about 3× that. The net result, about 1.5 h, is plausible for gentle driving. Pushing contacts runs motors toward stall (0.42 A each, about 10 W for four), so heavy-contact runtime could be closer to 45 min. Nobody has measured it.

9. **[minor] The 10-robot build is below the swarm sizes the paper studies.** `cycle_vs_n.json` starts at N=20. I ran v3 at N=10/15/20 (3 seeds each, `/tmp/scratch-builder/n10.mjs`). Every run completed the cycle (N=10 finished at 40–63 s of sim time, max slug fraction 0.70–0.90), and the N=20 seeds 11/22 reproduced the committed JSON exactly. So the plan works in sim at 10. But a 10-robot "slug" has one or two interior robots, which makes the teardrop visually weak. The money shot needs 20–30 units, and that changes the build-cost math (see below).

10. **[minor] Sound and EMI.** No snubber caps on the N20s, and two MEMS mics about 100 mm from four brushed motors and rattling mecanum rollers (`DESIGN.md:139`). Expect to stop and listen. Put 100 nF across each motor and run the click detector only while the wheels are still.

### Requests for the next version
1. Add a "misidentified contact" rate to v3 gossip (assign a wrong ID to a fraction of edges, not just drop them) and sweep it next to `loss` in Fig. 5. State the pairing error rate the hardware must hit. (W1)
2. Bench-test radio pairing on **persistent** contacts. Better: add an active handshake. Each robot modulates its own push in a short ID-coded "wiggle" (or its LED/IR), and neighbors correlate it on the matching sector. That keeps it touch-only, which is on-theme. (W1)
3. Set the sim's default `skin` to the hardware foam thickness (or change the foam), lower the slider minimum, and add per-sector noise, threshold and drift to the contact model. Then rerun Figs. 2 and 5. (W2)
4. Build one bumper sector and publish a force-vs-ADC curve plus a 1,000-bump drift log before cloning it ten times. Keep a plan B in the BOM (W3; see "Will it fly?").
5. Specify protected packs or a $1–2 2S BMS per robot, and charge in the robot through a dock or pogo pins. Fix the pack/charger mismatch. (W4)
6. Keep quadrature encoders in the decentralized variant (I/O expander). (W5)
7. Resize the tag and check the camera's pixels per tag for the arena size. (W6)
8. Fix GPIO 48 and the power table. Give a target robot mass. (W7, W8)

### Questions for the authors
- What is the target robot mass, and the actual push force a crawler can apply through the rollers? Everything about touch sensitivity hangs on that number.
- Is the 0–1 force value actually used by the rules, or only contact/no-contact per sector? If the latter, the skin can be much simpler (see below).
- For radio pairing in a jammed blob: what fresh event do interior robots pair on?
- Is the BNO085's world-aligned heading meant to come from the magnetometer (unreliable indoors near motors and rebar) or the gyro (drifts per robot)? The map builder needs a common "north" for all robots (`DESIGN.md:127`).

### Will it fly?
Component by component, for a 10-unit build:

| Item | Verdict | Notes |
| --- | --- | --- |
| BOM totals | **Flies** | Arithmetic verified (above). Add 15–25% for shipping, tax, spares and the motors you'll burn. Real cash is about $1,500–1,700 for ten. Labor is the hidden cost: 8 hand-made Velostat sectors, 4 encoder harnesses and about 40 protoboard joints per robot is 4–6 h a unit, so a week for ten. |
| ESP32-S3 DevKitC + pin map | **Flies, with fixes** | Clean except GPIO 48 (W7) and the single-channel encoder swap (W5). LEDC has 8 channels and the motors use all 8 if every IN pin gets PWM. Put motors on MCPWM so the buzzer has a channel. |
| N20 + 48 mm mecanum + DRV8833 | **Flies** | Ratings match. Mecanum on hard floors only, as stated. Mecanum hubs on 3 mm N20 D-shafts loosen; use set-screw or epoxied adapters, not a press fit. Note on "braked robots slide": with all four motors actually holding (brake mode, 50:1 gearbox), a mecanum base resists translation better than the doc suggests. Creep comes from roller play and floor slip. Measure it; don't assume it. |
| Velostat skin | **Shaky** | W3. For the demo, the most reliable cheap alternative is a *floating rigid bumper* on springs with 8 microswitches or slotted optical interrupters (Roomba-style: binary per sector, effectively zero drift, about $3 a robot). If you need force magnitude, mount the rigid ring on 3–4 small load cells or use Hall sensors + magnets on a compliant mount. Either way the sensors sit off the wear surface. Velostat stays a fine research option, but not plan A for ten identical units. |
| Mux + ADC readout | **Flies** | 9 channels at 200 Hz is trivial. Add a 100 nF cap at SIG and a few µs of settle time after each mux switch; the 25 kΩ battery-divider source impedance needs it. |
| Power | **Flies electrically, fails operationally** | 1.5 h is plausible on paper, but unprotected packs plus one charger is a safety and logistics problem (W4). The Mini360 is fine for this load, though its real continuous rating is well below the "3A" on the label. |
| Camera oracle + ESP-NOW | **Flies, after the tag fix** | 160 B per frame at 30 Hz is nothing. ESP-NOW broadcast has no ACK; the 300 ms watchdog covers it. The tag size is the problem (W6). |
| Decentralized gossip | **Flies at 10, not at 100** | Entries are 10–20 B, so the full table is about 2 KB at 100 robots (`DESIGN.md:127`). Full-table exchange at 5 Hz across 100 robots is about 1 MB/s of shared 2.4 GHz air. ESP-NOW's default rate won't carry that; send deltas only. IR per sector (`:134`) with TSOP-style receivers gives a few hundred bytes/s at best and works only with deltas. |
| Contact pairing | **Unproven** | W1. This is *the* risk. |
| Mics + buzzer | **Probably flies** | A 200 mm baseline gives about 0.58 ms max TDOA, about 28 samples at 48 kHz: enough. Stop-and-listen and motor caps are needed (W10). |
| Mechanical | **Flies** | Track width math is plausible. Bumpers at 40–70 mm on every unit so bumpers meet bumpers is the right call. Sector strips don't fit the wall circumference (W3). The top deck lifts off on JSTs, which is good for service. |

**Bottom line:** one bench robot and a 3–10 robot camera-MVP demo are buildable from this doc in a few weeks by a competent hobbyist. The decentralized version is a research project gated on contact identification.

### Where this could make money or make noise
Ranked by how close it is:

1. **Museum, science-center and art installation (closest).** Twenty to thirty glowing pucks that clump, crawl as a slug and scatter is a crowd-pleaser, and touch-only means visitors can safely shove them and become part of the swarm. *Missing:* a robust bumper (switch-based), protected batteries with auto-docking for unattended operation, 20+ units, enclosed shells, and a fault mode where a dead robot gets treated as an obstacle.
2. **Education kit (swarm robotics / emergent behavior / biology crossover).** At $118 it lands in the same price band as existing classroom robots, and the browser sims are already the curriculum. *Missing:* a $5 custom PCB to replace the protoboard (assembly drops from hours to minutes), a snap-fit chassis, a block-coding layer over the behavior core, and lesson plans.
3. **Research platform for dense-contact swarms.** Most lab swarm platforms avoid contact; this one is built around it. *Missing:* measured skin characteristics, the C++ behavior core with a sim-in-the-loop test, and a published repeatability dataset (same seed, same start, ten runs).
4. **Industrial: cooperative pushing and dense-packing logistics** (many small units moving a pile or bulk goods as a blob, or squeezing through clutter where line-of-sight sensing fails), plus spill/leak search per AGENTS.md Q8. *Missing:* almost everything: payload, a real-world sensor for the "food" gradient (`DESIGN.md:124` admits it's open), floors that aren't melamine. Treat this as a pitch slide, not a roadmap.

### Small additions with big payoff
The shortest path to a demo that wins over industry people:
1. **One robot, one video, one plot.** Drive it into a wall on each sector and show eight clean, repeatable contact traces, plus a 1,000-bump drift log. That single plot answers the first question every hardware person will ask.
2. **Three robots doing interior-hold plus edge-crawl under the camera oracle,** filmed overhead with the sim playing side by side. Sim-to-real agreement on one behavior beats a paper full of sweeps.
3. **Switch-bumper fallback in the BOM** (about $3 a unit), so the demo doesn't depend on Velostat calibration.
4. **A $5 two-layer carrier PCB** (DevKit socket, drivers, mux, buck, JSTs, BMS). It turns a weekend of soldering per unit into 20 minutes, and it's what makes "20 units" believable.
5. **A pairing-error sweep in v3** (Request 1). It tells you whether the cheap radio route is good enough before anyone builds IR rings.
6. **A charging dock or pogo-pin pad** where sporulation sends robots home. It fits the life-cycle story and fixes the logistics.

### Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 3 |
| Significance / potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 |
| Fidelity to the inspiration | n/a |
| Practicality / buildability | 3 |

---

## 5. The Naturalist (Subject-matter expert (Dictyostelium biologist))

*Checks fidelity to the real slime mold and suggests biology worth borrowing.*

**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*)  ·  **Recommendation:** Minor revision  ·  **Confidence:** 4 / 5 (high on the biology, lower on the robotics, which I did not try to assess)

### Summary
The submission proposes a swarm of wheeled robots that sense and talk only through touch (plus, in v3, clicks heard by two microphones), and asks how much of the *Dictyostelium discoideum* life cycle such a swarm can re-enact. It delivers a set of local contact rules that make a packed blob crawl as a teardrop "slug" (v1), a five-stage life cycle of forage, aggregate, slug, "grow" and spore with a central oracle (v2), and a version with no oracle where each robot rebuilds the blob from gossiped contact lists (v3). The paper is open that it is a perspective, and the repository is unusually easy to pick up. My review asks one question: how faithful is the borrowed biology, and where could the real organism improve the robots? Short answer: the introduction describes the organism correctly, but the simulated cycle reverses the role of food at two points and leaves out the two features that make *Dictyostelium* interesting as a collective: excitable relay waves and division of labour. The good news is that both are cheap to add, and both suit a touch-only machine.

### Strengths
- **The introduction gets the organism right.** `paper/slugbot.tex:55` states that aggregation starts "when food runs out," that the signal is relayed cell to cell, and that the slug moves toward light and heat. The cited sources are real and fit the claims: Kessin 2001, Gregor et al. 2010 (*Science* 328:1021) on the onset of collective cAMP pulsing, and Nakagaki et al. 2000 (*Nature* 407:470) on *Physarum* maze-solving (`paper/refs.bib:5–32`).
- **The v2 relay is a recognisable analogue of streaming.** In `sims/v2-life-cycle.html:198–203`, every listener repeats the signal hop by hop and each robot steers toward the robot it heard from. That is the logic of cAMP relay and of the head-to-tail streams it produces. The page itself says it looks "like the real slime mold's chemical relay" (`v2:85`), and that is fair.
- **Contact-dependent cohesion is a good fit.** The contact target m(d) (Eq. 1) and the "press toward the COM, not toward whatever you touch" lesson (Sec. 4.1) do roughly what EDTA-resistant cell–cell adhesion does after aggregation begins: they turn a loose stream into a coherent mass. The "chains, not blobs" failure mode recalls real streams.
- **The front-settling rule makes something like a tip.** Requiring three contacts to settle at the front (`slugbot.tex:100`) gives a defined, densely packed leading region, the beginnings of an anterior organiser.
- **Stragglers are honestly reported.** 84–100% of robots join (`experiments/results/cycle_vs_n.json`, `slugFrac` 0.84–1.0). This matches biology: real aggregations always leave non-aggregating cells behind, and these are now thought to have ecological value as a "loner" population.
- The paper is modest about its toy physics (Sec. 8). As a biologist I found it a pleasure to read: it is clear, well cited, and never claims more than it has.

### Weaknesses
1. **[major] Food is the cause of aggregation in the sims but its absence is the cause in the organism.** In v2, food appearing switches the stage to Aggregate and robots gather *on* the food (`v2:195–204`). In v3, "the first robot at the food clicks" (`v3:236`; README line 5; Fig. 1 caption). In *Dictyostelium* it is the other way round. Amoebae feed and divide while bacteria last. Starvation triggers the developmental programme, and aggregation centres form wherever pacemaker cells first begin to pulse cAMP, not at food. The paper's own introduction (`slugbot.tex:55`) states the correct version, so the text and the sims contradict each other. This matters for the title claim "lives like a slime mold," and it also costs the robots a useful behaviour (see Borrow #2).
2. **[major] The slug is sent to "a second food," and growth starts there.** In v2, `setStage(2)` spawns food 2 and `setStage(3)` fires when the COM reaches it (`v2:156,206`). v3 has the same logic (`v3:168,258`). Real slugs do not migrate toward food. They leave the feeding zone and move toward light, heat and the open surface, guided by phototaxis and thermotaxis. Culmination happens where conditions favour spore dispersal: overhead light, low ambient ammonia, and drier air are the classic cues. It does not happen at a food source. Spores germinate when food is present. If the robots need a target for an application, that is fine, but it should be called a *dispersal site*, and "arrival" should be judged by the tip sensing that the gradient has stopped improving, not by map distance from the COM to the food.
3. **[major] The "click relay" is not an excitable relay.** In v3, each clicking robot clicks continuously about every 0.5–0.7 s (`v3:246`), and recruitment happens only through touching a clicker (`v3:236`). Nothing in it corresponds to the features Gregor et al. describe and the paper cites as inspiration (`slugbot.tex:71`): a threshold response, amplification, a refractory or adaptation period, and propagating waves. Without refractoriness there are no waves. Without waves the robots lose the single best directional cue the organism uses, namely which side the pulse arrived from first. That cue is available to touch-only robots (Borrow #1). Note that `hardware/DESIGN.md:139` already mentions a "refractory pause after each click," which the sim does not implement.
4. **[major] Every robot is identical for the whole cycle, so there is no cell-type differentiation.** In the organism, cells in the mound sort into prestalk cells (about a fifth, which become the anterior tip) and prespore cells (the rest, behind). The proportions regulate: cut a slug in two and each half restores a tip and roughly normal proportions. At culmination, prestalk cells form the stalk and die so that the spores are lifted. This altruism is the defining feature of the social amoebae. The sims have one robot type, and the "stalk" is a uniform LED fade (`v2:220`, `v3:260`). The paper describes it as "a stand-in for a stalk" (`slugbot.tex:129`), which is honest, but division of labour is the part of the biology most likely to give a robot swarm something new.
5. **[minor] The slug's shape is reversed.** The paper reports "a head about twice as wide as its tail" (`slugbot.tex:107`, Fig. 2). A migrating *Dictyostelium* slug is roughly cylindrical, with a narrower, raised anterior tip that leads and organises, and a blunter rear. A wide packed head and thin tail is closer to a comet than to a grex. This is fine for robots, but "teardrop slug" should not be presented as a copy of the real shape.
6. **[minor] In the sims bigger slugs are slower; in the organism they tend to be faster.** The paper says migration time grows with N "because larger slugs move more slowly" (`slugbot.tex:131`). Migration durations from `cycle_vs_n.json` (grow minus slug) are 19–62 s at N=20 and 177–226 s at N=80. I did not check whether the distance to the second food scales with N, so the cause is unverified. In *Dictyostelium*, my recollection is that larger slugs migrate faster (Bonner, Koontz & Paton, *Mycologia* 1953; please verify). A plausible cause of the difference is rule 1: interior robots brake (`slugbot.tex:85`), so thrust comes only from the perimeter (about √N) while the mass to be moved grows with N. In the slug, essentially all cells crawl, with the anterior cells contributing disproportionately. I am fairly but not fully confident of that division of force.
7. **[minor] The size threshold uses a global count.** The slug starts when a robot's map holds 70% of the known total N (`v3:248`, `slugbot.tex:194`). Cells never know N. Group size in *Dictyostelium* is regulated locally. A secreted "counting factor" causes oversized streams to break up into several aggregates, and density is sensed through secreted factors such as conditioned-medium factor. The global threshold also prevents the multiple-slug and competing-centre behaviours that AGENTS.md lists as open question 7.
8. **[minor] Spores actively drive themselves apart** (`v3:263–270`). Real spores are passive. Animals, water, or the height of the stalk disperse them, and spores germinate only when they sense food. That is a free cue for ending the robots' "spore" stage (Borrow #2).

### Requests for the next version
1. Either make aggregation starvation-triggered (Borrow #2) or say plainly in the abstract, introduction and Fig. 1 that food is used as an aggregation beacon, *unlike* the organism. (W1)
2. Rename "second food" to "dispersal site" or "light/heat source," and add one sentence on what triggers culmination in the real organism. (W2, W8)
3. Implement the refractory pulse relay that `hardware/DESIGN.md:139` already describes: fire on threshold, go quiet for a refractory period, steer toward the side the pulse arrived from first. Report whether waves appear and whether the front/back turning manoeuvre (`v3:240`) becomes unnecessary. (W3)
4. Add a two-type option, prestalk-like versus prespore-like, with regulated proportions, and say what each type does in migration and culmination (Borrow #3). (W4)
5. Correct the shape and size claims in Sec. 5. "Teardrop" is fine as a robot shape, but drop the implied match to the slug. Run one experiment with interior robots pushing forward weakly to test the √N explanation of slow large slugs. (W5, W6)
6. Replace the global N threshold with a local criterion. Test whether large swarms then split into several slugs, as real large aggregates do. (W7)
7. Add a short "biology vs. robot" table to the paper, like the one below, so readers can see at a glance what is borrowed and what is not.

### Questions for the authors
1. Was gathering on food a deliberate engineering choice, for example to give the swarm a task, or a slip in translation? The introduction suggests you know the biology, so I suspect the former. Please say so.
2. Do the v3 robots ever form streams, or do they arrive one by one as independent listeners? Streams are the visible signature of relay. In v2 you have them by construction.
3. The design document mentions a refractory pause, but the sim clicks continuously. Which do you plan to build?
4. When a slug splits by accident (Sec. 8 lists splitting as an open topic), does each fragment carry on? In the organism, each fragment regenerates a tip. What does each robot fragment do?
5. Did the original undergraduate slides (`media/inspiration/`) intend food at the aggregation centre? I did not read them in detail.

### What the biology actually does

| Biological stage / mechanism | What the paper / sims do | Accurate? | What's missing |
| --- | --- | --- | --- |
| **Vegetative growth**: amoebae eat bacteria and divide | "Forage" is a random walk with no food until it appears (`v2:195`, `v3:227`) | Partly | Feeding with no aggregation. Robots could "feed" (charge, do tasks) while scattered. |
| **Starvation triggers development** (hours of starvation before signalling starts) | Food appearing triggers aggregation | **No, inverted** | A hunger timer: the absence of food triggers aggregation (Borrow #2) |
| **Pacemakers / aggregation centres** arise spontaneously; high-frequency centres dominate | The centre is wherever the food is; one centre | No | Self-chosen centres. Competition by pulse frequency. Several centres in large populations. |
| **cAMP relay**: threshold, amplification, refractory period, outward waves (spirals and concentric rings) | v2: hop-by-hop relay of a range signal. v3: continuous clicks, recruitment by touch. | v2 partly; v3 no | Refractoriness, propagating waves, wave-direction cue (Borrow #1) |
| **Chemotaxis** up the rising wavefront; adaptation stops cells reversing on the back of the wave | Binaural steering toward summed loudness, with a rotate-to-resolve manoeuvre | Analogous | Using pulse *arrival order*, not loudness, for direction |
| **Streaming**: head-to-tail chains, contact-dependent adhesion | v2: follow the robot you heard from (chains). v3: not explicit. | v2 yes | Head-to-tail "follow the robot that touched you with the pulse" in v3 |
| **Group-size regulation** (counting factor breaks up big streams; density sensing) | 70% of known global N | No | A local size criterion, allowing several slugs |
| **Mound and cell sorting**: prestalk cells move to the top and form the tip | None. All robots identical. | No | Two types sorted by differential motility or adhesion (Borrow #3) |
| **Tip as organiser**: a transplanted tip induces a new axis; waves start at the tip | The front is defined by the scent direction; packed front via the settle rule | Partly | A tip identity that persists and leads, and regenerates if lost (Borrow #4) |
| **Slug shape**: cylindrical, narrow raised tip, sheath, slime trail | Wide head, tapering tail ("teardrop") | **No, reversed** | Narrow leading tip |
| **Slug motility**: most cells crawl; anterior cells especially | The interior brakes; only edge robots crawl | No | Interior robots pushing forward weakly (Borrow #5) |
| **Phototaxis / thermotaxis**, toward the surface and away from the feeding zone | Scent toward "second food" | Mechanism OK, target wrong | A target that means "good place to disperse"; sensing at the tip |
| **Migration vs. culmination switch** (light, ammonia, humidity) | Starts when the COM is within a distance of the food | No | Local cue: the tip senses the gradient has plateaued |
| **Culmination**: prestalk cells form a stalk and die; prespore cells are lifted | Uniform LED fade | Symbolic only | A sacrificial "stalk" subset with a real job (Borrow #3) |
| **Spores**: passive dispersal; germinate when food is sensed | Spores drive apart by dead reckoning to a set distance | Partly | Germination gated on sensing food (Borrow #2) |
| **Cheaters and kin recognition** (polymorphic adhesion proteins such as TgrB1/TgrC1; cheater mutants over-represented in spores) | None | n/a | Authentication / fault tolerance (Borrow #6) |

### Borrow these next
Ranked by what I expect each to give the robots, most first.

**1. Excitable pulse relay with a refractory period.** This is the heart of *Dictyostelium* aggregation, and it suits your constraints better than continuous clicking. Each robot has three states: quiet, firing and refractory. A quiet robot that receives a pulse (a click it hears, or a "pulse" bit passed by touch) fires once after a short delay and then ignores all pulses for a refractory period several times longer than one relay hop. Pulses then travel outward as waves and cannot travel back. A robot gets its direction cue from *which way the wave came*: for a touch-only robot this is the sector that delivered the pulse first, and for the microphones it is the side whose click arrived first. Either way there is no front/back ambiguity, so the rotate-in-place manoeuvre (`v3:240`) may disappear. Streams then form for free: a robot moves toward its upstream neighbour, and its downstream neighbour follows it. Let a centre's pulse rate rise with its size and let higher-frequency centres win, and you also get competing-centre resolution, AGENTS.md open question 7. Gregor et al. (already cited) is the right starting point for the threshold and synchronisation dynamics.

**2. Starvation as the trigger, and food-gated germination.** Give each robot a hunger variable that resets when it senses food, or charges, or completes a task, and that rises otherwise. Past a threshold, a robot becomes competent to relay. The first robots to cross a second, higher threshold, or simply chance, become pacemakers. This makes the cycle meaningful in an application: robots spread out and work while resources last, then gather when there is nothing left to do locally, then carry the collective somewhere new. At the end, spores need not drive a fixed dead-reckoned distance. They disperse, and each "germinates" (resumes foraging) only where it senses food, which matches the real spore's behaviour. It also fixes W1 and W8 at once.

**3. Two cell types, a regulated ratio, and a sacrificial stalk.** Let roughly 20% of robots become "prestalk" during aggregation, chosen by a local cue such as arrival order or a random draw tuned to the ratio. Prestalk robots sort to the front, either by moving faster or by obeying a stronger forward rule. They carry the sensing and steering, and at culmination they *stay behind* as fixed infrastructure: a chain of stationary robots from the old site toward the new one, acting as a landmark, a communication relay line, or a marker of the found resource. The other 80% are the "spores" and leave. A 2D swarm cannot lift anything, but this is the functional point of a stalk: a few individuals give up their mobility so the rest can be delivered elsewhere. Regulation is the important detail. If the slug splits, or prestalk robots fail, prespore robots near the new front should convert to restore the ratio, as each half of a cut slug does.

**4. A persistent tip that organises.** At the moment the front is defined by whichever side faces the scent. In the organism the tip has its own identity: it starts the waves, sets the direction, and a slug without one stalls until it makes another. A small group of front robots could keep a "tip" flag that spreads backward as a gradient (hop count from the tip, which your gossip already supports). The rear robots would then steer by that gradient instead of each sensing the scent. This reduces how many robots need the expensive target sensor, matching phototaxis, where sensing is concentrated at the anterior. It also gives a clean, local rule for starting growth: the tip sees no further improvement in the gradient.

**5. Let the interior crawl.** Replace "interior robots brake" with "interior robots push forward weakly toward the tip." Biologically this is closer to the truth, and it may reverse the speed-versus-size trend (W6), since thrust would scale with N rather than with the perimeter. I am confident that slug cells are motile throughout. The relative contribution of anterior and posterior cells is still debated, so treat this as a hypothesis to test in simulation.

**6. Kin recognition and cheater resistance.** Real aggregates mostly exclude non-kin through polymorphic adhesion proteins, and cheater strains that avoid the stalk and over-contribute to spores are well documented. For robots the same problem appears as faulty or adversarial units that broadcast false stage rumours. Your rumour rule adopts any larger κ (`slugbot.tex:196`), so one bad robot could trigger sporulation in everyone. A biological fix is to accept stage changes only from robots you have touched recently, or to require a quorum of touching neighbours. This is lower priority for a first build, but it is a natural robustness section for a full paper.

**7. (Stretch) Self-limiting ammonia-like spacing between slugs.** Slugs release ammonia, which is thought to help orient and space them and to delay culmination. I am moderately confident of the spacing role and less sure of its details. A weak "repel other slugs" signal could keep several slugs from merging, which matters once Borrow #1 yields several centres.

### Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness (claims match evidence) | 3 |
| Significance / potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 (judged from repo layout; I did not rerun the sweeps) |
| Fidelity to the inspiration | 2 |
| Practicality / buildability | n/a |

---

## 6. The Postdoc (Meta-reviewer)

*Reviews the reviewers and turns them into a plan that lifts the next version to a serious journal.*

**Reviewer:** The Postdoc (meta-reviewer)  ·  **Recommendation:** Major revision  ·  **Confidence:** 4 / 5

### The short version

The news is better than five reviews make it look. Nobody found a wrong number. Every reviewer who re-ran something got bit-identical results, and I did too. The problem is the words around the numbers. "Touch-only", "no central planner" and "every run completed" each say more than the code supports, and Reviewer 2 caught all three. The code is easy to fix, and part of the fix is already sitting in your harness. When I ran the v3 slug on the robots' own maps, it was as fast and as long as the oracle slug. You never reported that, and it is the best answer to Reviewer 2's strongest attack. So this is a major revision because of how much needs to change, not because anything is broken. Expect two to three focused weeks. Most of it is honesty work (a sensing contract, outcome metrics, more seeds), plus one or two bold steps toward the biology. Those are what move this from "neat demo" to "a question other labs will want to answer."

### Where the reviewers agree

All five reviewers, including the Champion, independently converge on six points:

1. **Reproducibility is excellent.** The Advisor, Reviewer 2, the Champion and the Builder each reproduced committed JSON exactly. The Champion regenerated all of `cycle_vs_n.json` byte for byte. The design choice where the harness runs the sim's own `<script>` (`experiments/harness.mjs`) is praised by everyone. Keep it.
2. **v3 reads global state that the paper does not disclose.** The Advisor (W2), Reviewer 2 (W1) and the Champion (W5) list largely the same lines: exact food positions at v3:247, 255 and 261, perfect spore dead reckoning at v3:265, and N known a priori at v3:230/248. They disagree only on how much it matters.
3. **Fig. 2 is an oracle-COM, unicycle result from v1**, and Sec. 4 does not say so (Advisor W6, Reviewer 2 W2, Champion W1).
4. **The life-cycle "completed" metric is too weak** (Advisor W3, Reviewer 2 W3, Champion W6). Eight runs, two seeds per size, and a `done` test that cannot fail on outcome.
5. **The sim's skin does not match the foam** (Advisor W7, Reviewer 2 W10, Builder W2). 0.35 r is 35 mm, while the spec is 5–10 mm.
6. **The hardware doc has small errors.** The GPIO 48 conflict, "5× slug speed" and the unscripted claim at DESIGN.md:145 were each flagged by three or four reviewers.

Four reviewers also want "touch-only" softened, and three note that the Eq. 7 test is coarse (no rate points between 0.5 and 2 Hz).

### Where they disagree, and who's right

**1. Is the decentralization claim fatally broken (R2) or a set of small leaks (Champion)?**
Reviewer 2 counts eight global reads and calls the claim "not established". The Champion calls them minor because COM and blob size come only from the robots' maps. *Verdict: the Champion is right about the mechanism and Reviewer 2 is right about the paper.* The core of the claim is that the slug runs on maps rather than a true COM, and that survives. I ran a preformed 50-robot slug in v3 for 30 s after a 10 s settle, 3 seeds. On own maps, speed was 0.147–0.149 of wheel speed and length/width (square root of the eigenvalue ratio) 1.51–1.70. Under the oracle, speed was 0.131–0.140 and length/width 1.59–1.64. That is the same direction as the Champion's numbers. Still, the paper's words ("only a noisy direction toward a scent", "remove the last central component") are false as written while v3:247/255/261/265 exist. A perspective may simplify. It may not misdescribe its own code. Fix the code, don't argue about the wording.

**2. Is "every run completed" an artefact of the metric?**
Reviewer 2 says yes, with a table. The Champion calls `done` "reasonable but should be stated." *Verdict: Reviewer 2 wins, with one nuance.* I reproduced R2's numbers myself (n = 50, true COM of slug members to food 2 at the moment the first robot enters grow). Oracle: 4.0 / 4.0 r. Decentralized default: 8.7 / 7.1 r. Decentralized at 0.5 Hz: 12.6 r, and that run *finished sooner* (done at 160 s vs 284 s for the same seed at 5 Hz). A metric that rewards degraded communication must be replaced. The nuance R2 leaves out: a 50-robot blob has radius about 1.05·√50 ≈ 7.4 r, and the decentralized arrival test measures from the nearest *at-food robot*, not the food centre (v3:187, 258). So 7–9 r at default is roughly "the blob's front is touching the food", which is a defensible meaning of arrival. At default, 84–94% of robots were simultaneously in grow in my runs. The 12–17 r cases under bad comms are real failures. Report both arrival distance and fraction grown together, against the oracle.

**3. Is novelty "thin" (R2) or the "real contribution, undersold" (Champion)?**
*Verdict: both are partly right, and the fix is the same either way.* R2 is correct that the bib (20 entries, checked) has none of the closest work: relative-measurement graph localization, contact-based aggregation, Swarm-bot/mergeable nervous systems, or Kilobot localization beyond a citation for scale. The Champion is correct that gossiped link-state over *physical contact only*, in a shared compass frame, driving a migrating collective, is an unusual combination. A novelty statement written against R2's list will probably show a real delta. Without that statement, a hostile reviewer at a journal gets to define the delta for you.

**4. Fidelity to the biology: "name only" (R2) vs "Minor revision" (Naturalist).**
They agree on the facts and differ on the response. The trigger is inverted: v3:227 spawns food, and the first robot at food clicks (v3:236). The slug's target is wrong, there is no relay wave, and there is no division of labour. R2 treats this as disqualifying. The Naturalist treats it as an opportunity. *Verdict: the Naturalist.* Your introduction (tex:55) already states the biology correctly, so this is a translation choice you made and should defend or change. The Naturalist's "Borrow" list is also the single best source of *new science* in the five reviews.

**5. "The collective does nothing useful" (R2 W8).**
*Verdict: out of scope for a perspective, but give it one honest paragraph* (see "What to ignore").

**6. Is mecanum pushability fatal for "interior holds still"?**
R2 says the drive undermines the rule. The Builder says a braked 50:1 mecanum base resists better than the doc implies and that it should be measured. *Verdict: the Builder, the only reviewer with drivetrain experience. Nobody can settle it without a bench test,* and that test is already step 1 of your build plan.

### Checking the reviewers

| Claim | Reviewer | Verified? | How I checked |
| --- | --- | --- | --- |
| `\gtrsim` undefined; Eq. 7 prints without its symbol | Advisor | **Confirmed** | `amsmath` loaded, `amssymb` not (tex:5); `pdftotext` of the PDF shows "this gives f 1.25 Hz" |
| v3 steers to exact `env.f1`/`env.f2`; head vector `env.f2−C`; perfect spore odometry; N known | Adv, R2, Champ | **Confirmed** | v3:247, 255, 261, 265, 230/248 read directly |
| Global clock for entry age; absolute wall avoidance; global food-existence checks | R2 | **Confirmed** | v3:181 (`t-e.born`), 193 and 268 (`u.x` vs `AW`), 245/250 (`env.f1?`, `env.f2?`) |
| Sim always knows the true ID of the neighbour it touches | Builder | **Confirmed** | v3:221 builds links from `U[j].id`; gossip only drops messages (v3:224) and never misattributes them |
| Fig. 2 uses v1 with a global COM | R2, Champ, Adv | **Confirmed** | `run_sweeps.mjs:31,43` load v1; v1:135/140 `com()` over all robots |
| v3 own-map slug ≥ oracle slug | Champion | **Confirmed** | My script `/tmp/scratch-postdoc/slug3.mjs`: 0.147–0.149 vs 0.131–0.140 of wheel speed (3 seeds) |
| Decentralized "arrival" 7–9 r vs 4 r oracle; 0.5 Hz finishes faster | R2 | **Confirmed** (with nuance above) | `/tmp/scratch-postdoc/arrive.mjs`: 8.7/7.1 vs 4.0/4.0 r; 0.5 Hz: 12.6 r, done 160 s vs 284 s |
| `done` cannot fail on outcome; spore ends after 30 s regardless | Adv, R2 | **Confirmed** | `run_sweeps.mjs:104`; v3:270 `u.sT>30` |
| Migration distance scales with arena (√N) | Advisor | **Confirmed** | v3:157 `area=P.n*90`; `spawnFood2` requires distance > 0.45·min(AW,AH) (v3:172) |
| `skin` = 0.35 r vs 5–10 mm foam | Adv, R2, Builder | **Confirmed** | v1:88, v3:102; DESIGN.md:28 |
| Rules survive a thin skin | Builder | **Confirmed, with a new caveat** | v3 at skin 0.08: speed 0.21–0.23, but length/width fell to 1.33–1.47 (vs 1.51–1.70). Thin skin keeps the slug and costs elongation |
| Population s.d.; `min(1,know/truth)` cap | Adv, R2, Champ | **Confirmed** | `harness.mjs:64`; `run_sweeps.mjs:73` |
| v1 lag slider caps at 0.9, but the headline is at 0.95 | Advisor | **Confirmed** | v1:102 |
| "At least three" vs `max(settle,m)`; 70% vs v2 75%; force clip 1.5 not 1 | Adv, R2 | **Confirmed** | v3:204 (`u.n>=Math.max(P.settle,u.m)`); v2:98 `thr:75`; v3:214 `Math.min(1.5,…)` |
| Fig. 4 snapshot picks the robot with the largest map, at slug onset; dead code | Advisor | **Confirmed** | `record.mjs` ~lines 50–56 (`reduce` on `u.en`; empty `if (!extra.waited)`) |
| Fig. 2 y-label clipped | Adv, Champ | **Confirmed** | Viewed the PNG: "…wheel speed" is cut off |
| "We discuss it at the end" is never delivered | Advisor | **Confirmed** | Conclusion and AI note contain no such discussion |
| DESIGN.md: GPIO 48, mux 5 V vs 3V3, single-channel encoders vs position hold, buck efficiency applied to motors, "5× slug speed" | Adv, R2, Champ, Builder | **Confirmed** | DESIGN.md:88/93, 61/94, 141/151, 58/60, 15 |
| DESIGN.md:145 "4–5 robot-widths" has no script | Adv, R2, Champ | **Confirmed** | No script or JSON in `experiments/` produces it |
| Missing related work (graph localization, Gauci, Mathews, Swarm-bot) | Adv, R2 | **Confirmed absent** | `refs.bib` has 20 entries, none of these. Whether each suggested citation exists is unverified (network off); R2 flags its own uncertainty about Umedachi |
| Aggregation triggered by food appearing, against biology | Naturalist, R2 | **Confirmed** | v3:227/236; intro tex:55 says the opposite |
| Larger *Dictyostelium* slugs migrate faster (Bonner et al. 1953) | Naturalist | **Unverified** | Outside my expertise; the Naturalist also flags it |
| Velostat strips don't fit the circumference | Builder | **Arithmetic confirmed, premise unverified** | 8×75 mm = 600 mm > π·~175 mm; DESIGN.md does not give a wall diameter |
| SparkFun pack is protected / has no balance lead | Builder | **Unverified** | Needs a datasheet; the Builder flags it too |
| ArUco tag about 10 px at 1080p | Builder | **Unverified** (plausible) | Depends on camera FOV and mounting height, which are not specified |
| n = 120 runs too slow | R2 | **Unverified** | Not re-run; compute budget |

### What to ignore (for now)

- **"Show a task where the collective beats a lone robot" (R2 W8).** This is the right question for a full paper, not a perspective. One paragraph is enough: what touch-only collectives *could* offer (moving through clutter where line-of-sight fails, a robust shared map, pushing). Cite the Builder's ranked list as future work. Don't run a transport benchmark now.
- **"Scale to n ≥ 200" (R2 W7).** Not needed for v2. Report honestly where compute and bandwidth bend (R2's timeout, the Advisor's roughly 20 KB/s per robot), and leave "hundreds" to future work. Raising seeds to 10 matters far more than raising n.
- **Full Builder production checklist** (dock, PCB, PTZ tag, LED white current). Good advice for the build, out of scope for the paper. Keep the safety point (protected packs) in DESIGN.md; the rest goes into an issue list.
- **The Naturalist's Borrows #6–7** (kin recognition, ammonia spacing). Lovely, but save them for the full paper.
- **"One afternoon" as a soundness problem (R2 W11).** It isn't one; it's a framing problem. The Advisor's fix is right: move it to the AI note and write the promised paragraph, or cut the promise.
- **"Teardrop shape is reversed" (Naturalist W5)** needs a one-sentence disclaimer, not a redesign.
- **The hop-count gradient baseline (Advisor Q2).** It is a good question, but answer it in one paragraph unless you have time left over. The maps are your contribution, and a baseline that beats them would be a different paper.

### The revision plan

#### Must do

1. **Sensing contract plus code that obeys it.** Write a one-table "what each robot may read" in Sec. 3. Refactor v3 so the per-robot policy takes only an observation object, with a test that fails if the policy reads `env` or `U` directly. Gate food steering by `P.smell` (v3:247, 261). Derive the head direction from noisy local scent, not `env.f2−C` (v3:255). Add encoder noise to spore odometry (v3:265). Use per-robot clocks for entry age. Replace the global food-existence checks with local timeouts. Either keep known-N and state it, or replace it with a local criterion (see 9). *Answers:* Adv W2/W14, R2 W1, Champ W5. *Effort:* L. *Done when:* the test passes and Figs. 3 and 5 are regenerated from the clean v3.
2. **Report the v3 own-map vs oracle slug.** Add a table or panel for speed, L/W and head/tail ratio, 10 seeds, at N = 10 and 50. Add a sentence in Sec. 4 stating Fig. 2's provenance (v1, oracle COM, unicycle, scent at infinity). *Answers:* R2 W2, Adv W6, Champ W1. *Effort:* S (my 40-line script already does it). *Done when:* the abstract can say "maps drive the slug as well as an oracle does."
3. **Replace "completed" with outcome metrics.** Report true COM–food distance at the onset of grow (vs oracle), maximum fraction simultaneously in grow, number of slug fragments, and stragglers. Use ≥10 seeds per size with sample s.d. or CIs. Normalize migration by distance (report speed). *Answers:* R2 W3/W7, Adv W3/W4, Champ W6. *Effort:* M. *Done when:* a degraded-comms run can visibly fail in Fig. 3.
4. **Retitle and rescope "touch-only".** "Touch-First" (Advisor) or "Touch-Gossiped" are both honest. Add an ablation table showing which stage uses which non-touch channel. *Answers:* R2 W4, Adv W9. *Effort:* S. *Done when:* no sentence in the paper claims a sense the robots lack, or hides one they have.
5. **Related work and novelty statement.** Add the localization-on-graphs, contact-aggregation, Swarm-bot/mergeable-nervous-systems and Ishiguro-group work, plus Kilobot localization. Verify every one of them yourself before citing. End with a three-sentence "what is new here." Drop or justify the Cricket citation. *Answers:* R2 W5, Adv W9. *Effort:* M. *Done when:* `check_refs.py --online` passes and a hostile reader can't name an uncited precedent you didn't address.
6. **Mechanical fixes.** Load `amssymb` and add a LaTeX-error check to CI. Fix the clipped label, the Fig. 4 selection rule, the 70/75% mismatch, "at least three", force [0,1], "triples" (→ "nearly fivefold"), and the price framing ($118 camera-assisted to about $158 decentralized). Fix all DESIGN.md errata and either script or delete DESIGN.md:145 and tex:206. *Answers:* Adv W1/W5/W11–13, R2 W9/W10, Champ W3/W7, Builder W5/W7/W8. *Effort:* S. *Done when:* every reviewer's red-pen item is ticked off in a response letter.

#### Should do

7. **Make the skin and contact model honest.** Set `skin` to about 0.08 r by default and add per-sector noise and thresholds. Add a **misidentified-contact rate** to gossip and sweep it next to loss. Note that I found a thin skin preserves the slug but reduces elongation, so report that too. *Answers:* Builder W1/W2, Adv W7, R2 W10. *Effort:* M. *Done when:* Fig. 5 has a "pairing error" panel and the paper states the error rate the hardware must hit.
8. **Turn Eq. 7 into a tested scaling law.** Script the hop eccentricity (the Advisor, R2 and the Champion all got about 8.5, so it holds up). Add 0.6–1.8 Hz points and vary T and N. Include the republish period. Report bytes/s per robot. *Answers:* Adv W10/W11, R2 W9, Champ W3/W4. *Effort:* M. *Done when:* a plot of the measured knee against h/(2T(1−p)) falls on a line, or honestly doesn't.
9. **One bold step toward the biology.** Do the Naturalist's Borrow #1: an excitable relay with a refractory period, which DESIGN.md:139 already describes. Pair it with Borrow #2: a starvation/hunger trigger that also gives you a local, N-free aggregation criterion. Retarget the slug to a "dispersal site." *Answers:* Naturalist W1–3/W7, R2 W6, Adv "What would make me proud". *Effort:* M–L. *Done when:* you can show (or honestly fail to show) aggregation streams, and the biology-vs-robot table has fewer "No" rows.
10. **Add a biology-vs-robot table** (the Naturalist has drafted it for you). *Effort:* S.

#### Nice to have

11. A prestalk/prespore split with a sacrificial "stalk" chain left as a relay line (Naturalist #3). This would make the stalk a behaviour, not an LED.
12. A bench test of one bumper sector (force vs ADC curve, 1,000-bump drift) and a mecanum push test, then set `skin` and `brake` from them (Builder; R2's "change my mind" list).
13. Write the controller as equations and complete the parameter table with physical units (Advisor W8). Split `step()` into sense / policy / physics; that is item 1 done properly.

### Reframing the story

**One-sentence claim:** *A swarm whose only shared medium is physical contact can build private maps of its own body good enough to steer a migrating slug as well as an oracle does, and the message rate it needs follows a simple hop-count law.*

**Framing that survives Reviewer 2:** lead with the touch-gossiped maps and the scaling law, which is your strongest verifiable science. Present the slime-mold life cycle as the *testbed and the inspiration*, with a candid biology-vs-robot table, not as the claim. State the sensing contract up front, so "decentralized" is something the reader can check rather than take on trust. Give pairing error as the named open risk, with the threshold the hardware must beat. That turns the Builder's critical weakness into your hand-off question. Every claim should be something a degraded run could have falsified.

**Venues (suggestions, check current scope and article types yourself):**
- *Bioinspiration & Biomimetics* or *Artificial Life*. Both suit a bio-inspired perspective that is honest about the biology mapping and ships working models. Artificial Life especially welcomes the Dictyostelium-relay angle if you do item 9.
- *Swarm Intelligence* (Springer) or the ANTS / DARS conference series, once the maps result and the scaling law are solid. That is where the localization and aggregation precedents live and where the delta will be judged fairly.
- *IEEE RA-L*, only after there is bench hardware data. A sim-only version would hit R2-style objections there.
- *Frontiers in Robotics and AI* is a fallback with a perspective article type, if speed matters more than prestige.

### Note to the author

I've been on the receiving end of a Reviewer 2 review like this one, and it stings for about a day. Then you notice that every hit lands on a sentence, not on a result. That's the best kind of major revision to get. Your numbers held up under five people trying to break them, and that almost never happens. The work now is to make the paper say exactly what the code does, then let the code do a bit more of what the organism does. You've already built the machinery for all of it. You'll be fine. Do item 2 first, because seeing your own maps steer the slug is a nice morale boost before the long grind of item 1.
