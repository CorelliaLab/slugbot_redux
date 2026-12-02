#!/usr/bin/env python3
"""Make the paper's figures, tables and in-text numbers from experiments/results/*.json.

Outputs: paper/figures/*.png
         paper/generated/numbers.tex   (\\newcommand macros for every number quoted in the text)
         paper/generated/*.tex         (tables)
Nothing in paper/figures or paper/generated is edited by hand.
"""
import json
import math
import pathlib
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.patches import Circle

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
FIG = ROOT / "paper" / "figures"
GEN = ROOT / "paper" / "generated"
FIG.mkdir(parents=True, exist_ok=True)
GEN.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#2b2d35", "#6b6e78", "#e4e1d8"
GOLD, TEAL, PLUM, RUST, SLATE = "#c99a1e", "#2f8f88", "#7a5c9e", "#c0532b", "#5b6b8c"
LED = {"wander": "#3d63d8", "eat": "#4f9f43", "seek": "#e08a1e", "starve": "#a8562a", "listen": "#8a63d2", "stream": "#e2561b",
       "slug": "#1fa596", "grow": "#d4ac16", "stalk": "#2b2d35", "spore": "#d52fae"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.titleweight": "bold",
                     "axes.titlesize": 9.5, "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 220})

T95 = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36, 9: 2.31, 10: 2.26}
NUM = {}  # macro name -> text


def load(name):
    return json.loads((RES / f"{name}.json").read_text())


def mean(a):
    a = [x for x in a if x is not None]
    return sum(a) / len(a) if a else float("nan")


def sd(a):
    a = [x for x in a if x is not None]
    if len(a) < 2:
        return 0.0
    m = mean(a)
    return math.sqrt(sum((x - m) ** 2 for x in a) / (len(a) - 1))


def ci(a):
    a = [x for x in a if x is not None]
    return T95.get(len(a), 1.96) * sd(a) / math.sqrt(len(a)) if len(a) > 1 else 0.0


def agg(rows, key, by, err=ci):
    d = defaultdict(list)
    for r in rows:
        d[r[by]].append(r[key])
    xs = sorted(d)
    return xs, [mean(d[x]) for x in xs], [err(d[x]) for x in xs]


def num(name, value, fmt="{:.2f}"):
    NUM[name] = fmt.format(value) if not isinstance(value, str) else value


def board(ax, AW, AH):
    ax.set_xlim(-AW / 2, AW / 2); ax.set_ylim(AH / 2, -AH / 2); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(GRID)


def robots(ax, units, color_of, r=1.0, lw=1.1):
    for u in units:
        ax.add_patch(Circle((u[0], u[1]), r * 0.92, facecolor="#f4f2ec", edgecolor=color_of(u), linewidth=lw))


def ledcol(u):
    if u[2] == "grow":
        k = u[3]; c0 = matplotlib.colors.to_rgb(LED["grow"]); return tuple(c0[i] + (0.75 - c0[i]) * k for i in range(3))
    return LED.get(u[2], MUTED)


