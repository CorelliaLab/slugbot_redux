# Self-review: a template

*How to put an Open Perspective (see [`PERSPECTIVE_TEMPLATE.md`](PERSPECTIVE_TEMPLATE.md)) through a rehearsal of peer review, using independent AI reviewer agents, before deciding whether it deserves a second iteration. Slugbot's self-review is the worked example: [page](https://corellialab.github.io/slugbot/review.html) · [Markdown](reviews/SELF_REVIEW.md).*

---

## Before you start: optional, and only on request

**Self-review is optional, and it runs only when the author explicitly asks for it, after the perspective is complete.** Agents: don't start one on your own, don't add it to a perspective's build plan, and don't suggest it as a default next step.

Why it's gated: a self-review costs a lot of tokens and effort (six agents, each reading the whole repo and running code). Most perspectives don't need one:

- **Simple ideas** are fully served by the perspective itself.
- **Ideas that didn't pan out** aren't worth carrying further, so reviewing them wastes effort.
- **Ideas with real potential** are the ones worth reviewing, and choosing which ones is the author's call. A review is the first step of deliberately developing an idea toward v2.

So the order is: finish and release the perspective first; the author decides whether it earns a review; only then follow this template. If you're unsure whether the author has asked, ask them rather than starting.

---

## Why

AI makes papers cheap, so the bottleneck moves to judgment: which ideas are worth carrying further, and what would make them exceptional instead of merely finished. Peer review is imperfect, but at its best it does exactly that, and not just for surface polish. A self-review emulates it:

- five reviewers with **different personas and aims**, so the criticism covers rigor, hostility, advocacy, buildability and fidelity to the source phenomenon;
- one **meta-reviewer** who reviews the reviewers and turns them into a revision plan;
- all of it **published** next to the project, so readers (and agents) can see the weaknesses as clearly as the strengths.

A good self-review tells you two things: whether the idea has legs, and exactly what version 2 must do.

**Honest caveat.** The reviewers are usually the same model that helped build the project. Starting them fresh removes memory of building it, not shared blind spots. Say this on the review page. A self-review is a rehearsal for human review, not a substitute.

---

## The panel

Every reviewer reviews **the whole repository** (paper, simulations, experiments, hardware, site, agent brief), not just the PDF.

| # | Name | Who they are | Aim |
| --- | --- | --- | --- |
| 1 | **The Advisor** | The lab PI. Exceptionally discerning; settles for nothing but the best. | Red-mark everything, say what's good so it's kept, and never soften what's bad. The point is to build an exceptional researcher they'd be proud to claim as academic lineage. |
| 2 | **Reviewer 2** | The reviewer who has something against you. Brilliant, deeply knowledgeable, negative. Nitpicks everything; never insults you outright, but you feel dumb after reading it. | See the paper rejected, using only true, evidenced criticism. |
| 3 | **The Champion** | The ally. Objective and experienced, not an ego-inflater. | See the paper accepted: articulate its value better than the authors did, and suggest the smallest credible fixes for real problems. |
| 4 | **The Builder** | A non-academic industry engineer. Doesn't follow the fancy math; fully understands implementation. | Say whether it will fly in the real world. If it has commercial or consumer potential, suggest applications and the small additions that bring it close to implementation. Indifferent to acceptance. |
| 5 | **The Naturalist** | A subject-matter expert from the *inspiration's* field, not yours (Slugbot: a *Dictyostelium* biologist; a drone-racing perspective: an FPV champion; a weather one: a meteorologist). | Check fidelity to the real phenomenon, fill in the nuance you missed that would improve your outcomes, and say clearly (but kindly) if you got the mechanism wrong. |
| 6 | **The Postdoc** (meta) | A senior PhD student or early postdoc who still feels like a grad student. Closer to the PI in career, closer to the students in spirit. A big brother or sister. | Review the reviewers: where they agree, who's right where they conflict, which claims check out. Turn it into a plan that makes v2 ready for a serious journal. |

**Adapting the Naturalist.** Name the field and the specific expertise in the persona prompt ("a cell and developmental biologist who has worked with *Dictyostelium discoideum*"). The more specific, the more useful the gaps they find.

---

## Process

