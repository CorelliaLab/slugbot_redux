# How to review this repo

*Suggestions for agents (and humans) reviewing slugbot. Use whatever helps and skip the rest. Nothing here is a rule. The house rules live in [`AGENTS.md`](AGENTS.md).*

Slugbot is a **perspective**, not a results paper. A useful review asks two questions:

1. Does every claim match the evidence in the repo?
2. Could someone pick this up and keep going?

It doesn't ask whether the work is novel or complete. Those were never the goals.

---

## 1. Orient in ten minutes

Read in this order:

1. `README.md`: what's here and who did what.
2. `AGENTS.md`: the idea, the robot rules, the house rules and the open questions.
3. The paper, `paper/slugbot-perspective.pdf` (source: `paper/slugbot.tex`). Skim the figures first.
4. Open `sims/v3-decentralized.html` in a browser and watch one full cycle (about 3–4 minutes of sim time at default speed). Tap a robot to see its private map.

You should now be able to say in one sentence what each of `sims/`, `experiments/`, `paper/`, `hardware/` and `site/` is for. If you can't, that's a finding about the docs.

---

## 2. Pick a review track

These tracks are independent, so do one, several or all. Each lists what to check, how to check it, and what a problem looks like.

### A. Claims vs. evidence (highest value)

Every number in the paper should trace to a script.

| Claim in paper | Where it comes from |
| --- | --- |
| Slug speed and length/width vs. tail lag (Fig. 2) | `experiments/run_sweeps.mjs slug` → `results/slug_vs_lag.json` → `plot.py` |
| Map completeness and COM error vs. loss / rate / drift (Fig. 5) | `run_sweeps.mjs maps` → `results/maps_vs_comms.json` |
| Life-cycle success vs. swarm size (Fig. 3) | `run_sweeps.mjs cycle` → `results/cycle_vs_n.json` |
| Teaser, map snapshot | `experiments/record.mjs` → `results/rec_*.json` (gitignored; regenerate) → `plot.py` |
| "About 9 contacts" hop eccentricity (Sec. 6.1) | Measured ad hoc in the v3 sim, **not yet scripted**. A good first fix. |
| \$118 per robot, ~\$1,300 for ten | `hardware/bom.csv` |

**How:** for each number in the text, find the JSON field it came from and compare. Watch for rounding that changes meaning, means reported without spread, and claims stronger than the seeds support (3 seeds for most sweeps, 2 per size for the life-cycle runs).

**Problems look like:** a number with no source, a figure that doesn't regenerate, or wording like "shows" where the evidence only "suggests".

### B. Reproduce

```bash
node experiments/run_sweeps.mjs slug    # or maps | cycle | all
node experiments/record.mjs 22          # recordings for teaser / map snapshot / video
python3 experiments/plot.py             # rewrites paper/figures/*.png
python3 experiments/make_video.py       # media/slugbot.mp4 (needs ffmpeg)
python3 paper/tools/check_refs.py       # add --online if you have network
cd paper && pdflatex slugbot && bibtex slugbot && pdflatex slugbot && pdflatex slugbot
```

- Runs are seeded (xorshift replaces `Math.random` in the harness), so the same seed should give the same JSON. If it doesn't, that's a bug worth reporting.
- `all` can take several minutes, so run sweeps one at a time if you're time-limited.
- Diff regenerated figures against the committed ones. Small pixel differences from library versions are fine; changed trends are not.

### C. Paper ↔ code consistency

The paper's equations should describe the code that actually runs.

| Paper | Code |
| --- | --- |
| Contact target m(d), Eq. 1 | `need()` in `sims/v1-touch-slug.html` (also in v2 and v3) |
| Interior / edge / front-settle rules | `step()` in v1, `slugUnit()` in v3 |
| Entries, gossip, layout, relaxation (Sec. 6.1, Eqs. 2–7) | v3: the "own entries" and "touch-only gossip" blocks in `step()`, and `computeMap()` |
| Stage key κ = 5c + s and rumor adoption | v3: `setStage()` and the `maxSk` check after `computeMap()` |
| Default parameters (appendix table) | the `P={...}` object at the top of each sim |

