#!/usr/bin/env python3
"""Build the self-review page and combined Markdown from reviews/*.md.

v2 note: the v1 review now lives in reviews/v1/ and site/v1-review.html (kept as published).
This script is for the next (v2) self-review: put the six new files in reviews/ and set DATE and SNAPSHOT.

Inputs : reviews/01-*.md ... reviews/06-*.md (one file per reviewer, see SELF_REVIEW_TEMPLATE.md)
         site/index.html (its <style> block is reused so both pages match)
Outputs: reviews/SELF_REVIEW.md  (all reviews in one file, for agents)
         site/review.html        (tabbed page linked from the project page)

Usage:   python3 tools/build_review_page.py
Needs:   markdown-it-py (pip install markdown-it-py), a CommonMark renderer that handles agent-written lists
"""
import html
import pathlib
import re

from markdown_it import MarkdownIt

MD = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])

ROOT = pathlib.Path(__file__).resolve().parent.parent
REV = ROOT / "reviews"

TITLE = "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
DATE = "TODO: date of the v2 self-review"
MODEL = "Claude Opus 5.5"
SNAPSHOT = "TODO"  # commit the reviewers saw; set it when the v2 self-review runs

# number, file, name, role, one-line aim
REVIEWERS = [
    (1, "01-advisor.md", "The Advisor", "Lab PI",
     "Settles for nothing but the best; red-marks everything to build an exceptional researcher."),
    (2, "02-reviewer-two.md", "Reviewer 2", "Hostile expert",
     "Brilliant, nitpicking and negative; argues for rejection, but only with true, evidenced points."),
    (3, "03-champion.md", "The Champion", "Ally reviewer",
     "Objective, but wants good work accepted; names what's strong and the smallest fixes that pass review."),
    (4, "04-builder.md", "The Builder", "Industry engineer",
     "Doesn't care about acceptance; asks whether it will work in the real world, and where it could pay off."),
    (5, "05-naturalist.md", "The Naturalist", "Subject-matter expert (Dictyostelium biologist)",
     "Checks fidelity to the real slime mold and suggests biology worth borrowing."),
    (6, "06-postdoc-meta.md", "The Postdoc", "Meta-reviewer",
     "Reviews the reviewers and turns them into a plan that lifts the next version to a serious journal."),
]

HOW = (
    f"Each review was written by a separate instance of {MODEL} started fresh, with no memory of building "
    "this project and no access to the conversation that produced it. Reviewers 1–5 worked independently and in "
    f"parallel on a read-only snapshot of the whole repository at commit {SNAPSHOT} (paper, simulations, experiments, hardware, site), "
    "following a shared brief and a persona. The meta-reviewer read the repository and the five reviews afterwards. "
    "Reviews are published unedited. One caveat: the reviewers are the same model that did the implementation, so "
    "they may share its blind spots. Treat this as a rehearsal for human peer review, not a substitute."
)


def meta_line(text):
    rec = re.search(r"\*\*Recommendation:\*\*\s*([^·\n*]+)", text)
    conf = re.search(r"\*\*Confidence:\*\*\s*([0-9])", text)
    return (rec.group(1).strip() if rec else "—"), (conf.group(1) if conf else "—")