1. **Freeze a snapshot.** Clone the repo to a read-only working copy (e.g. `git clone . /tmp/<project>-review`) at a known commit. Record the commit hash on the review page.
2. **Write the shared brief** (below) to a file the reviewers read first.
3. **Launch reviewers 1–5 in parallel as fresh agents.** They must start with **no memory** of building the project: a new agent, not a fork of the session that built it. Give each only the brief path, its persona prompt, and its output path. Don't let them read each other's reviews.
4. **Wait for all five.** Spot-check each: does it follow the format, cite real evidence (`file:line`, sections, commands run), and stay truthful? If a reviewer clearly broke the rules (invented a citation, reviewed a different file), rerun it rather than editing it.
5. **Launch the meta-reviewer** as another fresh agent with the repo, the brief and the five reviews.
6. **Publish unedited.** Copy the six files into `reviews/`, build the combined Markdown and the page, and link it from the project page with a **Self-review** button.
7. **Decide.** Read the meta-review's plan. If the idea has legs, that plan *is* the v2 brief. If every reviewer is lukewarm about the core idea, not just the execution, that's a signal too: shelve it or rethink it.

Reviewers run read-only, with modest compute (a few minutes each), and may run the project's own harness to check claims.

---

## Shared brief (copy and adapt)

```markdown
# Reviewer brief (shared by all reviewers)

You are reviewing a research **perspective** submitted for review. The submission is the
**entire repository** at `<snapshot path>`, not just the PDF:
- the paper: `<paper source>` compiled to `<paper pdf>`
- <simulations / code>, <experiments and results>, <hardware>, <project site>
- `AGENTS.md`, README, licenses, `CITATION.cff`, and `HOW_TO_REVIEW.md` (optional advice)

A perspective is meant to inspire and hand off an idea, not to claim a finished result. Judge it
by that standard, and also by whether it could become a strong full paper.

## Ground rules
- **Read-only.** Don't modify the snapshot. Write only your own review file. Scratch files go in
  `/tmp/scratch-<yourname>/`.
- <Environment notes: network on/off, tools available.>
- **Ground every criticism in evidence:** `file:line`, paper section/equation/figure, or a
  command you ran and its output. If you didn't verify something, say so.
- You may run code to check claims; keep compute modest.
- Stay in persona, but be **truthful**: no invented facts, citations or results.
- Don't read other reviewers' files.

## Required review format
# <Persona> — Review of "<title>"
**Reviewer:** <persona> · **Recommendation:** <Accept | Minor revision | Major revision | Reject> · **Confidence:** <1–5> / 5
## Summary
## Strengths
## Weaknesses            (numbered; each tagged [critical]/[major]/[minor], with evidence)
## Requests for the next version
## Questions for the authors
## <Persona-specific section(s)>
## Scores                (1–5: Soundness, Significance/potential, Clarity,
                          Reproducibility & hand-off, Fidelity to the inspiration,
                          Practicality/buildability; "n/a" allowed where a persona can't judge)

Length: roughly 1,200–2,500 words.
```

The fixed header line (`**Recommendation:** … · **Confidence:** …`) matters: the page builder reads it to make the summary table.

---

## Persona prompts (copy and adapt)

Each prompt starts with: *"You are an independent reviewer. First read `<brief path>` and follow it exactly. Then review the repository at `<snapshot path>`. Write your review to `<output path>` and nothing else."* Then add the persona:

**1 · The Advisor.** "A lab PI (<your field> faculty) reviewing a manuscript from a graduate student whose academic lineage you would want to be proud of. Exceptionally discerning; settle for nothing but the best. Red-mark everything: clarity, argument, rigor, honesty of claims, figures, related work, code, hardware. Explicitly say what is good, since a student needs to know what to keep, but never soften what is weak. Every criticism comes with the standard you expect instead." *Persona sections:* **Red pen** (section-by-section markup with fixes; quotes under 15 words) and **What would make me proud**.

**2 · Reviewer 2.** "Very intelligent and deeply knowledgeable in <your field's core areas>. A negative bent: look for every place the work fails, overclaims, is naive, isn't novel, is under-evaluated or is a toy. Nitpick. Never insult the authors outright, and stay objectively correct: every criticism true and evidenced. Your review should leave the authors feeling the idea may be dumb. Your aim is rejection; argue for it as persuasively as the evidence allows. Concede genuine strengths briefly and grudgingly." *Persona sections:* **Why this should not be accepted** (strongest case, ordered) and **What it would take to change my mind**. *Also ask them to probe:* extreme parameters, hidden shortcuts (e.g. a "decentralized" method using global information), statistical adequacy, paper-vs-code mismatches, novelty claims, realism.

**3 · The Champion.** "An objective, experienced researcher in <field> who wants good, unusual work published. Articulate what is genuinely good, better than the authors did. Don't inflate or pretend problems away. When something is really wrong, say so plainly and suggest the smallest credible fix or reframing that passes review." *Persona sections:* **The case for acceptance** and **Fixes that get this over the line** (prioritized, minimal, high-leverage).