# ---------------- Fig 2: v1 slug speed vs shape (oracle COM, unicycle, scent at infinity) ----------------
def fig_slug():
    rows = load("slug_vs_lag")
    lagged = [r for r in rows if r["lag"] != "round"]
    rnd = [r for r in rows if r["lag"] == "round"]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.5))
    for ax, key, lab in [(axs[0], "speedFrac", "Speed / wheel speed"), (axs[1], "LW", "Length / width")]:
        xs, m, s = agg(lagged, key, "lag", err=sd)
        ax.errorbar(xs, m, yerr=s, color=TEAL, marker="o", ms=4, lw=1.6, capsize=2)
        base = mean([r[key] for r in rnd])
        ax.axhline(base, color=MUTED, ls="--", lw=1)
        ax.text(0.02, base, " round preset", va="bottom", ha="left", color=MUTED, fontsize=8, transform=ax.get_yaxis_transform())
        ax.set_xlabel("Tail lag")
        ax.set_ylabel(lab)
    axs[0].set_title("Teardrops are slower...")
    axs[1].set_title("...but more elongated")
    fig.tight_layout()
    fig.savefig(FIG / "fig_slug_tradeoff.png")
    plt.close(fig)
    by = defaultdict(list)
    for r in lagged:
        by[r["lag"]].append(r)
    num("vOneSpeedNoLag", 100 * mean([r["speedFrac"] for r in by[0]]), "{:.0f}")
    num("vOneSpeedLagHigh", 100 * mean([r["speedFrac"] for r in by[0.95]]), "{:.0f}")
    num("vOneLWNoLag", mean([r["LW"] for r in by[0]]))
    num("vOneLWLagHigh", mean([r["LW"] for r in by[0.95]]))
    num("vOneLWLagHighSD", sd([r["LW"] for r in by[0.95]]))
    num("vOneHeadTail", mean([r["head"] / r["tail"] for r in by[0.95] if r["tail"] > 0]), "{:.1f}")
    num("vOneRoundLW", mean([r["LW"] for r in rnd]))


# ---------------- Table: v4 slug on own maps vs oracle ----------------
def tab_slug4():
    rows = load("slug_maps_vs_oracle")
    out = [r"\begin{tabular}{@{}r l r r r r@{}}", r"\toprule",
           r"$N$ & Skin & \multicolumn{2}{c}{Speed / wheel speed} & \multicolumn{2}{c}{Length / width} \\",
           r"\cmidrule(lr){3-4}\cmidrule(l){5-6}", r" & & Own maps & Oracle & Own maps & Oracle \\", r"\midrule"]
    for n in (10, 20, 50):
        for skin in (0.08, 0.35):
            cell = []
            for key, f in (("speedFrac", "{:.3f}"), ("LW", "{:.2f}")):
                for orc in (False, True):
                    v = [r[key] for r in rows if r["n"] == n and r["skin"] == skin and r["oracle"] == orc]
                    cell.append(f"{f.format(mean(v))} $\\pm$ {f.format(ci(v))}")
            out.append(f"{n} & {skin:.2f} r & " + " & ".join(cell) + r" \\")
    out += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_slug4.tex").write_text("\n".join(out) + "\n")
    g = lambda n, sk, o, k: [r[k] for r in rows if r["n"] == n and r["skin"] == sk and r["oracle"] == o]
    num("vFourSpeedOwn", mean(g(50, 0.08, False, "speedFrac")), "{:.3f}")
    num("vFourSpeedOracle", mean(g(50, 0.08, True, "speedFrac")), "{:.3f}")
    num("vFourLWOwn", mean(g(50, 0.08, False, "LW")))
    num("vFourLWOracle", mean(g(50, 0.08, True, "LW")))
    num("vFourLWOwnThick", mean(g(50, 0.35, False, "LW")))
    num("vFourSpeedOwnThick", mean(g(50, 0.35, False, "speedFrac")), "{:.3f}")
    num("vFourHTOwn", mean(g(50, 0.08, False, "headTail")))


