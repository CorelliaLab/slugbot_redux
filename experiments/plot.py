#!/usr/bin/env python3
"""Make the paper figures from experiments/results/*.json -> paper/figures/*.png"""
import json
import math
import pathlib
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
FIG = ROOT / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#2b2d35", "#6b6e78", "#e4e1d8"
GOLD, TEAL, PLUM = "#c99a1e", "#2f8f88", "#7a5c9e"
# LED mode colors, darkened slightly so they read on paper
LED = {"wander": "#3d63d8", "seek": "#e08a1e", "listen": "#8a63d2", "heard": "#d9a441", "join": "#e2561b",
       "slug": "#1fa596", "grow": "#d4ac16", "spore": "#d52fae"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.titleweight": "bold",
                     "axes.titlesize": 9.5, "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 220})


def load(name):
    return json.loads((RES / f"{name}.json").read_text())


def agg(rows, key, by):
    d = defaultdict(list)
    for r in rows:
        d[r[by]].append(r[key])
    xs = sorted(d)
    m = [sum(d[x]) / len(d[x]) for x in xs]
    s = [math.sqrt(sum((v - mm) ** 2 for v in d[x]) / len(d[x])) for x, mm in zip(xs, m)]
    return xs, m, s


def draw_robots(ax, units, color_of, r=1.0, lw=1.6):
    for u in units:
        ax.add_patch(Circle((u[0], u[1]), r * 0.92, facecolor="#f4f2ec", edgecolor=color_of(u), linewidth=lw))


# ---------------- Fig: slug speed vs shape ----------------
def fig_slug():
    rows = load("slug_vs_lag")
    lagged = [r for r in rows if r["lag"] != "round"]
    rnd = [r for r in rows if r["lag"] == "round"]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.4))
    for ax, key, lab in [(axs[0], "speedFrac", "Slug speed (fraction of wheel speed)"), (axs[1], "LW", "Length / width")]:
        xs, m, s = agg(lagged, key, "lag")
        ax.errorbar(xs, m, yerr=s, color=TEAL, marker="o", ms=4, lw=1.6, capsize=2)
        base = sum(r[key] for r in rnd) / len(rnd)
        ax.axhline(base, color=MUTED, ls="--", lw=1)
        ax.text(0.02, base, " round preset", va="bottom", ha="left", color=MUTED, fontsize=8, transform=ax.get_yaxis_transform())
        ax.set_xlabel("Tail lag")
        ax.set_ylabel(lab)
    axs[0].set_title("Teardrops are slower...")
    axs[1].set_title("...but more elongated")
    fig.tight_layout()
    fig.savefig(FIG / "fig_slug_tradeoff.png")
    plt.close(fig)


# ---------------- Fig: map quality vs comms ----------------
def fig_maps():
    rows = load("maps_vs_comms")
    axes = [("loss", "Message loss (%)", False), ("mhz", "Touch message rate (Hz)", True), ("drift", "Compass drift (deg/√s)", False)]
    fig, axs = plt.subplots(2, 3, figsize=(6.8, 3.6), sharey="row")
    for j, (k, lab, logx) in enumerate(axes):
        sub = [r for r in rows if r["axis"] == k]
        xs, m, s = agg(sub, "complete", "value")
        axs[0, j].errorbar(xs, [100 * v for v in m], yerr=[100 * v for v in s], color=TEAL, marker="o", ms=4, lw=1.6, capsize=2)
        xs, m, s = agg(sub, "comErr", "value")
        axs[1, j].errorbar(xs, m, yerr=s, color=GOLD, marker="o", ms=4, lw=1.6, capsize=2)
        axs[1, j].set_xlabel(lab)
        if logx:
            axs[0, j].set_xscale("log"); axs[1, j].set_xscale("log")
            axs[1, j].set_xticks([0.5, 1, 2, 5, 10]); axs[1, j].set_xticklabels(["0.5", "1", "2", "5", "10"])
            axs[0, j].set_xticks([0.5, 1, 2, 5, 10]); axs[0, j].set_xticklabels([])
    axs[0, 0].set_ylabel("Map complete (%)")
    axs[1, 0].set_ylabel("COM error (r)")
    axs[0, 0].set_ylim(50, 104)
    fig.suptitle("Each robot's own map stays complete until messages get rare", x=0.02, ha="left", fontsize=9.5, fontweight="bold", color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig_maps_vs_comms.png")
    plt.close(fig)


# ---------------- Fig: decentralized life cycle timing vs N ----------------
def fig_cycle():
    rows = load("cycle_vs_n")
    rows.sort(key=lambda r: (r["n"], r["seed"]))
    fig, ax = plt.subplots(figsize=(6.6, 2.5))
    phases = [("food", "slug", "Aggregate", LED["join"]), ("slug", "grow", "Slug", LED["slug"]),
              ("grow", "spore", "Grow", LED["grow"]), ("spore", "done", "Spore", LED["spore"])]
    labels = []
    for i, r in enumerate(rows):
        y = len(rows) - 1 - i
        for a, b, name, c in phases:
            if r.get(a) is not None and r.get(b) is not None:
                ax.barh(y, r[b] - r[a], left=r[a], color=c, height=0.62, edgecolor="white", linewidth=0.6, label=name if i == 0 else None)
        ax.text(r["done"] + 4, y, f"{round(100 * r['slugFrac'])}% in slug", va="center", fontsize=7.5, color=MUTED)
        labels.append(f"N = {r['n']}")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(list(reversed(labels)))
    ax.set_xlabel("Simulated time (s)")
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.2), fontsize=8)
    ax.set_xlim(0, max(r["done"] for r in rows) * 1.18)
    fig.tight_layout()
    fig.savefig(FIG / "fig_cycle_vs_n.png")
    plt.close(fig)


