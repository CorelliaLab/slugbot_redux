# slugbot v2

**A touch-first robot swarm that starves, relays and migrates like a slime mold.**

Small wheeled robots whose only shared medium is physical contact. While food lasts they feed. When it runs out they get hungry and relay click pulses as waves, and they stream toward the first pacemaker into a mound. Each robot builds a private map of the mound from contact lists passed only between touching neighbors. When its map stops growing it turns slug, and the slug crawls toward a lamp on those maps. There front robots stay behind as a "stalk" and the rest scatter as spores. That's the life cycle of the social amoeba *Dictyostelium discoideum*, in the right order this time, rebuilt as local rules.

This repository is **perspective v2**: an idea, four runnable simulations, the sweeps behind every number, a buildable hardware starting point, and a short paper. It was rebuilt from the self-review of [perspective v1](https://github.com/CorelliaLab/slugbot) (five reviewer agents and a meta-reviewer, kept unedited in `reviews/v1/`); [`reviews/RESPONSE.md`](reviews/RESPONSE.md) answers them point by point. It's laid out so you can hand the whole thing to an AI coding agent and keep building. Start with [`AGENTS.md`](AGENTS.md).

- **Project site:** https://corellialab.github.io/slugbot_redux/
- **Paper:** `paper/slugbot-perspective.pdf` (LaTeX source in `paper/`)

## What changed from v1

- **A sensing contract enforced in code.** All robot logic is one closed function, `makeBrain()`, that sees only an observation object. `experiments/test_contract.mjs` runs it in an empty JavaScript context and checks a full life cycle matches bit for bit. v1's decentralized sim secretly read food positions, a global clock and the swarm size.
- **Biology in the right order.** Starvation (not food) triggers aggregation, by an excitable click relay with a refractory period. Slug onset needs no knowledge of N. The slug seeks light, not food. Front robots stay as a stalk.
- **Maps steer as well as an oracle**, measured with 10 seeds; the message rate they need follows a tested hop-count law; pairing error (misidentified contacts) is swept and named as the hardware's number to beat.
- **Outcome metrics that can fail**, against an oracle, slow messages and no relay.
- **Related work and a novelty statement**, the `amssymb` bug, and all hardware errata fixed.

## What's here

| Path | What it is |
| --- | --- |
| `sims/v4-relay-cycle.html` | **The v2 headline sim**: sensing contract, starvation, relay waves, slug to the light, stalk and spores. Open in any browser. |
| `sims/v1-touch-slug.html` | Touch rules and the teardrop slug (true COM). |
| `sims/v2-life-cycle.html`, `sims/v3-decentralized.html` | The v1-era life cycles, kept for comparison. |
| `hardware/` | MVP system design: architecture, mecanum drive, touch skin, power, wiring, parts list (corrected in v2). |
| `experiments/` | Headless harness, tests, parameter sweeps, plotting, video. Every figure, table and in-text number is regenerated here. |
| `paper/` | The perspective paper, bibliography, reference checker, generated tables and numbers. |
| `site/` | The GitHub Pages project site, plus the v1 review page. |
| `reviews/` | The v2 self-review (`01`–`06-*.md`, combined in `SELF_REVIEW.md`, page at `site/review.html`), `v1/` (the v1 self-review, unedited) and `RESPONSE.md` (v2's answers to v1). |
| `AGENTS.md` | Brief for AI agents (and humans): the contract, the rules, conventions, open questions and first tasks. |
| `HOW_TO_REVIEW.md` | Optional guide for reviewing the repo, for agents or humans. |
| `PERSPECTIVE_TEMPLATE.md`, `SELF_REVIEW_TEMPLATE.md` | The Open Perspective format, and how to self-review one. |

## Run it

No build step for the sims: open any file in `sims/` in a browser. To reproduce the numbers:

```bash
node experiments/test_contract.mjs
node experiments/run_sweeps.mjs all      # about 40 min on 4 cores
node experiments/record.mjs 22
pip install matplotlib && python3 experiments/plot.py
```

## Credits

- Idea, direction and review: **Von Simmons**. The idea began as an undergraduate research project.
- Implementation (simulations, tests, hardware docs, experiments, paper drafting, site, video): **Claude Opus 5.5 (Anthropic)**, medium reasoning effort, working as an AI collaborator. The v1 reviews were written by fresh instances of the same model.

## License

Code: MIT (`LICENSE`). Paper, docs, figures and media: CC BY 4.0 (`LICENSE-DOCS.md`).
