"""Desktop program icons: hand-plotted 48x48 pixel art, written as crisp 96x96 SVG outlines.

Objects are drawn in the oblique projection of late-90s desktop icons: a flat front, a lit top and
a dark right side. `Canvas` is a thin wrapper around an aliased Pillow image.
"""
from math import cos, pi, sin

from PIL import Image, ImageDraw

from kit import (AMBER, BRASS, COPPER, FROST, GRAPHITE, GREEN, INK, ORANGE, OXBLOOD, PAPER, PUTTY,
                 PUTTY_DARK, PUTTY_LIGHT, SOLDER, TEAL, YELLOWED)

GRID, UNIT = 48, 2
WHITE, WALNUT = "#FBF6E8", "#8C5230"
FONT = {
    "Y": ("101", "101", "010", "010", "010"), "/": ("001", "001", "010", "100", "100"),
    "N": ("1001", "1101", "1011", "1001", "1001"), "[": ("11", "10", "10", "10", "11"),
    "]": ("11", "01", "01", "01", "11"), "?": ("01110", "11011", "00011", "00110", "01100", "00000", "01100"),
    "2": ("1110", "0011", "0110", "1100", "1111"), "4": ("0011", "0101", "1001", "1111", "0001"),
}


class Canvas:
    def __init__(self):
        self.image = Image.new("RGBA", (GRID, GRID), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.image)
        self.d.fontmode = "1"

    def box(self, x0, y0, x1, y1, fill, edge=None):
        self.d.rectangle((x0, y0, x1, y1), fill=fill, outline=edge)

    def poly(self, points, fill, edge=INK):
        self.d.polygon(points, fill=fill, outline=edge)

    def line(self, points, fill=INK, w=1):
        self.d.line(points, fill=fill, width=w)

    def oval(self, x0, y0, x1, y1, fill, edge=INK):
        self.d.ellipse((x0, y0, x1, y1), fill=fill, outline=edge)

    def solid(self, x0, y0, x1, y1, depth, front=PUTTY, top=PUTTY_LIGHT, side=PUTTY_DARK):
        """Oblique box: front rectangle, with depth going up and to the right."""
        self.poly([(x0, y0), (x0 + depth, y0 - depth), (x1 + depth, y0 - depth), (x1, y0)], top)
        self.poly([(x1, y0), (x1 + depth, y0 - depth), (x1 + depth, y1 - depth), (x1, y1)], side)
        self.box(x0, y0, x1, y1, front, INK)
        self.line([(x0 + 1, y1 - 1), (x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], top)

    def text(self, x, y, text, fill, scale=1):
        for ch in text:
            for r, row in enumerate(FONT[ch]):
                for c, bit in enumerate(row):
                    if bit == "1":
                        px, py = x + c * scale, y + r * scale
                        self.box(px, py, px + scale - 1, py + scale - 1, fill)
            x += (len(FONT[ch][0]) + 1) * scale


def computer(c):
    c.solid(2, 37, 38, 45, 7)
    c.box(22, 40, 35, 42, GRAPHITE, INK)
    c.box(6, 40, 8, 42, ORANGE)
    c.box(14, 32, 30, 36, PUTTY_DARK, INK)
    c.solid(4, 8, 36, 32, 7)
    c.box(7, 11, 33, 27, PUTTY_DARK, INK)
    c.box(9, 13, 31, 25, INK)


def run(c):
    computer(c)
    c.text(10, 17, "[Y/N]", AMBER)
    c.box(30, 29, 32, 30, ORANGE)


def resume(c):
    c.poly([(4, 4), (34, 4), (39, 9), (39, 40), (4, 40)], TEAL)
    c.line([(5, 39), (5, 5), (33, 5)], FROST)
    c.box(11, 4, 30, 16, FROST, INK)
    c.box(23, 6, 27, 14, GRAPHITE)
    c.box(8, 21, 35, 40, PAPER, INK)
    for y in (25, 29, 33):
        c.line([(11, y), (24, y)], PUTTY_DARK)
    c.poly([(23, 19), (45, 32), (23, 46)], ORANGE)
    c.line([(24, 21), (24, 43)], AMBER)
    c.line([(25, 22), (41, 31)], AMBER)


def daily(c):
    c.solid(4, 9, 37, 43, 6, PAPER, PUTTY_LIGHT, PUTTY_DARK)
    c.box(4, 9, 37, 17, OXBLOOD, INK)
    c.line([(5, 10), (36, 10)], ORANGE)
    for x in (10, 20, 30):
        c.box(x, 5, x + 2, 13, FROST, INK)
    for r in range(3):
        for col in range(5):
            chosen = (r, col) == (1, 3)
            x, y = 8 + col * 6, 21 + r * 7
            if chosen:
                c.box(x - 2, y - 2, x + 4, y + 5, ORANGE, INK)
            c.box(x, y, x + 2, y + 3, PAPER if chosen else PUTTY_DARK)
    c.poly([(30, 43), (37, 36), (37, 43)], PUTTY)


def collection(c):
    c.poly([(4, 25), (12, 17), (44, 17), (36, 25)], INK)
    for x, y, ink in ((14, 3, TEAL), (11, 7, SOLDER), (8, 11, OXBLOOD)):
        c.box(x, y + 3, x + 27, y + 20, PAPER, INK)
        c.box(x + 2 + (14 - x) * 3, y, x + 10 + (14 - x) * 3, y + 4, ink, INK)
        c.line([(x + 3, y + 6), (x + 23, y + 6)], ink)
    c.poly([(36, 25), (44, 17), (44, 36), (36, 44)], WALNUT)
    c.box(4, 25, 36, 44, COPPER, INK)
    c.line([(5, 43), (5, 26), (35, 26)], YELLOWED)
    c.box(13, 30, 27, 37, PAPER, BRASS)
    c.line([(16, 33), (24, 33)], INK)
    c.box(18, 40, 22, 41, BRASS)


def files(c):
    c.poly([(4, 10), (7, 7), (18, 7), (21, 10), (40, 10), (40, 40), (4, 40)], BRASS)
    c.box(9, 5, 34, 30, WHITE, INK)
    c.box(12, 8, 37, 32, PAPER, INK)
    for y in (11, 14):
        c.line([(15, y), (33, y)], PUTTY_DARK)
    c.poly([(9, 18), (46, 18), (40, 42), (3, 42)], YELLOWED)
    c.line([(10, 19), (44, 19)], PAPER)
    c.line([(10, 19), (5, 40)], PAPER)
    c.poly([(14, 24), (28, 24), (27, 30), (12, 30)], PAPER, BRASS)


def stats(c):
    c.solid(2, 39, 39, 44, 6)
    for x, y, front, top, side in ((5, 27, TEAL, FROST, "#38606B"), (16, 18, YELLOWED, PAPER, BRASS),
                                   (27, 8, ORANGE, AMBER, OXBLOOD)):
        c.solid(x, y, x + 7, 37, 4, front, top, side)


def certificates(c):
    c.box(3, 6, 44, 36, PAPER, INK)
    c.box(5, 8, 42, 34, None, BRASS)
    c.box(7, 10, 40, 32, None, YELLOWED)
    c.line([(14, 14), (33, 14)], INK, 2)
    for y, x1 in ((19, 36), (22, 34), (25, 24)):
        c.line([(11, y), (x1, y)], PUTTY_DARK)
    c.poly([(29, 33), (27, 46), (31, 43), (34, 46), (35, 34)], OXBLOOD)
    c.poly([(34, 34), (35, 46), (38, 43), (42, 46), (40, 33)], OXBLOOD)
    c.oval(26, 21, 42, 37, ORANGE)
    c.oval(29, 24, 39, 34, AMBER, OXBLOOD)
    c.line([(32, 29), (34, 31), (37, 27)], OXBLOOD)


def settings(c):
    c.solid(4, 8, 39, 43, 5)
    for x, y, cap in ((9, 26, ORANGE), (17, 16, TEAL), (25, 30, SOLDER)):
        c.box(x + 1, 13, x + 3, 38, INK)
        c.box(x - 1, y, x + 5, y + 5, cap, INK)
        c.line([(x, y + 1), (x + 4, y + 1)], PAPER)
    c.oval(31, 13, 37, 19, GRAPHITE)
    c.line([(34, 14), (34, 16)], AMBER)
    c.oval(31, 23, 37, 29, GRAPHITE)
    c.line([(35, 25), (36, 25)], AMBER)
    c.box(32, 34, 36, 37, AMBER, INK)


def bin_body(c):
    c.poly([(7, 13), (40, 13), (36, 45), (11, 45)], PUTTY)
    c.poly([(31, 13), (40, 13), (36, 45), (30, 45)], PUTTY_DARK, None)
    c.line([(40, 13), (36, 45), (11, 45), (7, 13)])
    for x0, x1 in ((13, 15), (20, 21), (27, 26), (34, 32)):
        c.line([(x0, 21), (x1, 41)], INK)
        c.line([(x0 + 1, 21), (x1 + 1, 41)], PUTTY_LIGHT)
    c.box(15, 26, 31, 35, SOLDER, INK)
    c.line([(18, 32), (18, 29), (27, 29)], GREEN)
    c.line([(25, 27), (27, 29), (25, 31)], GREEN)
    c.line([(18, 32), (24, 32)], GREEN)


def recycle(c):
    bin_body(c)
    c.oval(5, 7, 42, 18, PUTTY_LIGHT)
    c.oval(8, 9, 39, 16, GRAPHITE)


def recycle_full(c):
    bin_body(c)
    c.oval(5, 7, 42, 18, PUTTY_LIGHT)
    c.oval(8, 9, 39, 16, GRAPHITE)
    c.poly([(24, 13), (27, 1), (39, 4), (36, 15)], TEAL)
    c.poly([(29, 3), (35, 4), (34, 8), (28, 7)], FROST)
    c.poly([(9, 13), (8, 7), (13, 2), (18, 4), (24, 2), (27, 8), (25, 15), (14, 16)], PAPER)
    c.line([(13, 3), (15, 8), (12, 12)], PUTTY_DARK)
    c.line([(15, 8), (22, 6), (20, 13)], PUTTY_DARK)
    c.poly([(24, 16), (26, 11), (32, 9), (38, 13), (33, 17)], WHITE)
    c.line([(28, 12), (32, 14)], PUTTY_DARK)
    c.d.arc((5, 7, 42, 18), 15, 165, fill=INK)
    c.d.arc((5, 6, 42, 17), 20, 160, fill=PUTTY_LIGHT)


def shutdown(c):
    c.solid(6, 8, 36, 44, 5)
    for x, y in ((9, 11), (32, 11), (9, 40), (32, 40)):
        c.box(x, y, x + 1, y + 1, GRAPHITE)
    c.box(12, 13, 30, 39, INK)
    c.poly([(14, 15), (28, 15), (28, 26), (14, 26)], OXBLOOD, None)
    c.poly([(14, 26), (28, 26), (28, 37), (14, 37)], ORANGE, None)
    c.line([(14, 26), (28, 26)], AMBER)
    c.box(20, 18, 21, 23, PAPER)
    c.oval(18, 29, 24, 35, None, PAPER)


def mail(c):
    c.box(3, 10, 44, 38, PAPER, INK)
    for i, x in enumerate(range(5, 43, 5)):
        ink = OXBLOOD if i % 2 == 0 else TEAL
        for y in (11, 36):
            c.poly([(x, y), (x + 2, y), (x + 1, y + 1), (x - 1, y + 1)], ink, ink)
    c.poly([(4, 13), (43, 13), (24, 28)], WHITE)
    c.line([(4, 35), (18, 24)], PUTTY_DARK)
    c.line([(43, 35), (30, 24)], PUTTY_DARK)
    c.oval(19, 20, 28, 29, ORANGE)
    c.line([(22, 24), (24, 26), (26, 23)], PAPER)


def endless(c):
    """An extension cord that has been plugged into itself."""
    def knot(t):
        k = 1 + sin(t) ** 2
        return 23.5 + 18 * cos(t) / k, 24 + 27 * sin(t) * cos(t) / k

    def brush(t0, t1, r, ink):
        for i in range(241):
            x, y = knot(t0 + (t1 - t0) * i / 240)
            c.d.ellipse((x - r, y - r, x + r, y + r), fill=ink)

    brush(0, 2 * pi, 4, INK)
    brush(0, 2 * pi, 2.6, ORANGE)
    over = (pi / 2 - .55, pi / 2 + .55)
    brush(*over, 4, INK)
    brush(over[0] - .1, over[1] + .1, 2.6, ORANGE)
    c.box(1, 25, 11, 32, PUTTY, INK)
    c.line([(2, 31), (2, 26), (10, 26)], WHITE)
    c.box(1, 14, 11, 21, GRAPHITE, INK)
    c.line([(2, 15), (10, 15)], PUTTY_DARK)
    c.box(1, 22, 11, 24, (0, 0, 0, 0))
    for x in (3, 8):
        c.box(x, 21, x + 1, 25, BRASS)


def credits_mug(c):
    for x in (14, 21, 28):
        c.line([(x, 10), (x - 1, 8), (x + 1, 5), (x, 2)], PUTTY_DARK, 2)
    c.oval(29, 20, 44, 37, PUTTY_LIGHT)
    c.oval(33, 24, 40, 33, (0, 0, 0, 0))
    c.poly([(6, 17), (35, 17), (34, 42), (31, 45), (10, 45), (7, 42)], PUTTY_LIGHT)
    c.poly([(28, 18), (34, 18), (33, 42), (30, 44), (27, 44)], PUTTY, None)
    c.oval(6, 12, 35, 21, PAPER)
    c.oval(9, 14, 32, 19, WALNUT)
    for r, row in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for i, bit in enumerate(row):
            if bit == "1":
                c.box(12 + i * 2, 26 + r * 2, 13 + i * 2, 27 + r * 2, OXBLOOD)


def help_book(c):
    c.poly([(5, 8), (10, 3), (42, 3), (37, 8)], WHITE)
    c.poly([(37, 8), (42, 3), (42, 38), (37, 43)], PAPER)
    for i in (1, 3):
        c.line([(37 + i, 9 - i), (37 + i, 41 - i)], PUTTY_DARK)
    c.box(5, 8, 37, 43, TEAL, INK)
    c.box(6, 9, 10, 42, "#38606B")
    c.line([(11, 9), (36, 9)], FROST)
    c.box(14, 13, 34, 38, None, FROST)
    c.text(17, 16, "?", AMBER, 3)
    c.poly([(5, 43), (10, 43), (15, 43), (37, 43), (42, 38), (42, 40), (37, 45), (5, 45)], "#38606B")


DRAWINGS = {
    "app_run": run, "app_continue": resume, "app_daily": daily, "app_collection": collection, "app_files": files,
    "app_stats": stats, "app_certificates": certificates, "app_settings": settings, "app_recycle": recycle,
    "app_recycle_full": recycle_full, "app_shutdown": shutdown, "app_mail": mail, "app_endless": endless,
    "app_credits": credits_mug, "app_help": help_book,
}


def outline(cells):
    """Traces a set of pixels into closed loops, so no seams show between neighbours when scaled."""
    edges = {}
    for x, y in cells:
        for (nx, ny), a, b in (((x, y - 1), (x, y), (x + 1, y)), ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
                               ((x, y + 1), (x + 1, y + 1), (x, y + 1)), ((x - 1, y), (x, y + 1), (x, y))):
            if (nx, ny) not in cells:
                edges.setdefault(a, []).append(b)
    parts = []
    while edges:
        start = next(iter(edges))
        loop, at = [start], start
        while True:
            ends = edges[at]
            after = ends.pop()
            if not ends:
                del edges[at]
            at = after
            if at == start:
                break
            loop.append(at)
        turns = [p for i, p in enumerate(loop)
                 if (loop[i - 1][0] != loop[(i + 1) % len(loop)][0]) and (loop[i - 1][1] != loop[(i + 1) % len(loop)][1])]
        parts.append("M" + "L".join(f"{x * UNIT} {y * UNIT}" for x, y in turns) + "Z")
    return "".join(parts)


def to_svg(image):
    size = GRID * UNIT
    colors = {}
    for y in range(GRID):
        for x in range(GRID):
            r, g, b, a = image.getpixel((x, y))
            if a:
                colors.setdefault(f"#{r:02X}{g:02X}{b:02X}", set()).add((x, y))
    silhouette = set().union(*colors.values())
    layers = [(INK, silhouette)] + [(ink, cells) for ink, cells in colors.items() if ink != INK]
    rows = [f'<path d="{outline(cells)}" fill="{ink}" fill-rule="evenodd"/>' for ink, cells in layers]
    head = f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
    return "\n".join([head, *rows, "</svg>", ""])


def icons():
    out = {}
    for name, draw in DRAWINGS.items():
        canvas = Canvas()
        draw(canvas)
        out[name] = to_svg(canvas.image)
    return out