# ---------------- Fig: map quality vs comms and sensing ----------------
def fig_maps():
    rows = load("maps_vs_comms")
    axes = [("loss", "Message loss (%)", False), ("mhz", "Message rate (Hz)", True),
            ("drift", "Compass drift (deg/√s)", False), ("pairerr", "Pairing error (%)", False)]
    fig, axs = plt.subplots(2, 4, figsize=(7.0, 3.7), sharey="row")
    for j, (k, lab, logx) in enumerate(axes):
        sub = [r for r in rows if r["axis"] == k]
        xs, m, s = agg(sub, "complete", "value")
        axs[0, j].errorbar(xs, [100 * v for v in m], yerr=[100 * v for v in s], color=TEAL, marker="o", ms=3.5, lw=1.5, capsize=2, label="complete")
        xs, m, s = agg(sub, "spurious", "value")
        axs[0, j].errorbar(xs, [100 * v for v in m], yerr=[100 * v for v in s], color=RUST, marker="s", ms=3, lw=1.2, capsize=2, label="spurious")
        xs, m, s = agg(sub, "comErr", "value")
        axs[1, j].errorbar(xs, m, yerr=s, color=GOLD, marker="o", ms=3.5, lw=1.5, capsize=2)
        axs[1, j].set_xlabel(lab)
        if logx:
            for a in (axs[0, j], axs[1, j]):
                a.set_xscale("log"); a.set_xticks([0.5, 1, 2, 5, 10]); a.set_xticklabels(["0.5", "1", "2", "5", "10"])
    axs[0, 0].set_ylabel("Share of map (%)")
    axs[1, 0].set_ylabel("COM error (r)")
    axs[0, 0].legend(fontsize=7.5, loc="center left")
    fig.tight_layout()
    fig.savefig(FIG / "fig_maps_vs_comms.png")
    plt.close(fig)
    pick = lambda ax, v, key: [r[key] for r in rows if r["axis"] == ax and r["value"] == v]
    num("mapCompleteDefault", 100 * mean(pick("mhz", 5, "complete")), "{:.0f}")
    num("mapComErrDefault", mean(pick("mhz", 5, "comErr")))
    num("mapComErrHalfHz", mean(pick("mhz", 0.5, "comErr")))
    num("mapCompleteHalfHz", 100 * mean(pick("mhz", 0.5, "complete")), "{:.0f}")
    num("mapCompleteLossSixty", 100 * mean(pick("loss", 60, "complete")), "{:.0f}")
    num("mapComErrLossSixty", mean(pick("loss", 60, "comErr")))
    for v, nm in ((0, "Zero"), (1, "One"), (2, "Two"), (5, "Five"), (10, "Ten"), (20, "Twenty")):
        num(f"pairCom{nm}", mean(pick("pairerr", v, "comErr")))
        num(f"pairMap{nm}", mean(pick("pairerr", v, "mapErr")))
    num("spurDefault", 100 * mean(pick("mhz", 5, "spurious")), "{:.0f}")
    num("mapErrDefault", mean(pick("mhz", 5, "mapErr")))
    num("bytesDefault", mean(pick("mhz", 5, "bytesPerRobotPerS")) / 1000, "{:.1f}")
    num("bytesOneHz", mean(pick("mhz", 1, "bytesPerRobotPerS")) / 1000, "{:.1f}")
    num("comErrDriftFive", mean(pick("drift", 5, "comErr")))


# ---------------- Fig: the hop-count scaling law ----------------
def knee(xs, ys, level=0.9):
    """Lowest message rate where mean completeness reaches `level` (log-linear interpolation)."""
    pts = sorted(zip(xs, ys))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 < level <= y1:
            f = (level - y0) / (y1 - y0)
            return math.exp(math.log(x0) + f * (math.log(x1) - math.log(x0)))
    if pts and pts[0][1] >= level:
        return None  # already complete at the slowest rate tried
    return None


