"""Drawing kit for the LKG pictogram family.

An icon is a list of shapes. A shape is a plain dict built by the helpers below and never changed
afterwards. `svg()` prints the list as an SVG that uses only path, rect and circle, so every Godot
version can read it. Shapes with `halo=True` also get a paper die-cut edge, which keeps dark ink
visible on dark backgrounds, like a sticker cut from a sheet.
"""
from math import cos, pi, sin

INK, PAPER, PUTTY, PUTTY_LIGHT, PUTTY_DARK = "#1B1A17", "#F2EAD6", "#D8CDB4", "#EFE7D2", "#A69B82"
YELLOWED, GRAPHITE, SOLDER, COPPER, BRASS = "#C9A961", "#2F3033", "#1F5B46", "#B8693D", "#B08D4A"
ORANGE, OXBLOOD, TEAL, AMBER, GREEN = "#E8632B", "#7A2A23", "#4F7F8C", "#FFB347", "#A7D98A"
FROST, LAVENDER, MAGENTA = "#C7D6D8", "#9A90B5", "#C2406F"

HALO = 3.0


def num(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def shape(tag, attrs, fill, stroke, w, halo, turn):
    return {"tag": tag, "attrs": attrs, "fill": fill, "stroke": stroke, "w": w, "halo": halo, "turn": turn}


def path(d, fill=INK, stroke=None, w=0, halo=True, turn=None):
    return shape("path", f'd="{d}"', fill, stroke, w, halo, turn)


def line(d, w=5, color=INK, halo=True, turn=None):
    return path(d, None, color, w, halo, turn)


def poly(points, fill=INK, soft=2.5, stroke=None, halo=True, turn=None):
    """Filled polygon. `soft` rounds the corners by stroking in the same colour."""
    d = "M" + " L".join(f"{num(x)} {num(y)}" for x, y in points) + " Z"
    return path(d, fill, stroke or fill, soft, halo, turn)


def rect(x0, y0, x1, y1, r=2, fill=INK, stroke=None, w=0, halo=True, turn=None):
    attrs = f'x="{num(x0)}" y="{num(y0)}" width="{num(x1 - x0)}" height="{num(y1 - y0)}" rx="{num(r)}"'
    return shape("rect", attrs, fill, stroke, w, halo, turn)


def dot(cx, cy, r, fill=INK, stroke=None, w=0, halo=True, turn=None):
    return shape("circle", f'cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}"', fill, stroke, w, halo, turn)


def polar(cx, cy, r, degrees):
    a = degrees * pi / 180
    return cx + r * cos(a), cy + r * sin(a)


def arc(cx, cy, r, a0, a1, w=5, color=INK, halo=True):
    """Open arc. Angles in degrees, clockwise on screen, 0 = right."""
    x0, y0 = polar(cx, cy, r, a0)
    x1, y1 = polar(cx, cy, r, a1)
    big = 1 if abs(a1 - a0) > 180 else 0
    return line(f"M{num(x0)} {num(y0)} A{r} {r} 0 {big} 1 {num(x1)} {num(y1)}", w, color, halo)


def star(cx, cy, outer, inner, n, start=-90):
    step = 180 / n
    return [polar(cx, cy, inner if i % 2 else outer, start + step * i) for i in range(2 * n)]


def gear(cx, cy, outer, inner, teeth):
    pitch = 360 / teeth
    corners = ((-0.30, inner), (-0.20, outer), (0.20, outer), (0.30, inner))
    return [polar(cx, cy, r, pitch * (i + k)) for i in range(teeth) for k, r in corners]


def arrow(x0, y0, x1, y1, w=8, head=11, color=INK, halo=True, edge=None):
    """Fat arrow with its tip at (x1, y1). `edge` draws a contrasting rim below it."""
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    bx, by = x1 - ux * head * 1.15, y1 - uy * head * 1.15
    half = w / 2
    pts = [(x0 - uy * half, y0 + ux * half), (bx - uy * half, by + ux * half),
           (bx - uy * head, by + ux * head), (x1, y1), (bx + uy * head, by - ux * head),
           (bx + uy * half, by - ux * half), (x0 + uy * half, y0 - ux * half)]
    rim = [poly(pts, edge, 8, halo=False)] if edge else []
    return rim + [poly(pts, color, 2, halo=halo)]


def moved(shapes, transform):
    """Applies an SVG transform to a group of shapes."""
    return [{**s, "turn": f"{transform} {s['turn']}" if s["turn"] else transform} for s in shapes]


def unhalo(shapes):
    return [{**s, "halo": False} for s in shapes]


# --- status plates: buffs are round-cornered light keys, debuffs are cut-cornered dark labels ---

def buff_plate():
    return [rect(3, 3, 61, 61, 19, INK, halo=False), rect(7, 7, 57, 57, 15, PAPER, halo=False)]


def debuff_plate():
    outer = "M18 2 H46 L62 18 V46 L46 62 H18 L2 46 V18 Z"
    inner = "M19.2 5 H44.8 L59 19.2 V44.8 L44.8 59 H19.2 L5 44.8 V19.2 Z"
    return [path(outer, PAPER, halo=False), path(inner, INK, halo=False)]


def buff(*shapes):
    return buff_plate() + unhalo(shapes)


def debuff(*shapes):
    return debuff_plate() + unhalo(shapes)


# --- output ---

def tag_of(s, fill, stroke, w):
    parts = [s["tag"], s["attrs"], f'fill="{fill or "none"}"']
    if stroke and w:
        parts.append(f'stroke="{stroke}" stroke-width="{num(w)}" stroke-linejoin="round" stroke-linecap="round"')
    if s["turn"]:
        parts.append(f'transform="{s["turn"]}"')
    return "<" + " ".join(parts) + "/>"


def svg(shapes, size=64, halo=HALO):
    rows = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">']
    if halo:
        rows += [tag_of(s, PAPER if s["fill"] else None, PAPER, (s["w"] if s["stroke"] else 0) + 2 * halo)
                 for s in shapes if s["halo"]]
    rows += [tag_of(s, s["fill"], s["stroke"], s["w"]) for s in shapes]
    return "\n".join(rows + ["</svg>", ""])
