"""Banner: a zen garden in space, in pixel art.

The 15 stones stand where they stand in the rock garden of Ryoan-ji, Kyoto, seen from the veranda.
Positions are measured by eye from figure 2 of Van Tonder, Lyons and Ejima, "Visual structure of a
Japanese Zen garden", Nature 419, 359 (2002). Sizes are adjusted so round planets do not overlap.

The sand behaves like water. Each of the five groups is a drop with its own rhythm, and all five
land together every 24 seconds. Each planet turns at its own speed, direction and tilt, and all 15
face the light the same way again every 48 seconds.

Run `python3 banner/zen.py` to draw the four SVG files again.
"""
import math
from collections import defaultdict
from pathlib import Path

W, H, S = 840, 324, 3          # canvas and pixel size
GAP, RINGS = 12, 7             # groove spacing and grooves per planet
SUN = (-.65, -.42, .55)        # where the light comes from when all planets agree
# groove, night side, day side, ripple. No background, so the page colour shows through.
THEMES = {"dark": ("#2b3645", "#1d2530", "#f2ead8", "#f2ead8"),
          "light": ("#dde1e6", "#333d4a", "#a9b1b1", "#333d4a")}
CRESTS = [(0, 0), (.22, .95), (.6, .1), (.95, .5), (1.35, .05), (1.75, .24), (2.3, 0)]  # seconds, brightness: one hit, then weaker waves
GROUPS = [  # seconds between drops, then x, y, radius, seconds per turn (minus turns the other way), tilt in degrees
    (12, [(95, 157, 24, 48, 20), (62, 155, 8, -12, -35), (127, 147, 8, 16, 50), (48, 193, 10, 24, -15), (165, 164, 8, -16, 30)]),
    (6, [(295, 25, 16, -24, -25), (261, 43, 8, 12, 40)]),
    (4, [(494, 120, 12, 16, -45), (517, 104, 8, -24, 15), (514, 130, 8, 12, 60)]),
    (4.8, [(604, 93, 19, -48, 35), (638, 98, 9, 16, -20)]),
    (8, [(649, 231, 24, 24, -40), (680, 218, 8, -12, 10), (613, 243, 9, -16, 55)]),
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
            far, owner = min((math.hypot(x - a, y - b) - r, k) for k, (_, stones) in enumerate(GROUPS) for a, b, r, *_ in stones)
            if far < 0:
                continue
            if far < GAP * RINGS + S:
                if far >= GAP - S and (far + S) % GAP < S:
                    rings[owner, int((far + S) // GAP)].append((i, j))
            elif j % (GAP // S) == 1:
                base.append((i, j))
    return base, rings


def light_at(turn, tilt):
    """Turn the sun direction around a planet's own tilted axis (Rodrigues' rotation)."""
    t, a = math.radians(tilt), math.tau * turn
    axis = (math.sin(t), -math.cos(t), 0)
    dot = sum(p * q for p, q in zip(axis, SUN))
    cross = (axis[1] * SUN[2], -axis[0] * SUN[2], axis[0] * SUN[1] - axis[1] * SUN[0])
    return [v * math.cos(a) + c * math.sin(a) + k * dot * (1 - math.cos(a)) for v, c, k in zip(SUN, cross, axis)]


def planet(r, turn, tilt):
    light = light_at(turn, tilt)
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
    groove, night, day, ripple = THEMES[theme]
    base, rings = sand()
    everything = base + [c for cells in rings.values() for c in cells]
    out = f'<path fill="{groove}" d="{runs(everything)}"/>'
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
    for owner, x, y, r, day_length, tilt in [(k, *stone) for k, (_, stones) in enumerate(GROUPS) for stone in stones]:
        seconds = abs(day_length)
        steps = 48 if r > 15 else 32
        frames = [planet(r, math.copysign(f / steps, day_length), tilt) for f in range(steps if moving else 1)]
        light = f'<path fill="{day}" d="{frames[0]}">' + (
            f'<animate attributeName="d" calcMode="discrete" dur="{seconds}s" repeatCount="indefinite" values="{";".join(frames)}"/>' if moving else "") + "</path>"
        out += f'<g transform="translate({x} {y})"><g class="p{owner}"><path fill="{night}" d="{disc(r)}"/>{light}</g></g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Pixel art: fifteen planets in a raked zen garden, placed like the stones of Ryoan-ji" shape-rendering="crispEdges"><style>{css}</style>{out}</svg>\n')


if __name__ == "__main__":
    here = Path(__file__).parent
    for theme in THEMES:
        (here / f"zen-{theme}.svg").write_text(banner(theme))
        (here / f"zen-{theme}-still.svg").write_text(banner(theme, moving=False))
