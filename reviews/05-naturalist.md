# The Naturalist — Review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** The Naturalist · **Recommendation:** Minor revision · **Confidence:** 4 / 5

## Summary
I reviewed v1 as a *Dictyostelium* developmental biologist. My main complaints were that the cycle ran backwards (food triggered aggregation, the slug went to "a second food"), that the "relay" had no refractoriness and so no waves, and that every robot stayed identical. v2 answers most of this in code, not just in wording. Starvation now makes robots competent. Competent robots relay clicks with a delay and a refractory period. Spontaneous firing produces pacemakers. The slug turns phototactic toward a lamp. Slug onset no longer uses N. The front 20% stay behind as a "stalk." I read the brain (`sims/v4-relay-cycle.html:119–272`) line by line against the paper's Sec. 5 and Table 3, reran 21 life cycles, and tallied robot states over time in three of them. Seed 11 at N = 50 reproduced its committed row exactly. The biology is now recognisably right in order and broadly right in mechanism, and I enjoyed seeing it. There are three places where the organism could still help, and two places where the response letter claims more than the code does. The most useful finding for the authors is this: the "recruitment" failure the paper blames for most lost runs looks partly like a timing artefact, because the mound declares itself a slug after less than two wave periods. In the organism, aggregation lasts many waves, and the tip keeps signalling after it.

## Strengths
- **The order of the cycle is now correct.** Hunger rises without food, and competence starts at a threshold (`v4:213–214`). A starving robot that smells food goes back to feeding (`v4:218`). This is a fair analogue of the fact that early-developing cells can still be returned to growth by food. The intro paragraph (`slugbot.tex:58`) is accurate and well cited (Tomchik & Devreotes 1981; Gregor et al. 2010; Kessin 2001; `refs.bib:5–19, 259–265`).
- **The refractory period does real biological work.** A robot takes its bearing only from the first click it hears while non-refractory (`v4:221–228`), and it ignores the click its downstream neighbour emits 0.3 s later. This is the robot's version of how cells avoid the "back of the wave" problem: adaptation stops amoebae from reversing as the wave passes. I am not sure the authors noticed they had built it. It deserves a sentence.
- **Pacemakers arise by stochastic spontaneous firing.** Competent robots fire on a random 12–36 s timer, and that timer is reset by any wave they relay (`v4:229–230`, `slugbot.tex:170`). This is close to Gregor et al.'s picture: sporadic firing becomes collective pulsing, with no dedicated leader cells.
- **The no-relay ablation is the right biological experiment.** Without relay, only robots within earshot are recruited (joined 36% vs 64%, `tab_cycle.tex`). That is exactly why the organism relays: one cell's cAMP pulse reaches a few cell lengths, and relay carries it across a territory.
- **Phototaxis to a dispersal site, and a stalk share of about 20% at the front.** Both proportion and position match prestalk cells, and the paper calls it "a gesture" (`slugbot.tex:189`).
- **Table 3 is an honest scorecard.** It marks slug shape and interior crawling "no" and does not hide them.