def fig_scaling():
    rows = load("scaling")
    p = rows[0]["loss"] / 100
    combos = sorted({(r["n"], r["ttl"]) for r in rows})
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.8))
    colors = {20: GOLD, 50: TEAL, 100: PLUM}
    styles = {2: ":", 4: "-", 8: "--"}
    pts = []
    for n, T in combos:
        sub = [r for r in rows if r["n"] == n and r["ttl"] == T]
        xs, m, _ = agg(sub, "complete", "mhz")
        axs[0].plot(xs, [100 * v for v in m], color=colors[n], ls=styles[T], marker="o", ms=2.5, lw=1.2, label=f"N={n}, T={T:g} s")
        h = mean([r["hop"] for r in sub])
        k = knee(xs, m)
        if k is not None:
            pts.append((n, T, h, h / (2 * T * (1 - p)), k))
    axs[0].axhline(90, color=MUTED, lw=0.8, ls="--")
    axs[0].set_xscale("log"); axs[0].set_xticks([0.25, 0.5, 1, 2, 4]); axs[0].set_xticklabels(["0.25", "0.5", "1", "2", "4"]); axs[0].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axs[0].set_xlabel("Message rate f (Hz)"); axs[0].set_ylabel("Map complete (%)")
    axs[0].legend(fontsize=6, ncol=1, loc="lower right")
    axs[0].set_title("Completeness collapses below a knee")
    if pts:
        pred = [q[3] for q in pts]; meas = [q[4] for q in pts]
        slope = sum(a * b for a, b in zip(pred, meas)) / sum(a * a for a in pred)  # least squares through the origin
        ss_res = sum((b - slope * a) ** 2 for a, b in zip(pred, meas)); mb = mean(meas)
        ss_tot = sum((b - mb) ** 2 for b in meas)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
        for n, T, h, pr, k in pts:
            axs[1].plot(pr, k, marker={2: "^", 4: "o", 8: "s"}[T], color=colors[n], ms=5, ls="none")
        lim = max(max(pred), max(meas)) * 1.15
        axs[1].plot([0, lim], [0, slope * lim], color=INK, lw=1)
        axs[1].plot([0, lim], [0, lim], color=MUTED, lw=0.8, ls="--")
        axs[1].set_xlim(0, lim); axs[1].set_ylim(0, lim)
        axs[1].set_xlabel(r"Predicted $h\,/\,(2T(1-p))$ (Hz)"); axs[1].set_ylabel("Measured knee (Hz)")
        axs[1].set_title(f"Knee ≈ {slope:.2f} × prediction (R² = {r2:.2f})")
        num("scaleSlope", slope); num("scaleRtwo", r2); num("scaleCount", str(len(pts)))
        num("hopFifty", mean([q[2] for q in pts if q[0] == 50]), "{:.1f}")
        num("hopTwenty", mean([q[2] for q in pts if q[0] == 20]), "{:.1f}")
        num("hopHundred", mean([q[2] for q in pts if q[0] == 100]), "{:.1f}")
        kf = [q for q in pts if q[0] == 50 and q[1] == 4]
        if kf:
            num("kneeFiftyFour", kf[0][4]); num("predFiftyFour", kf[0][3])
        tab = [r"\begin{tabular}{@{}r r r r r@{}}", r"\toprule", r"$N$ & $T$ (s) & Hop eccentricity $h$ & Predicted (Hz) & Measured knee (Hz) \\", r"\midrule"]
        for n, T, h, pr, k in pts:
            tab.append(f"{n} & {T:g} & {h:.1f} & {pr:.2f} & {k:.2f} \\\\")
        tab += [r"\bottomrule", r"\end{tabular}"]
        (GEN / "tab_scaling.tex").write_text("\n".join(tab) + "\n")
    fig.tight_layout()
    fig.savefig(FIG / "fig_scaling.png")
    plt.close(fig)


# ---------------- Fig + table: life-cycle outcomes ----------------
CONDS = [("default", "Own maps", TEAL), ("oracle", "Oracle", INK), ("slowcomms", "0.5 Hz messages", GOLD), ("norelay", "No relay", RUST)]


