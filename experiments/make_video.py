#!/usr/bin/env python3
"""Render the project video from recorded sim runs.

  node experiments/record.mjs        # writes experiments/results/rec_v1.json, rec_v3.json
  python3 experiments/make_video.py  # writes media/slugbot.mp4 (1280x720, 30 fps, H.264)

Set SLUGBOT_CREDIT="Idea and direction: Your Name" to put a human credit on the end card.
"""
import json
import math
import os
import pathlib
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
OUT = ROOT / "media"
OUT.mkdir(exist_ok=True)
W, H, FPS, DPI = 1280, 720, 30, 100
BOARD, BG, INK, DIM = "#1e1e1e", "#151515", "#ecebe6", "#9a9993"
LED = {"wander": "#4f7cff", "seek": "#ffb347", "listen": "#b98cff", "heard": "#ffd08a", "join": "#ff6a1f",
       "slug": "#35d0c0", "grow": "#f2d45c", "spore": "#ff3bd0"}
V1COL = ["#8f8e88", "#35a7dc", "#f2d45c", "#ff3b7f", "#b98cff", "#5fbf8f"]  # interior, crawl, front, detached, broke, trailing
STAGES = ["FORAGING", "AGGREGATING", "SLUG", "GROWING STALK", "SPORULATING"]
STAGE_COL = [LED["wander"], LED["join"], LED["slug"], LED["grow"], LED["spore"]]
SUB = {0: "Wandering at random, listening", 1: "First robot at the food clicks; listeners steer by sound",
       2: "Migrating on maps each robot built by touch", 3: "Holding on the food; LEDs fade to white", 4: "Repelling apart to forage again"}

plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"]})
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / "slugbot.mp4")],
                      stdin=subprocess.PIPE)


def emit(n=1):
    fig.canvas.draw()
    buf = bytes(fig.canvas.buffer_rgba())
    for _ in range(n):
        ff.stdin.write(buf)


def card(title, sub="", n=FPS * 3, small=""):
    fig.clf()
    fig.text(0.5, 0.56, title, ha="center", va="center", color=INK, fontsize=40, fontweight="semibold")
    if sub:
        fig.text(0.5, 0.44, sub, ha="center", va="center", color=DIM, fontsize=18)
    if small:
        fig.text(0.5, 0.2, small, ha="center", va="center", color=DIM, fontsize=13, linespacing=1.6)
    emit(n)


def chapter(num, title, sub, n=int(FPS * 2.2)):
    fig.clf()
    fig.text(0.08, 0.55, num, color=STAGE_COL[2], fontsize=22, fontweight="semibold")
    fig.text(0.08, 0.47, title, color=INK, fontsize=34, fontweight="semibold")
    fig.text(0.08, 0.39, sub, color=DIM, fontsize=16)
    emit(n)


def board_axes(xlim, ylim):
    fig.clf()
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(BOARD)
    ax.set_xlim(*xlim); ax.set_ylim(ylim[1], ylim[0]); ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")
    return ax


def robots(ax, units, colfn, r=1.0, lw=2.4):
    for u in units:
        ax.add_patch(Circle((u[0], u[1]), r * 0.9, facecolor="#262626", edgecolor=colfn(u), linewidth=lw))


def label(ax, head, sub, col):
    ax.add_patch(plt.Rectangle((0.02, 0.86), 0.5, 0.11, transform=ax.transAxes, facecolor="#0f0f0f", alpha=0.85, edgecolor=col, linewidth=1.5))
    ax.add_patch(Circle((0.042, 0.915), 0.011, transform=ax.transAxes, facecolor=col, edgecolor="none"))
    ax.text(0.062, 0.935, head, transform=ax.transAxes, color=INK, fontsize=15, fontweight="semibold", va="center")
    ax.text(0.062, 0.89, sub, transform=ax.transAxes, color="#cfcec8", fontsize=11.5, va="center")


# ---------------- title ----------------
card("Slugbot", "A touch-only robot swarm that lives like a slime mold", n=FPS * 3)

# ---------------- part 1: v1 teardrop slug ----------------
chapter("1", "Touch rules make a slug", "Robots inside hold still; robots on the edge crawl toward the scent")
v1 = json.loads((RES / "rec_v1.json").read_text())["frames"]
cx = cy = None
for i, f in enumerate(v1):
    us = [u for u in f["u"] if u[2] != 4]
    mx = sum(u[0] for u in us) / len(us); my = sum(u[1] for u in us) / len(us)
    cx = mx if cx is None else cx + (mx - cx) * 0.15
    cy = my if cy is None else cy + (my - cy) * 0.15
    ax = board_axes((cx - 34, cx + 34), (cy - 19, cy + 19))
    sx, sy = f["S"]
    ax.add_patch(Circle((sx, sy), 1.2, facecolor="#f2d45c", edgecolor="none"))
    for k in range(3):
        ax.add_patch(Circle((sx, sy), 2 + k * 3, facecolor="none", edgecolor="#f2d45c", alpha=0.25 - k * 0.07, linewidth=1.2))
    robots(ax, f["u"], lambda u: V1COL[u[2]])
    label(ax, "TEARDROP SLUG", f"Interior holds (grey) · edge crawls (blue) · front settles (yellow) · t = {f['t']:.0f} s", STAGE_COL[2])
    emit(1)