## Weaknesses
1. **[major] Aggregation ends far too early relative to the wave period, and this probably drives the "recruitment" failures.** A mound robot turns slug when its map has not grown for `settleT` = 10 s (`v4:240`, `v4:278`). The pacemaker period is 6 s, so the mound closes after fewer than two waves. Each wave moves a robot about 4 s × 1.6 r/s (`chemo`, `v`), so a robot 15 r out needs several waves to arrive. In the organism, aggregation spans many waves and only ends when the tip forms. I changed only `settleT` to 30 s (scratch script calling `jobs.mjs:v4cycle`, N = 50, own maps). On the ten committed seeds (11…110), success went from 5/10 (committed) to 8/10. Mean culminated share went from 0.40 to 0.57, and mean joined share from 0.62 to 0.69. On seeds 1–8 it went from 2/8 to 5/8. Over all 18 seeds that is 13/18 against 7/18, a small sample but a consistent direction. The paper's conclusion that "the reason is recruitment and fragmentation, not the maps" (`slugbot.tex:350`) may stand, but part of that recruitment loss looks like a parameter choice, not a property of the approach.
2. **[major] Centres cannot compete, so fragmentation is built in.** Every pacemaker fires at the same `pace` = 6 s (`v4:230`). In the organism, a faster centre takes over the territory of a slower one because its waves reach and reset the slower centre first. Wave periods also shorten as aggregation proceeds. My state tallies (scratch `diag.mjs`) found 3–8 robots flagged `pace` at once between t = 120 and 160 s (seeds 11, 22 and 66). Some of these are isolated pacemakers that no wave reaches. With equal periods, territories freeze according to phase. Table 3 rates "first or fastest wins" as "partly," which is generous: first-wins is present, fastest-wins is not. Open question 3 asks exactly this. The biology answers it (Borrow #1).
3. **[major] Slugs stop signalling, and lost slugs return to feeding. Both are unlike the organism.** Stage 2 never clicks (`v4:241–252`). Once a slug leaves, latecomers can be reached only by leftover pacemakers. In seed 11, 16–23 cycle-1 robots were still in `stream` mode at t = 160–200 s while the slug had gone. In the organism, the tip continues to emit cAMP waves that propagate back through the slug and organise its movement. Separately, a slug that times out (`slugmax` = 300 s), and a robot that falls off a slug, resets to feeding in a new cycle (`v4:243`). A real slug that does not find light does not go back to vegetative growth. It eventually culminates where it is. This matters for the success metric: a slug in the organism that fails to reach the light still makes a fruiting body.
4. **[minor] The response letter says germination is gated on food, but the code does not do that.** RESPONSE.md:101 says "germination is gated by finding food in the sense that hunger resets only on food." In fact both spores (`v4:264`) and stalk robots (`v4:258`) set `m.h=0` unconditionally when they leave stage 4, so they behave as freshly fed without having eaten. Real spores stay dormant in the sorus, held by self-made germination inhibitors (discadenine is the classic one), and germinate when conditions and food allow. Real stalk cells are dead. The robot "stalk" returning after 20 s as if fed is a fine engineering choice, but please do not describe it as germination on food.
5. **[minor] The response letter says direction comes from "arrival order," but the code uses a turn-and-compare.** RESPONSE.md:96 says "Direction from arrival order is used to resolve the two-microphone ambiguity." The code turns 45° and compares the next pulse's mirror bearings (`v4:225–227`, `slugbot.tex:172`). No use is made of which ear, or which bumper sector, the pulse reached first. That was the cue I suggested in v1. The trick works, but the wording should match the code.
6. **[minor] "Streams: yes" (Table 3) is not yet shown.** Fig. 3 (`fig_waves.png`, t = 48 s) shows two ringed pacemakers, a loose cluster and scattered robots. I could not see head-to-tail chains. The rule for robots in contact is "push toward the bearing at 0.6 v" (`v4:236`). It is not "follow the robot that touched you," so nothing like cell–cell adhesion holds a stream together. Also, a wave crosses the N = 50 arena (about 85 r wide, `v4:345–346`) in roughly 6 hops × 0.3 s ≈ 2 s, against a 6 s period. The arena therefore flashes almost as one, and there are never several fronts, or spirals, in the field at once, as there are in dark-field films of aggregating fields. That does not break function, but "partly" would be the honest grade.
7. **[minor] Fate is decided by position at the end, not specified early and sorted.** Stalk or spore is decided at culmination from map position (`v4:146–150`). In the organism, prestalk and prespore fates appear in the mound, biased by each cell's history, and cells then sort, so prestalk cells collect at the tip and lead the slug. The paper is candid about this ("gesture"). I note it because Borrow #3 is cheap and useful.
8. **[minor] v1 items declined but still visible.** The slug shape (wide head) and interior braking are acknowledged in Sec. 4 and Table 3, which is the right handling for a perspective. The size–speed question (bigger slugs slower) is still open (open question 5).

## Requests for the next version
1. Re-run the cycle sweep with aggregation closed by waves, not seconds. For example, turn slug after K wave periods without map growth, with K ≥ 5, or tie the settle time to `pace`. Report whether "failures are mostly recruitment" survives. (W1)
2. Give each pacemaker a period that shortens with use or with the size of its following, and let waves reset slower centres. Report the number of slugs formed against N. (W2)
3. Let the slug's front keep pulsing, and make lost or timed-out slugs culminate where they are rather than revert to feeding. (W3)
4. Gate the return to feeding on the food sensor, and correct RESPONSE.md:96 and :101. (W4, W5)
5. Show a stream. A panel with robot trails over two or three waves would settle it. Otherwise regrade Table 3. (W6)
6. Add one sentence crediting the refractory period as the back-of-wave solution. It is a genuine match.

## Questions for the authors
1. Was `settleT` = 10 s tuned for anything (speed of the demo, the oracle comparison), or inherited? Did you sweep it?
2. Do several pacemakers ever resolve into one within a run, and if so, by what? Phase luck, or one mound absorbing another?
3. When a robot reverts from a timed-out slug to "cycle 2 feeding," does it later re-aggregate into a second, competing cycle while cycle 1 is still running? My tallies show cycle-1, -2 and -3 robots coexisting at t = 200 s (seed 11).
4. You describe stalk robots as a "landmark" for 20 s. What would a spore robot actually use that landmark for?

## What Dictyostelium actually does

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

## Borrow these next
Ranked by expected payoff for the robots.

**1. Let centres compete by frequency, and let the tip keep pulsing.** Give each pacemaker a period that falls a little with every wave it sends that is answered by touch or by arrivals. A busy centre then speeds up, and a lonely one stays slow. A slow centre that is reached by a faster centre's wave relays it and loses its pacemaker flag, which the code already does (`v4:229`). So the fast centre's territory grows, and the slow one goes silent. Keep the slug's front robot or robots clicking at a modest rate during migration, as the real tip does. Latecomers still stream to the moving slug, and the pulse can also carry the head direction back through the body (a cheap version of the v1 "persistent tip" borrow). I expect this to cut both "slugs formed" and "never joined," the two failures the paper names.

**2. Close aggregation by counting waves, and gate competence on density.** Replace the 10 s settle with "no map growth over K pulses," which is self-scaling with the pacemaker period. Separately, copy conditioned-medium factor: a robot becomes competent only after it has touched, or heard clicks from, at least a few others recently. Isolated robots then stay foragers instead of becoming orphan pacemakers. That removes the corner-pacemaker problem in Sec. 4.1 at its root, not with the 10-period give-up rule.

**3. Fate bias from history, sorting, and a regulated ratio.** In the organism, nutritional state and cell-cycle phase at starvation bias which cells become prestalk. The robot translation writes itself: the robots with the lowest battery, or those that starved first, take a "prestalk" flag during aggregation. They are the ones that can least afford the journey, and the ones you would sacrifice as infrastructure. Prestalk robots obey a slightly stronger forward rule, so they sort to the front during migration and become the tip of Borrow #1. Regulate the ratio with a DIF-like local rumour: a prespore robot that sees too few prestalk entries in its map converts. This also gives each fragment of a split slug a new tip, which I asked about in v1 and which is still unanswered.

**4. Culminate in place, and germinate only on food.** If `slugmax` expires, culminate where you are; do not revert. End the spore stage only when the food sensor fires or a long dormancy elapses. Until then, a spore sits still and cheap, like a real spore under its germination inhibitors. Score success by the share of the swarm that ends in *any* fruiting body, with arrival at the lamp as a separate score. In nature, several small fruiting bodies are a normal outcome, not a failure.

**5. Interior crawling** (carried over from v1; open question 5). Let interior robots push weakly toward the tip, and test whether speed stops falling with N.

**6. Stream adhesion.** A robot in contact with a streaming robot ahead of it follows that robot's touch sector rather than its own noisy bearing. This copies head-to-tail cell–cell adhesion and should make the streams in Fig. 3 visible.

## Scores
| Criterion | Score (1–5) |
| --- | --- |
| Soundness | 3 |
| Significance/potential | 4 |
| Clarity | 4 |
| Reproducibility & hand-off | 4 (seed 11 at N = 50 reproduced exactly; 21 extra runs took about 8 min) |
| Fidelity to the inspiration | 3 (up from 2 in v1) |
| Practicality/buildability | n/a |