def fig_cycle():
    rows = load("cycle_outcomes")
    sizes = sorted({r["n"] for r in rows})
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.5))
    w = 0.2
    for k, (cond, lab, col) in enumerate(CONDS):
        xs = [i + (k - 1.5) * w for i in range(len(sizes))]
        succ = [100 * mean([1.0 if r["success"] else 0.0 for r in rows if r["n"] == n and r["cond"] == cond]) for n in sizes]
        axs[0].bar(xs, succ, width=w, color=col, label=lab)
        cul = [[r["culminatedFrac"] for r in rows if r["n"] == n and r["cond"] == cond] for n in sizes]
        axs[1].errorbar(xs, [100 * mean(c) for c in cul], yerr=[100 * ci(c) for c in cul], color=col, marker="o", ms=3.5, ls="none", capsize=2)
        fd = [[r["frontDist"] for r in rows if r["n"] == n and r["cond"] == cond and r["frontDist"] is not None] for n in sizes]
        for x, f in zip(xs, fd):
            axs[2].plot([x] * len(f), f, marker="o", ms=2.2, ls="none", color=col, alpha=0.65)
    for a in axs:
        a.set_xticks(range(len(sizes))); a.set_xticklabels([str(n) for n in sizes]); a.set_xlabel("Swarm size N")
    axs[0].set_ylabel("Runs that succeed (%)"); axs[0].set_ylim(0, 105); axs[0].set_title("Success")
    axs[1].set_ylabel("Swarm that culminated (%)"); axs[1].set_ylim(0, 105); axs[1].set_title("Who made it")
    axs[2].axhline(load_site_r(), color=MUTED, ls="--", lw=0.8)
    axs[2].set_ylabel("Front to lamp at culmination (r)"); axs[2].set_title("Where it culminated")
    axs[0].legend(fontsize=6.5, loc="upper left", bbox_to_anchor=(0, 1.0))
    fig.tight_layout()
    fig.savefig(FIG / "fig_cycle_outcomes.png")
    plt.close(fig)
    # table
    keys = [("success", "Success", lambda v: f"{100 * mean([1.0 if x else 0.0 for x in v]):.0f}\\%"),
            ("culminatedFrac", "Culminated", lambda v: f"{100 * mean(v):.0f}\\%"),
            ("joinedFrac", "Joined a slug", lambda v: f"{100 * mean(v):.0f}\\%"),
            ("maxSlugs", "Slugs formed", lambda v: f"{mean(v):.1f}"),
            ("frontDist", "Front to lamp (r)", lambda v: f"{mean(v):.1f}"),
            ("arrival", "COM to lamp (r)", lambda v: f"{mean(v):.1f}"),
            ("tGrow", "Culmination (s)", lambda v: f"{mean(v):.0f}")]
    out = [r"\begin{tabular}{@{}l r " + "r " * len(keys) + "@{}}", r"\toprule",
           "Condition & $N$ & " + " & ".join(k[1] for k in keys) + r" \\", r"\midrule"]
    for cond, lab, _ in CONDS:
        for n in sizes:
            sub = [r for r in rows if r["n"] == n and r["cond"] == cond]
            cells = []
            for key, _, f in keys:
                v = [r[key] for r in sub if r[key] is not None]
                cells.append(f(v) if v else "--")
            out.append(f"{lab if n == sizes[0] else ''} & {n} & " + " & ".join(cells) + r" \\")
        out.append(r"\addlinespace")
    out[-1] = r"\bottomrule"
    out.append(r"\end{tabular}")
    (GEN / "tab_cycle.tex").write_text("\n".join(out) + "\n")
    for cond, nm in (("default", "Own"), ("oracle", "Oracle"), ("slowcomms", "Slow"), ("norelay", "NoRelay")):
        sub = [r for r in rows if r["cond"] == cond]
        num(f"succ{nm}", 100 * mean([1.0 if r["success"] else 0.0 for r in sub]), "{:.0f}")
        num(f"cul{nm}", 100 * mean([r["culminatedFrac"] for r in sub]), "{:.0f}")
        num(f"slugs{nm}", mean([r["maxSlugs"] for r in sub]), "{:.1f}")
        num(f"front{nm}", mean([r["frontDist"] for r in sub if r["frontDist"] is not None]), "{:.1f}")
        num(f"joined{nm}", 100 * mean([r["joinedFrac"] for r in sub]), "{:.0f}")
        num(f"mig{nm}", mean([r["migSpeed"] for r in sub if r["migSpeed"] is not None]))
        k = sum(1 for r in sub if r["success"])
        lo, hi = wilson(k, len(sub))
        num(f"succ{nm}Lo", 100 * lo, "{:.0f}"); num(f"succ{nm}Hi", 100 * hi, "{:.0f}")
        num(f"runs{nm}", str(len(sub)))
        fails = [r for r in sub if not r["success"]]
        num(f"fail{nm}", str(len(fails)))
        num(f"failLowCulOnly{nm}", str(sum(1 for r in fails if r["arrived"] and r["culminatedFrac"] < 0.5)))
        num(f"failNoArrOnly{nm}", str(sum(1 for r in fails if not r["arrived"] and r["culminatedFrac"] >= 0.5)))
    for n in sizes:
        sub = [r for r in rows if r["cond"] == "default" and r["n"] == n]
        num(f"succOwnN{['', 'Twenty', 'ThirtyFive', 'Fifty', 'Eighty'][sizes.index(n) + 1]}", 100 * mean([1.0 if r["success"] else 0.0 for r in sub]), "{:.0f}")
    num("cycleSeeds", str(len({r["seed"] for r in rows})))