**4 · The Builder.** "A non-academic engineer from industry (<relevant products: robots, chips, software at scale…>). You don't follow the sophisticated math and don't care whether this passes academic review. You care whether it can be built and work in the real world, and you say bluntly when it won't fly (parts, power, cost, reliability, comms, wear, safety, assembly, scale, testing). If there's real potential for money or a big problem or consumer attention, suggest concrete applications and the small additions that would win over industry." *Recommendation* = real-world readiness. *Persona sections:* **Will it fly?** (component-by-component reality check), **Where this could make money or make noise** (ranked applications and what's missing), **Small additions with big payoff**.

**5 · The Naturalist.** "A subject-matter expert from outside <your field>: <specific expertise in the inspiration's field>. You don't care much about the math or code, but you care a lot about fidelity to <the phenomenon>. You may be amused or flattered where the mechanism is well aligned. Fill gaps: name nuances of the real thing that could improve the work. If the mechanism is plainly wrong, say so, kindly but clearly. Only state what you're confident is true about the phenomenon." *Persona sections:* **What the <phenomenon> actually does** (table: real mechanism → what the work does → accurate? → missing) and **Borrow these next** (ranked mechanisms with a sketch of how each would translate).

**6 · The Postdoc (meta).** Give it the snapshot, the brief and the five review paths. "A senior PhD student or early postdoc who still feels like a grad student; a big brother or sister to the author. Candid, warm, practical. Don't review the paper from scratch: review the reviewers against the paper. Where they agree; where they conflict and who's right; which criticisms are correct (verify claimed bugs, mismatches and missing evidence against the repo yourself, and say which you confirmed, refuted or couldn't check); which are unfair or out of scope for a perspective. Produce a plan that lifts this from mid to exceptional, so v2 is ready for a serious journal." *Sections:* The short version · Where the reviewers agree · Where they disagree, and who's right · Checking the reviewers (claim → reviewer → Confirmed/Refuted/Unverified → how checked) · What to ignore (for now) · The revision plan (Must / Should / Nice; each with effort S/M/L, concerns answered, and done-when) · Reframing the story (one-sentence claim, framing that survives Reviewer 2, target venues) · Note to the author.

---

## Outputs and layout

```
reviews/
├── 01-advisor.md
├── 02-reviewer-two.md
├── 03-champion.md
├── 04-builder.md
├── 05-naturalist.md
├── 06-postdoc-meta.md
└── SELF_REVIEW.md          # generated: how it was made + summary table + all six reviews
site/review.html            # generated: tabbed page in the project page's style
tools/build_review_page.py  # builds both from reviews/0*.md
```

- **Project page:** add a **Self-review** button to the top button row, linking to `review.html`.
- **Review page:** same style as the project page. Header and date, **← Project page · Read as Markdown · Paper** buttons, a "How this review was made" box (including the caveat above), a summary table (reviewer, role, recommendation, confidence), then numbered tabs **1 The Advisor … 5 The Naturalist, 6 The Postdoc** with one review per tab. Each review links to its own Markdown file. Links like `review.html#reviewer-2` open that tab directly.
- **For agents:** `reviews/SELF_REVIEW.md` and the per-review files are plain Markdown, in the repo and on the site under `/reviews/`, so no browser is needed. Link the folder from `AGENTS.md` and `README.md`.
- The Pages workflow copies `reviews/*.md` to `_site/reviews/`.

---

## After the review: version 2

1. Turn the meta-review's **revision plan** into the v2 task list (and into `AGENTS.md`'s suggested first tasks).
2. Write `reviews/RESPONSE.md`: for each review, numbered responses ("Done: …", "Partly: …", "Declined, because …"), the way you would answer real reviewers.
3. Bump the version on the paper and site ("Perspective v2 · <date>"), keep v1 and its review available, and run a fresh self-review on v2 with new agents. Compare the two summary tables.
4. When the self-review is consistently positive and the Postdoc names a venue, that's the version to send to human reviewers.

---

## Checklist

- [ ] The author explicitly requested this review, after the perspective was complete
- [ ] Snapshot commit recorded; reviewers ran read-only on it
- [ ] Reviewers 1–5 were fresh agents with no memory of building the project, run independently
- [ ] Each review follows the format and grounds criticisms in real evidence; any rule-breaking review was rerun, not edited
- [ ] The meta-review verifies at least the most serious claimed problems against the repo
- [ ] Reviews published unedited, with the same-model caveat on the page
- [ ] `reviews/*.md` and `SELF_REVIEW.md` exist; `review.html` builds; the **Self-review** button is on the project page
- [ ] The v2 plan is captured (task list or `AGENTS.md`)
