# AGENTS.md: building on slugbot v2

You (an AI agent or a human) have been handed a perspective project: an idea, four working simulations, a hardware starting point and a short paper. Nothing here is finished. Your job is to push it somewhere new. This file tells you what exists, how it fits together, what's still open, and the house rules.

This is **perspective v2**. It was built from the self-review of v1 ([CorelliaLab/slugbot](https://github.com/CorelliaLab/slugbot), reviews in `reviews/v1/`), and `reviews/RESPONSE.md` answers that review point by point. Read the response before you change anything the review was about.

## The idea in one paragraph

A swarm of small wheeled robots whose only shared medium is **physical contact** re-enacts the life cycle of the social amoeba *Dictyostelium discoideum*. Robots feed while food lasts. When it runs out they get hungry, and hungry robots relay click pulses as excitable waves: the first to fire spontaneously becomes a pacemaker, everyone else fires once and goes refractory, and robots stream toward the pulses into a mound. Each robot builds a private map of the mound from contact lists gossiped only between touching robots. When its map stops growing, it turns slug, and the slug crawls toward a lamp (the dispersal site) on those maps. There it culminates: front robots stay behind as a "stalk", and the rest scatter as spores. Every robot decision passes through one function, `makeBrain()`, that sees only an observation object, and a test enforces that.

## Repo map

| Path | What | Notes |
| --- | --- | --- |
| `sims/v4-relay-cycle.html` | **The v2 headline sim.** Sensing contract, starvation trigger, relay waves, N-free slug onset, light-seeking slug, stalk and spores | The brain is the block between `BRAIN BEGIN` and `BRAIN END` |
| `sims/v1-touch-slug.html` | Touch rules and the teardrop slug (oracle COM, unicycle) | Source of Fig. 2 |
| `sims/v2-life-cycle.html` | v1-era life cycle with a central oracle | Kept for comparison |
| `sims/v3-decentralized.html` | v1-era decentralized cycle | Kept for comparison; it reads global state (see `reviews/v1/`) |
| `experiments/harness.mjs` | Runs a sim's own `<script>` headlessly with a seeded RNG | One implementation only |
| `experiments/jobs.mjs` | One function per kind of run (v1 slug, v4 slug, maps, scaling, life cycle) | Returns plain JSON rows |
| `experiments/run_sweeps.mjs` | Builds the job lists, runs them on all cores, writes `results/*.json` | `node experiments/run_sweeps.mjs [slug|slug4|maps|scaling|cycle|all]` |
| `experiments/test_contract.mjs` | The sensing-contract test | CI runs it |
| `experiments/test_determinism.mjs` | Same seed, same row | CI runs it |
| `experiments/plot.py` | Figures, LaTeX tables and every in-text number (`paper/generated/`) | No hand-edited numbers |
| `experiments/record.mjs`, `make_video.py` | Recordings, the video and the section GIFs | |
| `paper/` | LaTeX paper, `refs.bib`, reference checker, `generated/` | CI builds it and fails on LaTeX errors |
| `hardware/` | `DESIGN.md`, `bom.csv`, diagrams | Camera-assisted and decentralized builds |
| `site/` | GitHub Pages project page; `v1-review.html` keeps the v1 review | Deployed by `.github/workflows/pages.yml` |
| `reviews/` | The v2 self-review (`0*.md`, combined in `SELF_REVIEW.md`), `v1/` (the v1 self-review, unedited) and `RESPONSE.md` | The v2 revision plan is the Must/Should/Nice list in `reviews/06-postdoc-meta.md` |
| `PERSPECTIVE_TEMPLATE.md`, `SELF_REVIEW_TEMPLATE.md`, `HOW_TO_REVIEW.md` | The format, the review process, and a guide for reviewers | |

## The sensing contract

The brain may read only these fields of `obs` (and its own memory, the parameters `P`, and `Math`):

| Field | Meaning | Imperfections |
| --- | --- | --- |
| `dt` | Elapsed time on the robot's own clock | Rate error `clk` |
| `touch[8]` | Force per body sector, robots and walls | Skin `skin`, noise `tnoise`, threshold `tthr` |
| `contacts` | `{id, k}` per touching robot | Wrong ID with probability `pairerr` |
| `heading` | Compass heading | Random-walk drift `drift` |
| `inbox` | Gossiped entries `[id, entry, age]` | Loss `loss`, rate `mhz`, lifetime `ttl` |
| `pulse` | Two candidate bearings (front/back ambiguity) of the nearest click within `hear` | Bearing noise `bnoise` |
| `food` | `{here, smell}`: on food, and a bearing to food within `smell` | Bearing noise |
| `light` | `{dir, I}`: lamp bearing and intensity | `ln`, intensity noise |
| `oracle` | Only when the oracle switch is on: true body COM, size, distance to the site | For comparison |

Robots do not know N, their position, the arena, the food or lamp position, or a global time. Odometry is the brain integrating its own commands with encoder noise `odo`. If you add a sense, add it to `observe()`, to this table, to the table in the sim page and in the paper, and to `ALLOWED_OBS` in `test_contract.mjs`.

## The rules (what every robot does)

Units: **r = one robot radius**. Parameter names match `P` in `sims/v4-relay-cycle.html`.

1. **Feed.** Wander; steer to food within `smell`; eat while on it. Hunger resets while eating and grows otherwise.
2. **Starve and relay.** When hunger passes `hcomp` a robot is competent. Hearing a pulse while not refractory: fire once after `delay`, then ignore pulses for `refr`. A competent robot that has heard nothing for a random `2–6 × pace` fires on its own and becomes a pacemaker (period `pace`); a pacemaker that relays someone else's wave stops being one, and one that nobody reaches for `10 × pace` gives up.
3. **Stream.** After a pulse, move toward it for `chemo` seconds. With no earlier bearing, turn `resolve` degrees and let the next pulse pick front or back. Touching robots keep moving toward the bearing unless interior.
4. **Interior vs edge, crawling, contact target, front settling, teardrop** (slug stage): the v1 rules, unchanged, with the COM taken from the robot's own map and the head direction from its own light sensor. See Sec. 3 of the paper for the equations.
5. **Gossip maps.** Entries: ID, contact IDs per sector with compass bearing, stage key κ = 5c + s, at-site flag, version. Offered to touching robots at `mhz`; ages tracked on each robot's own clock; ignored after `ttl`. Layout: breadth-first walk plus `sweeps` relaxation sweeps.
6. **Slug onset without N.** In stage 1, touching, map size ≥ `nmin`, and no growth by more than one robot for `settleT` seconds → slug. Slug and later stages spread as rumors.
7. **Culminate.** A robot whose light intensity is above `siteI` flags itself as at-site. When a robot's map puts an at-site robot within `arrive` of its COM, it holds and fades for `grow` seconds.
8. **Stalk and spores.** Robots in the front `stalk`% of their own map (along their head direction) stay for `stalkT` seconds; the rest drive `spread` r from the COM they remember, by odometry, then feed again.

## House rules

- **Sims stay single-file HTML** with no dependencies and no build step. Anyone should be able to double-click one.
- **The brain stays closed.** All v4 robot logic lives in `makeBrain()`. CI runs `test_contract.mjs` on every push; it must pass.
- **The experiment harness runs the sims' own code.** Don't fork the logic into a second implementation; change the sim, then re-run the harness.
- **Every figure, table and in-text number is regenerated by a script.** Numbers in the paper are `\macros` from `paper/generated/numbers.tex`, written by `plot.py`. Never type a result into the `.tex`.
- **Ten seeds** for every reported result, with sample s.d. or 95% CIs. Treat smaller differences as noise.
- **Outcome metrics against ground truth.** A metric must be able to fail. "The run finished" is not an outcome.
- **References:** every `\cite` must resolve in `paper/refs.bib`, and every entry needs a DOI or URL. Run `python3 paper/tools/check_refs.py` before committing paper changes. CI also checks that the links resolve.
- **Honesty about results.** The sims are toy physics. Report what they show and where they break; don't overclaim. Never call the swarm "touch-only": it is touch-first (see the contract).
- **Placeholders** for human-only information are marked `TODO(author)`. Never invent names or affiliations.
- **Credit.** Keep the AI-contribution statement accurate if you change who did what.

## Open questions (good places to start)

These match Sec. 9 of the paper.

1. **Pairing error on real hardware.** Measure how often radio contact pairing misidentifies a neighbor on persistent contacts, and compare with Fig. 4's pairing-error panel. If it is too high, build the active handshake.
2. **Bench numbers.** Force-vs-ADC per sector, 1,000-bump drift, and mecanum pushability; set `skin`, `tnoise`, `tthr` and `brake` from them.
3. **Recruitment and fragmentation.** About a third of the swarm never joins a slug, and several pacemakers make several slugs that sometimes merge on the way. This, not the maps, is why life cycles fail (Sec. 7). What sets the number of centers (pulse range, density, `hcomp` spread), and can a faster center win reliably?
4. **The stalk as infrastructure.** Make the stalk robots do something: a relay line back to the old site, or a landmark.
5. **Interior crawling.** Let interior robots push weakly toward the tip instead of braking, and see whether speed stops falling with size.
6. **Rumor robustness.** One faulty robot can broadcast a late stage. Accept stage changes only from robots touched recently, or from a quorum.
7. **Scaling past 100 robots.** Compute and bandwidth grow quickly; send only changed entries and measure.
8. **A task where the collective wins.** Moving through clutter, pushing, or a shared map that a single robot cannot build.
9. **Port the brain to C++** and replay recorded observations against it.

## Suggested first tasks for an agent

- Run `node experiments/test_contract.mjs`, then `node experiments/run_sweeps.mjs slug4` and `python3 experiments/plot.py slug4` and check that `paper/generated/tab_slug4.tex` reproduces.
- Add a `relay` direction cue that uses which touch sector delivered a pulse first (Borrow #1 in `reviews/v1/05-naturalist.md`), and compare streams.
- Write `firmware/brain.{h,cpp}` from `makeBrain()` with a replay test.
- Add obstacles to v4 and see whether the slug flows around them.