**How:** read the equation, then read the function, and check constants, signs, units (r = one robot radius) and edge cases. The harness runs the sims' own `<script>` blocks, so there is only one implementation to check.

**Problems look like:** a constant in the paper that differs from `P`, or a rule described in the paper that the code doesn't implement (or the reverse).

### D. Simulation behavior

- **Does it break?** Push sliders to extremes: N = 10 and N = 150, loss = 80%, rate = 0.5 Hz, high drift. Note crashes, frozen stages and runaway cycles.
- **Does it cheat?** In v3, check that no per-robot decision reads true positions or global counts unless the **oracle** toggle is on. Grep for `U[` accesses inside per-robot logic, and for uses of `env` beyond the food sensors the paper admits to (a noisy scent direction and an at-food contact).
- **Mobile:** the sims are meant to run on a phone, so check layout and frame rate at about 390 px wide.

### E. Hardware

- Add up `bom.csv` per variant and compare it with `DESIGN.md` and the paper.
- Check the pin tables in `DESIGN.md` for conflicts: ESP32-S3 strapping pins, pins used twice, I²S and ADC sharing.
- Check the power budget (battery capacity vs. stated runtime) and that the motor drivers' current ratings match the motors.
- Flag anything that would stop a first build. Polish isn't needed; it's a starting point.

### F. References

- `check_refs.py` covers keys, required fields and DOI/URL format, and `--online` checks that links resolve. CI runs both.
- What it can't check is **whether each citation supports the sentence it's attached to**. Spot-check a few. Section 2 is framed as "related work to spark ideas", so it's not a novelty survey, but each description should still be accurate.

### G. Honesty and credit

- The AI-collaboration statement should agree across the paper, `README.md`, `CITATION.cff`, `site/index.html` and the video's end card.
- Inspirations (the Ze Frank video, Burns et al.) should be clearly marked as inspirations, not contributions.
- Limitations should be stated where they apply, not only in the Limitations section.

### H. Hand-off quality

Pretend you are a fresh agent told *"read AGENTS.md and pick an open question."*

- Could you start without asking anyone anything?
- Are the open questions concrete enough to act on?
- Do the suggested first tasks still make sense given the current code?

---

## 3. Known soft spots (good places to dig)

These are honest weak points, not traps:

- **Stage changes are fragile under heavy loss and drift.** The "arrived at food" rumor can reach too few robots before others sporulate (Sec. 6.2).
- **Toy physics.** Contact forces, mecanum pushability and Velostat noise are guessed, not measured. Bench numbers are open question 5.
- **Few seeds.** Sweeps use 2–3 seeds, so treat small differences as noise.
- **The relaxation runs only 4 sweeps.** It's cheap but not converged, and nobody has measured how much more sweeps would help.
- **v1 and v2 use unicycle motion while v3 is holonomic.** Results don't transfer directly between them.
- **The hop-count estimate in Sec. 6.1 isn't scripted yet.**

---

## 4. Reporting findings

One finding per item. A format that works:

```
[severity] short title
Where:     file:line or paper section / figure
Claim:     what the repo says
Evidence:  what you ran or read, and what you got
Suggest:   the smallest change that fixes it (optional)
```

Severity suggestions:
- **blocker:** a wrong result, a claim contradicted by the code, or a reproduction that fails.
- **major:** an unsupported claim, a missing limitation, a credit mismatch.
- **minor:** an unclear doc, a cosmetic figure issue.
- **idea:** not a problem, but a direction worth trying.

Open an issue or a PR on `CorelliaLab/slugbot`. Small fixes are welcome as PRs. Larger changes are better as an issue first.

---

## 5. Please don't

- Fill in or change `TODO(author)` fields, names, affiliations or the credit statement.
- Hand-edit figures or JSON results. Change the script and regenerate instead.
- Fork the sim logic into a second implementation for testing. The harness exists so there's only one.
- Inflate claims while "improving" the writing.
