# The Postdoc — Meta-review of "Slugbot: A Touch-Only Swarm That Lives Like a Slime Mold"

**Reviewer:** The Postdoc (meta-reviewer)  ·  **Recommendation:** Major revision  ·  **Confidence:** 4 / 5

## The short version

The news is better than five reviews make it look. Nobody found a wrong number. Every reviewer who re-ran something got bit-identical results, and I did too. The problem is the words around the numbers. "Touch-only", "no central planner" and "every run completed" each say more than the code supports, and Reviewer 2 caught all three. The code is easy to fix, and part of the fix is already sitting in your harness. When I ran the v3 slug on the robots' own maps, it was as fast and as long as the oracle slug. You never reported that, and it is the best answer to Reviewer 2's strongest attack. So this is a major revision because of how much needs to change, not because anything is broken. Expect two to three focused weeks. Most of it is honesty work (a sensing contract, outcome metrics, more seeds), plus one or two bold steps toward the biology. Those are what move this from "neat demo" to "a question other labs will want to answer."

## Where the reviewers agree

All five reviewers, including the Champion, independently converge on six points:

1. **Reproducibility is excellent.** The Advisor, Reviewer 2, the Champion and the Builder each reproduced committed JSON exactly. The Champion regenerated all of `cycle_vs_n.json` byte for byte. The design choice where the harness runs the sim's own `<script>` (`experiments/harness.mjs`) is praised by everyone. Keep it.
2. **v3 reads global state that the paper does not disclose.** The Advisor (W2), Reviewer 2 (W1) and the Champion (W5) list largely the same lines: exact food positions at v3:247, 255 and 261, perfect spore dead reckoning at v3:265, and N known a priori at v3:230/248. They disagree only on how much it matters.
3. **Fig. 2 is an oracle-COM, unicycle result from v1**, and Sec. 4 does not say so (Advisor W6, Reviewer 2 W2, Champion W1).
4. **The life-cycle "completed" metric is too weak** (Advisor W3, Reviewer 2 W3, Champion W6). Eight runs, two seeds per size, and a `done` test that cannot fail on outcome.
5. **The sim's skin does not match the foam** (Advisor W7, Reviewer 2 W10, Builder W2). 0.35 r is 35 mm, while the spec is 5–10 mm.
6. **The hardware doc has small errors.** The GPIO 48 conflict, "5× slug speed" and the unscripted claim at DESIGN.md:145 were each flagged by three or four reviewers.

Four reviewers also want "touch-only" softened, and three note that the Eq. 7 test is coarse (no rate points between 0.5 and 2 Hz).

## Where they disagree, and who's right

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

## Checking the reviewers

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

## What to ignore (for now)

- **"Show a task where the collective beats a lone robot" (R2 W8).** This is the right question for a full paper, not a perspective. One paragraph is enough: what touch-only collectives *could* offer (moving through clutter where line-of-sight fails, a robust shared map, pushing). Cite the Builder's ranked list as future work. Don't run a transport benchmark now.
- **"Scale to n ≥ 200" (R2 W7).** Not needed for v2. Report honestly where compute and bandwidth bend (R2's timeout, the Advisor's roughly 20 KB/s per robot), and leave "hundreds" to future work. Raising seeds to 10 matters far more than raising n.
- **Full Builder production checklist** (dock, PCB, PTZ tag, LED white current). Good advice for the build, out of scope for the paper. Keep the safety point (protected packs) in DESIGN.md; the rest goes into an issue list.
- **The Naturalist's Borrows #6–7** (kin recognition, ammonia spacing). Lovely, but save them for the full paper.
- **"One afternoon" as a soundness problem (R2 W11).** It isn't one; it's a framing problem. The Advisor's fix is right: move it to the AI note and write the promised paragraph, or cut the promise.
- **"Teardrop shape is reversed" (Naturalist W5)** needs a one-sentence disclaimer, not a redesign.
- **The hop-count gradient baseline (Advisor Q2).** It is a good question, but answer it in one paragraph unless you have time left over. The maps are your contribution, and a baseline that beats them would be a different paper.

## The revision plan

### Must do