# ---------------- Teaser: one decentralized life cycle ----------------
def fig_teaser():
    rec = load("rec_v3")
    frames, AW, AH = rec["frames"], rec["AW"], rec["AH"]
    picks, names = [], ["Forage", "Aggregate", "Slug", "Grow", "Spore"]
    for stage in range(5):
        fs = [f for f in frames if f["lead"] == stage and f["cyc"] == 1]
        if stage == 0:
            fs = [f for f in frames if f["t"] < 3]
        if not fs:
            continue
        pick = fs[len(fs) * 2 // 3] if stage in (1, 2) else fs[len(fs) // 2]
        if stage == 4:
            pick = fs[-1]
        picks.append((names[stage], pick))
    fig, axs = plt.subplots(1, len(picks), figsize=(7.2, 2.0))
    for ax, (name, f) in zip(axs, picks):
        ax.set_xlim(-AW / 2, AW / 2); ax.set_ylim(AH / 2, -AH / 2); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(True); s.set_color(GRID)
        for food in (f.get("f1"), f.get("f2")):
            if food:
                ax.add_patch(Circle(food, 2.5, facecolor="#8cc97a", edgecolor="#4f8f43", linewidth=0.8))

        def col(u):
            if u[2] == "grow":
                k = u[3]; c0 = matplotlib.colors.to_rgb(LED["grow"]); return tuple(c0[i] + (0.75 - c0[i]) * k for i in range(3))
            return LED.get(u[2], MUTED)
        draw_robots(ax, f["u"], col, lw=1.1)
        ax.set_title(name, fontsize=9, color=INK)
    fig.tight_layout(pad=0.3, w_pad=0.4)
    fig.savefig(FIG / "fig_teaser.png")
    plt.close(fig)


# ---------------- Fig: one robot's believed map vs truth ----------------
def fig_mapsnap():
    snap = load("rec_v3")["snap"]
    fig, ax = plt.subplots(figsize=(3.3, 2.9))
    ax.set_aspect("equal"); ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    true = {i: (u[0], u[1]) for i, u in enumerate(snap["u"])}
    known = {m[0] for m in snap["map"]}
    draw_robots(ax, [u for i, u in enumerate(snap["u"]) if i in known], lambda u: LED["slug"], lw=1.2)
    ox, oy = snap["x"], snap["y"]
    for i, dx, dy in snap["map"]:
        gx, gy = ox + dx, oy + dy
        tx, ty = true[i]
        ax.plot([gx, tx], [gy, ty], color=PLUM, lw=0.6, alpha=0.6)
        ax.add_patch(Circle((gx, gy), 0.85, facecolor="none", edgecolor=PLUM, linewidth=0.9, linestyle=(0, (2, 1.5))))
    me = snap["u"][snap["id"]]
    ax.add_patch(Circle((me[0], me[1]), 1.35, facecolor="none", edgecolor=INK, linewidth=1.6))
    ex, ey = ox + snap["erel"][0], oy + snap["erel"][1]
    ax.plot([snap["tc"]["x"]], [snap["tc"]["y"]], marker="X", color=INK, ms=8, mew=0)
    ax.plot([ex], [ey], marker="X", color=PLUM, ms=8, mew=0)
    xs = [u[0] for i, u in enumerate(snap["u"]) if i in known]; ys = [u[1] for i, u in enumerate(snap["u"]) if i in known]
    ax.set_xlim(min(xs) - 3, max(xs) + 3); ax.set_ylim(max(ys) + 3, min(ys) - 3)
    ax.set_title(f"Robot #{snap['id']}'s map holds {snap['know']} robots\n({snap['truth']} touch its blob now); COM off by {snap['comErr']:.1f} r", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig_map_snapshot.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_slug(); fig_maps(); fig_cycle(); fig_teaser(); fig_mapsnap()
    print("figures written to", FIG)