emit(FPS)

# ---------------- part 2: v3 life cycle ----------------
chapter("2", "A full life cycle, no central planner", "Forage · click to gather · migrate · grow · scatter")
rec = json.loads((RES / "rec_v3.json").read_text())
AW, AH = rec["AW"], rec["AH"]
for f in rec["frames"]:
    ax = board_axes((-AW / 2 - 1, AW / 2 + 1), (-AH / 2 - 7, AH / 2 + 1))
    ax.add_patch(plt.Rectangle((-AW / 2, -AH / 2), AW, AH, facecolor="none", edgecolor="#555", linewidth=1.5))
    for food in (f.get("f1"), f.get("f2")):
        if food:
            ax.add_patch(Circle(food, 2.5, facecolor="#7cd66e", edgecolor="#3e8f3a", linewidth=1))
    for u in f["u"]:
        if u[5] >= 0 and u[5] < 0.9:
            ax.add_patch(Circle((u[0], u[1]), 1 + u[5] * 10, facecolor="none", edgecolor=LED["join"], alpha=0.55 * (1 - u[5] / 0.9), linewidth=1.2))

    def col(u):
        if u[2] == "grow":
            c0 = matplotlib.colors.to_rgb(LED["grow"]); k = u[3]
            return tuple(c + (1 - c) * k for c in c0)
        if u[2] == "spore" and u[4] < 1.5:
            return "#ffffff" if int(u[4] * 6) % 2 else LED["spore"]
        return LED[u[2]]
    robots(ax, f["u"], col, lw=2.0)
    label(ax, STAGES[f["lead"]], f"{SUB[f['lead']]} · t = {f['t']:.0f} s", STAGE_COL[f["lead"]])
    emit(1)
emit(FPS)

# ---------------- part 3: one robot's map ----------------
chapter("3", "Each robot builds its own map", "Contact lists passed only between touching neighbors")
snap = rec["snap"]
known = {m[0] for m in snap["map"]}
true = {i: (u[0], u[1]) for i, u in enumerate(snap["u"])}
xs = [true[i][0] for i in known]; ys = [true[i][1] for i in known]
mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
span = max(max(xs) - min(xs), (max(ys) - min(ys)) * 16 / 9) / 2 + 6
for step in range(FPS * 5):
    k = min(1, step / (FPS * 2))
    ax = board_axes((mx - span, mx + span), (my - span * 9 / 16, my + span * 9 / 16))
    robots(ax, [snap["u"][i] for i in known], lambda u: LED["slug"], lw=2.0)
    ox, oy = snap["x"], snap["y"]
    for i, dx, dy in snap["map"]:
        gx, gy = ox + dx, oy + dy
        tx, ty = true[i]
        px, py = tx + (gx - tx) * k, ty + (gy - ty) * k
        ax.plot([px, tx], [py, ty], color="#b98cff", lw=1, alpha=0.6 * k)
        ax.add_patch(Circle((px, py), 0.85, facecolor="none", edgecolor="#b98cff", linewidth=1.4, linestyle=(0, (3, 2)), alpha=k))
    me = snap["u"][snap["id"]]
    ax.add_patch(Circle((me[0], me[1]), 1.4, facecolor="none", edgecolor="#ffffff", linewidth=2.5))
    label(ax, f"ROBOT #{snap['id']}'S MAP", f"Dashed purple = where it thinks robots are · COM off by {snap['comErr']:.1f} robot radii", "#b98cff")
    emit(1)

# ---------------- end card ----------------
credit = os.environ.get("SLUGBOT_CREDIT", "")
small = (credit + "\n" if credit else "") + "Implementation: Claude Opus 5.5 (Anthropic), AI collaborator\nSims, paper and build files: corellialab.github.io/slugbot"
card("Slugbot", "Pick it up and keep going.", n=FPS * 4, small=small)

ff.stdin.close()
ff.wait()
print("wrote", OUT / "slugbot.mp4")

# GIFs of each section (no title cards), made from the finished video:
#   ffmpeg -ss 5.2   -to 18.2  -i media/slugbot.mp4 ...  -> media/gifs/1-touch-rules-make-a-slug.gif (1x)
#   ffmpeg -ss 20.4  -to 56.6  -i media/slugbot.mp4 ...  -> media/gifs/2-life-cycle-no-planner.gif (2x speed)
#   ffmpeg -ss 58.87 -to 63.85 -i media/slugbot.mp4 ...  -> media/gifs/3-each-robot-builds-its-own-map.gif (+2.5 s hold)
# Filters: fps=15, scale=640:-1, palettegen max_colors=96 + paletteuse bayer dither. See git history for the exact command.
