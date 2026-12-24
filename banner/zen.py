"""Banner: a zen garden in space, in pixel art.

The 15 stones stand where they stand in the rock garden of Ryoan-ji, Kyoto, seen from the veranda.
Positions are measured by eye from figure 2 of Van Tonder, Lyons and Ejima, "Visual structure of a
Japanese Zen garden", Nature 419, 359 (2002). Sizes are adjusted so round planets do not overlap.

The sand behaves like water. Each of the five groups is a drop with its own rhythm, and all five
land together every 24 seconds, once per turn of the light.

Run `python3 banner/zen.py` to draw the four SVG files again.
"""
import math
from collections import defaultdict
from pathlib import Path

W, H, S = 840, 324, 3          # canvas and pixel size
GAP, RINGS = 12, 7             # groove spacing and grooves per planet
FRAMES, DAY = 32, 24           # light steps and seconds for one turn
# background, groove, night side, day side, ripple
THEMES = {"dark": ("#0d1117", "#2b3645", "#1d2530", "#f2ead8", "#f2ead8"),
          "light": ("#f1eadc", "#d8cdb8", "#333d4a", "#a9b1b1", "#333d4a")}
CRESTS = [(0, 0), (.22, .95), (.6, .1), (.95, .5), (1.35, .05), (1.75, .24), (2.3, 0)]  # seconds, brightness: one hit, then weaker waves
GROUPS = [  # seconds between drops, then x, y, radius of each stone
    (12, [(95, 157, 24), (62, 155, 8), (127, 147, 8), (48, 193, 10), (165, 164, 8)]),
    (6, [(295, 25, 16), (261, 43, 8)]),
    (4, [(494, 120, 12), (517, 104, 8), (514, 130, 8)]),
    (4.8, [(604, 93, 19), (638, 98, 9)]),
    (8, [(649, 231, 24), (680, 218, 8), (613, 243, 9)]),
]

BAYER = [[0]]
while len(BAYER) < 8:
    n = len(BAYER)
    BAYER = [[4 * BAYER[y % n][x % n] + ((0, 2), (3, 1))[y // n][x // n] for x in range(2 * n)] for y in range(2 * n)]


def runs(cells):
    """Join pixels on a row into one rectangle each."""
    d, rows = "", defaultdict(list)
    for x, y in cells:
        rows[y].append(x)
    for y, xs in sorted(rows.items()):
        xs.sort()
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x != prev + 1:
                w = (prev - start + 1) * S
                d += f"M{start * S} {y * S}h{w}v{S}h-{w}z"
                start = x
            prev = x
    return d


def sand():
    """Give each pixel to its nearest group, then keep the pixels that lie in a groove."""
    base, rings = [], defaultdict(list)
    for j in range(H // S):
        for i in range(W // S):
            x, y = (i + .5) * S, (j + .5) * S
            far, owner = min((math.hypot(x - a, y - b) - r, k) for k, (_, stones) in enumerate(GROUPS) for a, b, r in stones)
            if far < 0:
                continue
            if far < GAP * RINGS + S:
                if far >= GAP - S and (far + S) % GAP < S:
                    rings[owner, int((far + S) // GAP)].append((i, j))
            elif j % (GAP // S) == 1:
                base.append((i, j))
    return base, rings


def planet(r, turn):
    a = math.tau * turn + math.radians(140)
    light = (math.cos(a) * .85, -.42, math.sin(a) * .85)
    lit, n = [], math.ceil(r / S)
    for j in range(-n, n):
        for i in range(-n, n):
            u, v = (i + .5) * S / r, (j + .5) * S / r
            q = u * u + v * v
            if q < 1 and max(0, u * light[0] + v * light[1] + math.sqrt(1 - q) * light[2]) * 1.05 > (BAYER[j % 8][i % 8] + .5) / 64:
                lit.append((i, j))
    return runs(lit) or "M0 0"  # an empty path would stop the whole animation


def disc(r):
    n = math.ceil(r / S)
    return runs([(i, j) for j in range(-n, n) for i in range(-n, n) if math.hypot(i + .5, j + .5) * S < r])


def banner(theme, moving=True):
    bg, groove, night, day, ripple = THEMES[theme]
    base, rings = sand()
    everything = base + [c for cells in rings.values() for c in cells]
    out = f'<rect width="{W}" height="{H}" fill="{bg}"/><path fill="{groove}" d="{runs(everything)}"/>'
    css = ""
    if moving:
        for (owner, k), cells in sorted(rings.items()):
            every = GROUPS[owner][0]
            out += f'<path class="w{owner}" style="animation-delay:{.21 * k ** 1.08 - every:.2f}s" fill="{ripple}" fill-opacity="{1 - k * .115:.2f}" d="{runs(cells)}"/>'
        for owner, (every, _) in enumerate(GROUPS):
            wave = "".join(f"{100 * t / every:.1f}%{{opacity:{v}}}" for t, v in CRESTS)
            css += f".w{owner}{{opacity:0;animation:w{owner} {every}s linear infinite}}@keyframes w{owner}{{{wave}100%{{opacity:0}}}}"
            css += (f".p{owner}{{animation:p{owner} {every}s steps(1) infinite}}@keyframes p{owner}{{0%{{transform:translateY({S}px)}}"
                    f"{30 / every:.1f}%,100%{{transform:none}}}}")
    for owner, x, y, r in [(k, *stone) for k, (_, stones) in enumerate(GROUPS) for stone in stones]:
        frames = [planet(r, f / FRAMES) for f in range(FRAMES)] if moving else [planet(r, 0)]
        light = f'<path fill="{day}" d="{frames[0]}">' + (
            f'<animate attributeName="d" calcMode="discrete" dur="{DAY}s" repeatCount="indefinite" values="{";".join(frames)}"/>' if moving else "") + "</path>"
        out += f'<g transform="translate({x} {y})"><g class="p{owner}"><path fill="{night}" d="{disc(r)}"/>{light}</g></g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Pixel art: fifteen planets in a raked zen garden, placed like the stones of Ryoan-ji" shape-rendering="crispEdges"><style>{css}</style>{out}</svg>\n')


if __name__ == "__main__":
    here = Path(__file__).parent
    for theme in THEMES:
        (here / f"zen-{theme}.svg").write_text(banner(theme))
        (here / f"zen-{theme}-still.svg").write_text(banner(theme, moving=False))