def strip_h1(text):
    return re.sub(r"\A\s*# [^\n]*\n", "", text, count=1)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def main():
    reviews = []
    for num, fn, name, role, aim in REVIEWERS:
        p = REV / fn
        text = p.read_text() if p.exists() else f"# {name}\n\n*Review not yet available.*\n"
        rec, conf = meta_line(text)
        reviews.append(dict(num=num, fn=fn, name=name, role=role, aim=aim, text=text, rec=rec, conf=conf))

    # ---------- combined markdown ----------
    md = [f"# Self-review: {TITLE}", "", f"*{DATE} · {MODEL} reviewers, no memory of the project*", "",
          "## How this review was made", "", HOW, "",
          "Per-review files are in this folder; the page version is at "
          "https://corellialab.github.io/slugbot_redux/review.html. The process is described in "
          "[`SELF_REVIEW_TEMPLATE.md`](../SELF_REVIEW_TEMPLATE.md).", "",
          "## Summary", "", "| # | Reviewer | Role | Recommendation | Confidence |", "| --- | --- | --- | --- | --- |"]
    for r in reviews:
        md.append(f"| {r['num']} | {r['name']} | {r['role']} | {r['rec']} | {r['conf']} / 5 |")
    md.append("")
    for r in reviews:
        md += ["---", "", f"## {r['num']}. {r['name']} ({r['role']})", "", f"*{r['aim']}*", "",
               re.sub(r"^(#+) ", lambda m: "#" * (len(m.group(1)) + 1) + " ", strip_h1(r["text"]).strip(), flags=re.M), ""]
    (REV / "SELF_REVIEW.md").write_text("\n".join(md))

    # ---------- html ----------
    index = (ROOT / "site" / "index.html").read_text()
    style = re.search(r"<style>(.*?)</style>", index, re.S).group(1)
    extra = """
  .rv-table{width:100%;border-collapse:collapse;font-size:14.5px}
  .rv-table td,.rv-table th{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
  .rv-table th{color:var(--muted);font-weight:600;font-size:12.5px;letter-spacing:.06em;text-transform:uppercase}
  .rec{display:inline-block;padding:2px 9px;border-radius:999px;font-size:12.5px;font-weight:600;white-space:nowrap;background:var(--teal-soft);color:#1f6b65}
  .rec.reject{background:#fbe9e4;color:#9b3a26}.rec.major{background:var(--gold-soft);color:#7a5c10}.rec.meta{background:#ece6f3;color:#5b4380}
  .tabs{display:flex;gap:8px;overflow-x:auto;padding:4px 0 10px;margin:28px 0 8px;scrollbar-width:thin;position:sticky;top:0;background:var(--bg);z-index:5}
  .tab{flex:0 0 auto;border:1px solid var(--line);background:var(--card);border-radius:999px;padding:8px 14px;cursor:pointer;font-size:14px;color:var(--ink)}
  .tab b{color:var(--teal);margin-right:6px}
  .tab[aria-selected=true]{background:var(--ink);color:#fff;border-color:var(--ink)} .tab[aria-selected=true] b{color:var(--gold)}
  .tab.meta b{color:#7a5c9e}
  .panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 26px;margin-bottom:22px}
  .panel.meta{border-color:#c9b8dd}
  .panel{scroll-margin-top:64px}
  .panel h2{margin-top:0}
  .panel h2::before{display:none}
  .panel .aim{color:var(--muted);font-style:italic;margin-top:-6px}
  .panel h3{font-size:20px;margin:28px 0 8px}
  .panel h4{font-size:17px;margin:20px 0 6px}
  .panel table{border-collapse:collapse;width:100%;font-size:14.5px;margin:10px 0 16px;display:block;overflow-x:auto}
  .panel th,.panel td{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
  .panel th{background:var(--bg)}
  .panel pre{font-size:12.5px}
  .panel blockquote{border-left:3px solid var(--gold);margin:10px 0;padding:2px 14px;color:var(--muted)}
  .js .panel{display:none} .js .panel.on{display:block}
  @media (max-width:640px){.panel{padding:16px 16px} .rv-table .role{display:none}}
"""

    def rec_class(rec, num):
        if num == 6:
            return "rec meta"
        low = rec.lower()
        return "rec " + ("reject" if "reject" in low else "major" if "major" in low else "")

    rows = "\n".join(
        f'<tr><td>{r["num"]}</td><td><a href="#{slug(r["name"])}" onclick="show({r["num"]});return true">{html.escape(r["name"])}</a></td>'
        f'<td class="role">{html.escape(r["role"])}</td><td><span class="{rec_class(r["rec"], r["num"])}">{html.escape(r["rec"])}</span></td>'
        f'<td style="white-space:nowrap">{html.escape(r["conf"])} / 5</td></tr>' for r in reviews)
    tabs = "\n".join(
        f'<button class="tab{" meta" if r["num"] == 6 else ""}" role="tab" id="t{r["num"]}" aria-selected="false" onclick="show({r["num"]})">'
        f'<b>{r["num"]}</b>{html.escape(r["name"])}</button>' for r in reviews)
    panels = []
    for r in reviews:
        body = MD.render(strip_h1(r["text"]))
        panels.append(
            f'<section class="panel{" meta" if r["num"] == 6 else ""}" id="{slug(r["name"])}" data-n="{r["num"]}" role="tabpanel">'
            f'<h2>{r["num"]}. {html.escape(r["name"])} <span style="font-size:16px;color:var(--muted);font-weight:400">· {html.escape(r["role"])}</span></h2>'
            f'<p class="aim">{html.escape(r["aim"])}</p>'
            f'<p class="sans" style="font-size:14px"><a href="reviews/{r["fn"]}">This review as Markdown</a></p>'
            f"{body}</section>")

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Self-review · {html.escape(TITLE)}</title>
<meta name="description" content="Six independent AI reviewer personas review the Slugbot perspective, plus a meta-review.">
<style>{style}{extra}</style>
</head>
<body>
<script>document.body.classList.add('js')</script>
<main>
<header>
  <div class="kicker sans">Self-review · {DATE}</div>
  <h1>{html.escape(TITLE)}</h1>
  <p class="tagline">Five independent reviewers and a meta-reviewer, none of whom remember building it.</p>
  <div class="buttons sans">
    <a class="btn" href="./">← Project page</a>
    <a class="btn alt" href="reviews/SELF_REVIEW.md">Read as Markdown</a>
    <a class="btn alt" href="slugbot-perspective.pdf">Paper (PDF)</a>
  </div>
</header>

<h2>How this review was made</h2>
<div class="note"><p style="margin:0">{html.escape(HOW)}</p></div>

<h2>Summary</h2>
<table class="rv-table sans">
<tr><th>#</th><th>Reviewer</th><th class="role">Role</th><th>Verdict</th><th>Conf.</th></tr>
{rows}
</table>

<div class="tabs sans" role="tablist">
{tabs}
</div>
{chr(10).join(panels)}

<footer class="sans">
  Reviews published unedited under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
  Process: <a href="https://github.com/CorelliaLab/slugbot_redux/blob/main/SELF_REVIEW_TEMPLATE.md">SELF_REVIEW_TEMPLATE.md</a>.
</footer>
</main>
<script>
function show(n){{
  document.querySelectorAll('.panel').forEach(function(p){{p.classList.toggle('on', +p.dataset.n===n);}});
  document.querySelectorAll('.tab').forEach(function(t){{t.setAttribute('aria-selected', t.id==='t'+n);}});
  var tab=document.getElementById('t'+n); if(tab&&tab.scrollIntoView) tab.scrollIntoView({{block:'nearest',inline:'center'}});
}}
(function(){{
  var h=location.hash.slice(1), n=1;
  document.querySelectorAll('.panel').forEach(function(p){{ if(p.id===h) n=+p.dataset.n; }});
  show(n);
}})();
</script>
</body>
</html>
"""
    (ROOT / "site" / "review.html").write_text(page)
    print("wrote reviews/SELF_REVIEW.md and site/review.html")


if __name__ == "__main__":
    main()
