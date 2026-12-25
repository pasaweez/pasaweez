"""Draw the gardener: still pictures (SVG, PNG) and animations (GIF).

Run from any folder: uv run --no-project --with pillow python mascot/draw.py
Change GARDENER or COLOURS below, then run it again.
"""
import random
from pathlib import Path

from PIL import Image

OUT = Path(__file__).parent

# T hat, H hat band, N body, L glasses, E eyes, B rake, . empty
GARDENER = """
......TTTT..........
....TTTTTTTT........
..HHHHHHHHHHHH...B..
TTTTTTTTTTTTTTTT.B..
...NNNNNNNNNN....B..
...LLLNNNNLLL....B..
..LNENLLLLNENL...B..
..LNENLNNLNENL...B..
...LLLNNNNLLL....B..
...NNNNNNNNNNNNNNB..
...NNNNNNNNNN....B..
..NNNNNNNNNNNN.BBBBB
..NNNNNNNNNNNN.B.B.B
""".split()
ARM = 9  # the row of the arm

COLOURS = {
    "sand": dict(bg="#ebe4d5", line="#cdc3ad", T="#e0a94c", H="#4c6b2c", N="#4f7299", L="#1d2530", E="#f2ead8", B="#a9825a"),
    "moss": dict(bg="#4c6b2c", line="#3a5421", T="#e3b565", H="#1d2530", N="#f2ead8", L="#1d2530", E="#1d2530", B="#b98f63"),
    "night": dict(bg="#1a2029", line="#354152", T="#e3b565", H="#6f9a4a", N="#4f7299", L="#f2ead8", E="#f2ead8", B="#a9825a"),
}
# O leaf, R and r stone, M moss
GARDEN = {
    "sand": dict(O="#d9622b", R="#87909a", r="#5b6670", M="#6f9a4a"),
    "night": dict(O="#f0814a", R="#87909a", r="#5b6670", M="#4c6b2c"),
}

# without the rake and the arm
BODY = [row[:13] if y == ARM else row[:16].replace("B", ".") if y < 11 else row[:14] for y, row in enumerate(GARDENER)]
LEAF = [[".OO", "OO."], ["OO.", ".OO"]]
STONE = ["....RRR.....", "..RRRRRrr...", ".MRRRRRrrr..", "MMMRRRrrrrrM", ".MMMMMMMMMM."]


class Canvas:
    def __init__(self, width, height, colours):
        self.colours = {k: tuple(bytes.fromhex(v[1:])) for k, v in colours.items()}
        self.image = Image.new("RGB", (width, height), self.colours["bg"])

    def put(self, x, y, key):
        if 0 <= x < self.image.width and 0 <= y < self.image.height:
            self.image.putpixel((x, y), self.colours[key])

    def art(self, x, y, rows):
        for dy, row in enumerate(rows):
            for dx, key in enumerate(row):
                if key != ".":
                    self.put(x + dx, y + dy, key)

    def gardener(self, x, y, reach=0, hop=0, blink=False):
        """reach moves the rake away from the body, hop lifts the body one pixel."""
        rows = [r.replace("E", "N") if blink and i == 6 else r for i, r in enumerate(BODY)]
        self.art(x, y - hop, rows)
        self.art(x + 13, y + ARM - hop, ["N" * (4 + reach)])
        self.art(x + 17 + reach, y + 2, ["B"] * 9)
        self.art(x + 15 + reach, y + 11, ["BBBBB", "B.B.B"])


def write_still(name, size, colours, x, y, rows, lines=(), background=True):
    """x and y may be half cells, so the SVG has its own coordinates and the PNG uses a 40 px cell."""
    cell = 40
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges">']
    image = Image.new("RGBA", (size * cell, size * cell), colours["bg"] if background else (0, 0, 0, 0))
    if background:
        svg.append(f'<rect width="{size}" height="{size}" fill="{colours["bg"]}"/>')

    def bar(left, top, width, key):
        svg.append(f'<rect x="{left}" y="{top}" width="{width}" height="1" fill="{colours[key]}"/>')
        image.paste(colours[key], [int(v * cell) for v in (left, top, left + width, top + 1)])

    for top in lines:
        bar(0, top, 18, "line")
    for dy, row in enumerate(rows):
        dx = 0
        while dx < len(row):
            end = dx
            while end < len(row) and row[end] == row[dx]:
                end += 1
            if row[dx] != ".":
                bar(x + dx, y + dy, end - dx, row[dx])
            dx = end
    (OUT / f"{name}.svg").write_text("".join(svg) + "</svg>\n")
    image.save(OUT / f"{name}.png", optimize=True)