1. **Sensing contract plus code that obeys it.** Write a one-table "what each robot may read" in Sec. 3. Refactor v3 so the per-robot policy takes only an observation object, with a test that fails if the policy reads `env` or `U` directly. Gate food steering by `P.smell` (v3:247, 261). Derive the head direction from noisy local scent, not `env.f2−C` (v3:255). Add encoder noise to spore odometry (v3:265). Use per-robot clocks for entry age. Replace the global food-existence checks with local timeouts. Either keep known-N and state it, or replace it with a local criterion (see 9). *Answers:* Adv W2/W14, R2 W1, Champ W5. *Effort:* L. *Done when:* the test passes and Figs. 3 and 5 are regenerated from the clean v3.
2. **Report the v3 own-map vs oracle slug.** Add a table or panel for speed, L/W and head/tail ratio, 10 seeds, at N = 10 and 50. Add a sentence in Sec. 4 stating Fig. 2's provenance (v1, oracle COM, unicycle, scent at infinity). *Answers:* R2 W2, Adv W6, Champ W1. *Effort:* S (my 40-line script already does it). *Done when:* the abstract can say "maps drive the slug as well as an oracle does."
3. **Replace "completed" with outcome metrics.** Report true COM–food distance at the onset of grow (vs oracle), maximum fraction simultaneously in grow, number of slug fragments, and stragglers. Use ≥10 seeds per size with sample s.d. or CIs. Normalize migration by distance (report speed). *Answers:* R2 W3/W7, Adv W3/W4, Champ W6. *Effort:* M. *Done when:* a degraded-comms run can visibly fail in Fig. 3.
4. **Retitle and rescope "touch-only".** "Touch-First" (Advisor) or "Touch-Gossiped" are both honest. Add an ablation table showing which stage uses which non-touch channel. *Answers:* R2 W4, Adv W9. *Effort:* S. *Done when:* no sentence in the paper claims a sense the robots lack, or hides one they have.
5. **Related work and novelty statement.** Add the localization-on-graphs, contact-aggregation, Swarm-bot/mergeable-nervous-systems and Ishiguro-group work, plus Kilobot localization. Verify every one of them yourself before citing. End with a three-sentence "what is new here." Drop or justify the Cricket citation. *Answers:* R2 W5, Adv W9. *Effort:* M. *Done when:* `check_refs.py --online` passes and a hostile reader can't name an uncited precedent you didn't address.
6. **Mechanical fixes.** Load `amssymb` and add a LaTeX-error check to CI. Fix the clipped label, the Fig. 4 selection rule, the 70/75% mismatch, "at least three", force [0,1], "triples" (→ "nearly fivefold"), and the price framing ($118 camera-assisted to about $158 decentralized). Fix all DESIGN.md errata and either script or delete DESIGN.md:145 and tex:206. *Answers:* Adv W1/W5/W11–13, R2 W9/W10, Champ W3/W7, Builder W5/W7/W8. *Effort:* S. *Done when:* every reviewer's red-pen item is ticked off in a response letter.

### Should do

7. **Make the skin and contact model honest.** Set `skin` to about 0.08 r by default and add per-sector noise and thresholds. Add a **misidentified-contact rate** to gossip and sweep it next to loss. Note that I found a thin skin preserves the slug but reduces elongation, so report that too. *Answers:* Builder W1/W2, Adv W7, R2 W10. *Effort:* M. *Done when:* Fig. 5 has a "pairing error" panel and the paper states the error rate the hardware must hit.
8. **Turn Eq. 7 into a tested scaling law.** Script the hop eccentricity (the Advisor, R2 and the Champion all got about 8.5, so it holds up). Add 0.6–1.8 Hz points and vary T and N. Include the republish period. Report bytes/s per robot. *Answers:* Adv W10/W11, R2 W9, Champ W3/W4. *Effort:* M. *Done when:* a plot of the measured knee against h/(2T(1−p)) falls on a line, or honestly doesn't.
9. **One bold step toward the biology.** Do the Naturalist's Borrow #1: an excitable relay with a refractory period, which DESIGN.md:139 already describes. Pair it with Borrow #2: a starvation/hunger trigger that also gives you a local, N-free aggregation criterion. Retarget the slug to a "dispersal site." *Answers:* Naturalist W1–3/W7, R2 W6, Adv "What would make me proud". *Effort:* M–L. *Done when:* you can show (or honestly fail to show) aggregation streams, and the biology-vs-robot table has fewer "No" rows.
10. **Add a biology-vs-robot table** (the Naturalist has drafted it for you). *Effort:* S.

### Nice to have

11. A prestalk/prespore split with a sacrificial "stalk" chain left as a relay line (Naturalist #3). This would make the stalk a behaviour, not an LED.
12. A bench test of one bumper sector (force vs ADC curve, 1,000-bump drift) and a mecanum push test, then set `skin` and `brake` from them (Builder; R2's "change my mind" list).
13. Write the controller as equations and complete the parameter table with physical units (Advisor W8). Split `step()` into sense / policy / physics; that is item 1 done properly.

## Reframing the story

**One-sentence claim:** *A swarm whose only shared medium is physical contact can build private maps of its own body good enough to steer a migrating slug as well as an oracle does, and the message rate it needs follows a simple hop-count law.*

**Framing that survives Reviewer 2:** lead with the touch-gossiped maps and the scaling law, which is your strongest verifiable science. Present the slime-mold life cycle as the *testbed and the inspiration*, with a candid biology-vs-robot table, not as the claim. State the sensing contract up front, so "decentralized" is something the reader can check rather than take on trust. Give pairing error as the named open risk, with the threshold the hardware must beat. That turns the Builder's critical weakness into your hand-off question. Every claim should be something a degraded run could have falsified.

**Venues (suggestions, check current scope and article types yourself):**
- *Bioinspiration & Biomimetics* or *Artificial Life*. Both suit a bio-inspired perspective that is honest about the biology mapping and ships working models. Artificial Life especially welcomes the Dictyostelium-relay angle if you do item 9.
- *Swarm Intelligence* (Springer) or the ANTS / DARS conference series, once the maps result and the scaling law are solid. That is where the localization and aggregation precedents live and where the delta will be judged fairly.
- *IEEE RA-L*, only after there is bench hardware data. A sim-only version would hit R2-style objections there.
- *Frontiers in Robotics and AI* is a fallback with a perspective article type, if speed matters more than prestige.

## Note to the author

I've been on the receiving end of a Reviewer 2 review like this one, and it stings for about a day. Then you notice that every hit lands on a sentence, not on a result. That's the best kind of major revision to get. Your numbers held up under five people trying to break them, and that almost never happens. The work now is to make the paper say exactly what the code does, then let the code do a bit more of what the organism does. You've already built the machinery for all of it. You'll be fine. Do item 2 first, because seeing your own maps steer the slug is a nice morale boost before the long grind of item 1.