def wilson(k, n, z=1.96):
    """95% Wilson score interval for k successes in n runs."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def load_site_r():
    return 5.0


# ---------------- Teaser: one life cycle ----------------
def stage_picks(rec):
    frames = rec["frames"]
    picks = []
    feed = [f for f in frames if f["lead"] == 0 and f["cyc"] == 1 and f["foods"]]
    if feed:
        picks.append(("Feed", feed[len(feed) // 3]))
    if rec.get("wave") is not None:
        picks.append(("Starve & stream", frames[rec["wave"]]))
    # first cycle only, and each stage's window ends when the lead stage first moves past it
    first = {}
    for i, f in enumerate(frames):
        if f["cyc"] == 1:
            first.setdefault(f["lead"], i)
    for stage, name, frac in ((2, "Slug", 2 / 3), (3, "Culminate", 1 / 2), (4, "Stalk & spores", 1 / 2)):
        if stage not in first:
            continue
        end = min([first[s2] for s2 in first if s2 > stage] + [len(frames)])
        fs = [f for f in frames[first[stage]:end] if f["lead"] == stage and f["cyc"] == 1]
        if fs:
            picks.append((name, fs[min(len(fs) - 1, int(len(fs) * frac))]))
    return picks


def draw_frame(ax, rec, f, pulses=True):
    AW, AH = rec["AW"], rec["AH"]
    board(ax, AW, AH)
    lx, ly = f["lamp"]
    for k, a in ((2.0, 0.12), (1.4, 0.18), (1.0, 0.3)):
        ax.add_patch(Circle((lx, ly), rec["siteR"] * k, facecolor="#f6d77a", edgecolor="none", alpha=a))
    for x, y, a in f["foods"]:
        ax.add_patch(Circle((x, y), 2.5 * math.sqrt(max(0.15, a)), facecolor="#8cc97a", edgecolor="#4f8f43", linewidth=0.8))
    if pulses:
        for u in f["u"]:
            if 0 <= u[5] < 0.9:
                ax.add_patch(Circle((u[0], u[1]), 1 + u[5] * rec["hear"], facecolor="none", edgecolor=LED["stream"], alpha=0.5 * (1 - u[5] / 0.9), linewidth=0.7))
    robots(ax, f["u"], ledcol)
    for u in f["u"]:
        if u[7]:
            ax.add_patch(Circle((u[0], u[1]), 1.5, facecolor="none", edgecolor=LED["stream"], linewidth=1.0))


def fig_teaser():
    rec = load("rec_v4")
    picks = stage_picks(rec)
    fig, axs = plt.subplots(1, len(picks), figsize=(7.2, 1.45))
    for ax, (name, f) in zip(axs, picks):
        draw_frame(ax, rec, f)
        ax.set_title(f"{name} ({f['t']:.0f} s)", fontsize=8.5, color=INK)
    fig.tight_layout(pad=0.3, w_pad=0.4)
    fig.savefig(FIG / "fig_teaser.png", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def fig_waves():
    rec = load("rec_v4")
    f = rec["frames"][rec["wave"]]
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    draw_frame(ax, rec, f)
    ax.set_title(f"Relay waves and streams, t = {f['t']:.0f} s", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig_waves.png")
    plt.close(fig)
    num("waveT", f["t"], "{:.0f}")


# ---------------- Fig: one robot's believed map vs truth ----------------
def fig_mapsnap():
    snap = load("rec_v4")["snap"]
    fig, ax = plt.subplots(figsize=(3.3, 2.9))
    ax.set_aspect("equal"); ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    true = {i: (u[0], u[1]) for i, u in enumerate(snap["u"])}
    known = {m[0] for m in snap["map"] if m[0] in true}
    robots(ax, [u for i, u in enumerate(snap["u"]) if i in known], lambda u: LED["slug"], lw=1.2)
    ox, oy = snap["x"], snap["y"]
    for i, dx, dy in snap["map"]:
        if i not in true:
            continue
        gx, gy = ox + dx, oy + dy
        tx, ty = true[i]
        ax.plot([gx, tx], [gy, ty], color=PLUM, lw=0.6, alpha=0.6)
        ax.add_patch(Circle((gx, gy), 0.85, facecolor="none", edgecolor=PLUM, linewidth=0.9, linestyle=(0, (2, 1.5))))
    me = snap["u"][snap["id"]]
    ax.add_patch(Circle((me[0], me[1]), 1.35, facecolor="none", edgecolor=INK, linewidth=1.6))
    ax.plot([snap["tc"]["x"]], [snap["tc"]["y"]], marker="X", color=INK, ms=8, mew=0)
    ax.plot([snap["ec"]["x"]], [snap["ec"]["y"]], marker="X", color=PLUM, ms=8, mew=0)
    xs = [u[0] for i, u in enumerate(snap["u"]) if i in known]; ys = [u[1] for i, u in enumerate(snap["u"]) if i in known]
    ax.set_xlim(min(xs) - 3, max(xs) + 3); ax.set_ylim(max(ys) + 3, min(ys) - 3)
    ax.set_title(f"Robot #{snap['id']}'s map holds {snap['know']} robots\n({snap['truth']} in its blob); COM off by {snap['comErr']:.1f} r", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig_map_snapshot.png")
    plt.close(fig)
    num("snapComErr", snap["comErr"], "{:.1f}")


def write_numbers():
    # a partial run (e.g. `plot.py teaser`) keeps the numbers it did not recompute
    import re
    path = GEN / "numbers.tex"
    old = {}
    if path.exists():
        for line in path.read_text().splitlines():
            m = re.match(r"\\newcommand\{\\(\w+)\}\{(.*)\}$", line)
            if m:
                old[m.group(1)] = m.group(2)
    merged = {**old, **NUM}
    NUM.clear(); NUM.update(merged)
    lines = ["% Generated by experiments/plot.py from experiments/results/*.json. Do not edit by hand."]
    for k in sorted(NUM):
        lines.append(f"\\newcommand{{\\{k}}}{{{NUM[k]}}}")
    (GEN / "numbers.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    import sys
    want = set(sys.argv[1:])
    for name, f in [("slug", fig_slug), ("slug4", tab_slug4), ("maps", fig_maps), ("scaling", fig_scaling), ("cycle", fig_cycle),
                    ("teaser", fig_teaser), ("waves", fig_waves), ("snap", fig_mapsnap)]:
        if not want or name in want:
            try:
                f()
            except FileNotFoundError as e:
                print("skipped", name, "(missing", pathlib.Path(e.filename).name + ")")
    write_numbers()
    print("figures written to", FIG, "and numbers to", GEN / "numbers.tex")
