# slugbot

**A touch-only robot swarm that lives like a slime mold.**

Small wheeled robots that sense and talk to each other only by touch. Scattered, they forage. When one finds food it starts clicking, and the rest gather into a blob. Past a size threshold, the blob migrates as a teardrop-shaped slug, grows a "stalk" in place, sporulates, and scatters to start again. That's the life cycle of the social amoeba *Dictyostelium discoideum*, rebuilt as simple local rules.

This repository is a **perspective**, not a finished result: an idea, three runnable simulations, a buildable hardware starting point, and a short paper about why it's interesting. It's laid out so you can hand the whole thing to an AI coding agent and keep building. Start with [`AGENTS.md`](AGENTS.md).

- **Project site:** https://corellialab.github.io/slugbot/ (live once the repo is public)
- **Paper:** `paper/` (LaTeX source and PDF)

## What's here

| Path | What it is |
| --- | --- |
| `sims/v1-touch-slug.html` | Touch rules and the teardrop slug. Open in any browser. |
| `sims/v2-life-cycle.html` | Full life cycle (forage → aggregate → slug → grow → spore) with a central "oracle." |
| `sims/v3-decentralized.html` | The same cycle with no central planner: robots build their own maps by touch and gather by clicking. |
| `hardware/` | MVP system design: architecture, mecanum drive, touch skin, power, firmware, wiring, mechanical layout, parts list. |
| `experiments/` | Headless harness and parameter sweeps that generate the paper's figures. |
| `paper/` | The perspective paper, bibliography and reference checker. |
| `site/` | The GitHub Pages project site. |
| `AGENTS.md` | Brief for AI agents (and humans): the rules, conventions, open questions and first tasks. |
| `reviews/` | Self-review: five reviewer personas and a meta-review ([page](https://corellialab.github.io/slugbot/review.html)). |
| `SELF_REVIEW_TEMPLATE.md` | Template for running a self-review on your own perspective. |
| `HOW_TO_REVIEW.md` | Optional guide for reviewing the repo, for agents or humans. |
| `PERSPECTIVE_TEMPLATE.md` | Template for making your own perspective like this one. |

## Run the sims

No build step. Open any file in `sims/` in a browser.

## Credits

- Idea, direction and review: **Von Simmons**. The idea began as an undergraduate research project.
- Implementation (simulations, hardware docs, experiments, paper drafting, site): **Claude Opus 5.5 (Anthropic)**, medium reasoning effort, working as an AI collaborator.

## License

Code: MIT (`LICENSE`). Paper, docs, figures and media: CC BY 4.0 (`LICENSE-DOCS.md`).