def write_gif(name, frames, scale, ms):
    colours = sorted({c for f in frames for _, c in f.getcolors()})
    palette = Image.new("P", (1, 1))  # one palette for all frames keeps the flat colours exact
    palette.putpalette([v for c in colours for v in c] + [0] * (768 - 3 * len(colours)))
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST).quantize(palette=palette, dither=0) for f in frames]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=ms, loop=0, optimize=False, disposal=1)


def rake(colours):
    """The gardener stays in place and the sand moves under him. 8 strokes of 8 frames."""
    reach = [0, 1, 2, 3, 3, 2, 1, 0]
    step = [0, 0, 0, 0, 0, 1, 2, 3]
    hop = [0, 0, 0, 0, 0, 1, 1, 0]
    rnd = random.Random(4)
    dots = [(rnd.randrange(24), y) for y in range(16, 26) for _ in range(2)]
    frames = []
    for t in range(64):
        stroke, p = divmod(t, 8)
        moved, end = stroke * 3 + step[p], 18 + reach[p]
        c = Canvas(26, 26, colours)
        for x, y in dots:
            for repeat in range(3):
                left = x + repeat * 24 - moved % 24
                if left >= end + 5 or y > 22:
                    c.put(left, y, "line")
        for y in (18, 20, 22):
            c.art(0, y, [["line"] * end])
        if t < 36:  # the leaf falls, then lies on the sand and moves away with it
            c.art(26 - t * 21 // 36 + [0, 1, 1, 0][t // 3 % 4], 1 + t // 2, LEAF[t // 4 % 2])
        else:
            c.art(17 - moved, 19, LEAF[0])
        c.gardener(3, 5, reach[p], hop[p], t in (18, 19, 46, 47))
        frames.append(c.image)
    return frames


def walk(colours):
    """He walks from left to right and leaves raked lines. At the end the lines go away."""
    width, height, last = 168, 34, 190
    rnd = random.Random(7)
    dots = [(rnd.randrange(width), rnd.randrange(3, height)) for _ in range(110)]
    leaves = [(rnd.randrange(20, width + 60), rnd.randrange(-40, 10), rnd.randrange(3, 6)) for _ in range(6)]
    frames = []
    for t in range(last + 14):
        x, wiped = t - 20, max(0, t - last) * 13
        end = x + 15
        c = Canvas(width, height, colours)
        for dx, dy in dots:
            if not (wiped <= dx < end + 5 and dy > 22):
                c.put(dx, dy, "line")
        for y in (24, 26, 28, 30):
            c.art(wiped, y, [["line"] * (end - wiped)])
        c.art(118, 5, STONE)
        c.art(34, 8, [row[::-1] for row in STONE[1:]])
        for left, top, slow in leaves:
            c.art(left - t // 2 + t // 5 % 2, top + t // slow, LEAF[t // 6 % 2])
        c.gardener(x, 11, 0, t // 3 % 2, t % 50 < 3)
        frames.append(c.image)
    return frames[70:] + frames[:70]  # start with him in the picture


for name, colours in COLOURS.items():
    write_still(name, 26, colours, 3, 4, GARDENER, lines=(18, 20, 22))
    write_still(f"{name}-small", 20, colours, 2, 3.5, BODY)
    write_still(f"{name}-cutout", 20, colours, 0, 3, GARDENER, background=False)
for name, extra in GARDEN.items():
    write_gif(f"{name}-rake", rake(COLOURS[name] | extra), 20, 100)
    write_gif(f"{name}-walk", walk(COLOURS[name] | extra), 5, 70)
