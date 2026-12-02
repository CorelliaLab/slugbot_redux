#!/usr/bin/env python3
"""Render the project video from recorded sim runs.

  node experiments/record.mjs        # writes experiments/results/rec_v1.json, rec_v4.json
  python3 experiments/make_video.py  # writes media/slugbot.mp4 (1280x720, 30 fps, H.264) and media/gifs/*.gif

The section GIFs are cut from the finished video by time; the segment times are tracked while
rendering, so the GIFs always match the video.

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
LED = {"wander": "#4f7cff", "eat": "#7cd66e", "seek": "#ffb347", "starve": "#a8562a", "listen": "#b98cff", "stream": "#ff6a1f",
       "slug": "#35d0c0", "grow": "#f2d45c", "stalk": "#ffffff", "spore": "#ff3bd0"}
V1COL = ["#8f8e88", "#35a7dc", "#f2d45c", "#ff3b7f", "#b98cff", "#5fbf8f"]  # interior, crawl, front, detached, broke, trailing
STAGES = ["FEEDING", "STARVING", "SLUG", "CULMINATING", "STALK & SPORES"]
STAGE_COL = [LED["eat"], LED["stream"], LED["slug"], LED["grow"], LED["spore"]]
SUB = {0: "Eating while the food lasts", 1: "Hungry robots relay click pulses; streams form",
       2: "Crawling to the light on maps each robot built by touch", 3: "Holding in the light; LEDs fade to white",
       4: "Front robots stay as a stalk; the rest scatter"}

plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"]})
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / "slugbot.mp4")],
                      stdin=subprocess.PIPE)


FRAMES = [0]
SEGMENTS = []  # (name, start s, end s), for the GIFs


def emit(n=1):
    FRAMES[0] += n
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
card("Slugbot v2", "A touch-first robot swarm that lives like a slime mold", n=FPS * 3)

# ---------------- part 1: v1 teardrop slug ----------------
chapter("1", "Touch rules make a slug", "Robots inside hold still; robots on the edge crawl toward the scent")
v1 = json.loads((RES / "rec_v1.json").read_text())["frames"]
seg0 = FRAMES[0] / FPS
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
SEGMENTS.append(("1-touch-rules-make-a-slug", seg0, FRAMES[0] / FPS, 1))
emit(FPS)

# ---------------- part 2: v4 life cycle ----------------
chapter("2", "Starve, relay, migrate", "Feed · relay waves pull hungry robots together · crawl to the light · stalk & spores")
rec = json.loads((RES / "rec_v4.json").read_text())
AW, AH, HEAR = rec["AW"], rec["AH"], rec["hear"]
seg0 = FRAMES[0] / FPS
for f in rec["frames"]:
    ax = board_axes((-AW / 2 - 1, AW / 2 + 1), (-AH / 2 - 7, AH / 2 + 1))
    ax.add_patch(plt.Rectangle((-AW / 2, -AH / 2), AW, AH, facecolor="none", edgecolor="#555", linewidth=1.5))
    lx, ly = f["lamp"]
    for k, a in ((2.0, 0.10), (1.4, 0.16), (1.0, 0.26)):
        ax.add_patch(Circle((lx, ly), rec["siteR"] * k, facecolor="#ffe8a0", edgecolor="none", alpha=a))
    for x, y, a in f["foods"]:
        ax.add_patch(Circle((x, y), 2.5 * math.sqrt(max(0.15, a)), facecolor="#7cd66e", edgecolor="#3e8f3a", linewidth=1))
    for u in f["u"]:
        if 0 <= u[5] < 0.9:
            ax.add_patch(Circle((u[0], u[1]), 1 + u[5] * HEAR, facecolor="none", edgecolor=LED["stream"], alpha=0.5 * (1 - u[5] / 0.9), linewidth=1.1))

    def col(u):
        if u[2] == "grow":
            c0 = matplotlib.colors.to_rgb(LED["grow"]); k = u[3]
            return tuple(c + (1 - c) * k for c in c0)
        if u[2] == "spore" and u[4] < 1.5:
            return "#ffffff" if int(u[4] * 6) % 2 else LED["spore"]
        return LED.get(u[2], "#888888")
    robots(ax, f["u"], col, lw=2.0)
    for u in f["u"]:
        if u[7]:
            ax.add_patch(Circle((u[0], u[1]), 1.5, facecolor="none", edgecolor=LED["stream"], linewidth=1.5))
    label(ax, STAGES[f["lead"]], f"{SUB[f['lead']]} · t = {f['t']:.0f} s", STAGE_COL[f["lead"]])
    emit(1)
SEGMENTS.append(("2-starve-relay-migrate", seg0, FRAMES[0] / FPS, 2))
emit(FPS)

# ---------------- part 3: one robot's map ----------------
chapter("3", "Each robot builds its own map", "Contact lists passed only between touching neighbors")
seg0 = FRAMES[0] / FPS
snap = rec["snap"]
true = {i: (u[0], u[1]) for i, u in enumerate(snap["u"])}
known = {m[0] for m in snap["map"] if m[0] in true}
xs = [true[i][0] for i in known]; ys = [true[i][1] for i in known]
mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
span = max(max(xs) - min(xs), (max(ys) - min(ys)) * 16 / 9) / 2 + 6
for step in range(FPS * 5):
    k = min(1, step / (FPS * 2))
    ax = board_axes((mx - span, mx + span), (my - span * 9 / 16, my + span * 9 / 16))
    robots(ax, [snap["u"][i] for i in known], lambda u: LED["slug"], lw=2.0)
    ox, oy = snap["x"], snap["y"]
    for i, dx, dy in snap["map"]:
        if i not in true:
            continue
        gx, gy = ox + dx, oy + dy
        tx, ty = true[i]
        px, py = tx + (gx - tx) * k, ty + (gy - ty) * k
        ax.plot([px, tx], [py, ty], color="#b98cff", lw=1, alpha=0.6 * k)
        ax.add_patch(Circle((px, py), 0.85, facecolor="none", edgecolor="#b98cff", linewidth=1.4, linestyle=(0, (3, 2)), alpha=k))
    me = snap["u"][snap["id"]]
    ax.add_patch(Circle((me[0], me[1]), 1.4, facecolor="none", edgecolor="#ffffff", linewidth=2.5))
    label(ax, f"ROBOT #{snap['id']}'S MAP", f"Dashed purple = where it thinks robots are · COM off by {snap['comErr']:.1f} robot radii", "#b98cff")
    emit(1)
SEGMENTS.append(("3-each-robot-builds-its-own-map", seg0, FRAMES[0] / FPS, 1))

# ---------------- end card ----------------
credit = os.environ.get("SLUGBOT_CREDIT", "Idea, direction and review: Von Simmons")
small = (credit + "\n" if credit else "") + "Implementation: Claude Opus 5.5 (Anthropic), AI collaborator\nSims, paper and build files: corellialab.github.io/slugbot_redux"
card("Slugbot v2", "Pick it up and keep going.", n=FPS * 4, small=small)

ff.stdin.close()
ff.wait()
print("wrote", OUT / "slugbot.mp4")

# ---------------- section GIFs, cut from the finished video by time ----------------
GIFS = OUT / "gifs"
GIFS.mkdir(exist_ok=True)
for old in GIFS.glob("*.gif"):
    old.unlink()
for name, a, b, speed in SEGMENTS:
    f = f"setpts=PTS/{speed},fps=15,scale=640:-1:flags=lanczos"
    if name.startswith("3-"):
        f += ",tpad=stop_mode=clone:stop_duration=2.5"
    pal = GIFS / "_pal.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(OUT / "slugbot.mp4"), "-vf", f + ",palettegen=max_colors=96:stats_mode=diff", str(pal)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(OUT / "slugbot.mp4"), "-i", str(pal),
                    "-lavfi", f + " [x]; [x][1:v] paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", "-loop", "0", str(GIFS / f"{name}.gif")], check=True)
    pal.unlink()
    print(f"gif {name}: {a:.2f}-{b:.2f} s at {speed}x")
(OUT / "gifs" / "SEGMENTS.txt").write_text("".join(f"{n}\t{a:.2f}\t{b:.2f}\t{s}x\n" for n, a, b, s in SEGMENTS))
# poster frame: a mid-slug frame of part 2
_, a2, b2, _ = SEGMENTS[1]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a2 + 0.62 * (b2 - a2):.3f}", "-i", str(OUT / "slugbot.mp4"), "-frames:v", "1", "-q:v", "3", str(OUT / "poster.jpg")], check=True)
print("poster", OUT / "poster.jpg")
