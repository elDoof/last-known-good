"""Fittings. Mountable parts face -Y with the wall at y=0; turn them with .face(side)."""
from __future__ import annotations

import math
import random

import bpy
import numpy as np
from mathutils import Vector

from .geo import Geo, Piece, grid, ring, row
from .prims import (_outward, bezier_pts, box, circle2, curve_pts, cyl, dome, dshape2, lathe, rect2, ringcyl, slab, sweep, text,
                    tube)

LIFT = 0.0008  # how far flat decals float above their wall


# ---------------------------------------------------------------- flat print (cheap, 2 tris each)
def quad(w, h, mat="label", x=0.0, z=0.0, lift=LIFT):
    """Flat rectangle decal."""
    return poly([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)],
                mat, lift)


def poly(pts, mat="label", lift=LIFT):
    """Flat polygon decal from CCW (x, z) points."""
    co = np.array([(x, -lift, z) for x, z in pts])
    return Geo([Piece(co, (tuple(range(len(pts))),), (mat,), (False,), None, "decal")])


def disc(r, mat="black_glass", n=10, lift=LIFT):
    """Flat disc decal; dark ones read as drilled holes."""
    return poly(circle2(r, n), mat, lift)


def print_text(s, size=0.05, mat="graphite", font="sans", align="CENTER", lift=LIFT * 1.6):
    """Flat printed text, about 40 triangles a letter."""
    g = text(s, size, 0.0, mat, font, align, res=1)
    return g.at(0, -lift, 0)


def label(w, h, title=None, ink="graphite", mat="label", lines=2, bar=None, seed=0, font="sans"):
    """Sticker: base, optional coloured title bar, text, and rows of unreadable small print."""
    rng = random.Random(seed)
    out = [slab(rect2(w, h, min(w, h) * 0.08, 2), 0.0012, 0, mat=mat, back=False)]
    top = h / 2
    lift = 0.0017
    if bar:
        out.append(quad(w * 0.98, h * 0.26, bar, 0, h * 0.35, lift))
        top = h * 0.2
    if title:
        size = min(h * (0.42 if lines else 0.62), w * 1.45 / max(len(title), 1))
        out.append(print_text(title, size, ink, font, lift=lift).at(0, 0, top - size * 0.62))
        top -= size * 1.15
    step = (top + h / 2) / (lines + 0.6) if lines else 0
    for i in range(lines):
        z, x = top - step * (i + 0.6), -w * 0.42
        while x < w * 0.38:
            ww = min(rng.uniform(0.08, 0.26) * w, w * 0.42 - x)
            out.append(quad(ww, step * 0.34, ink, x + ww / 2, z, lift))
            x += ww + w * 0.03
    return Geo.join(out)


def barcode(w, h, seed=0, ink="graphite", mat="label"):
    """Printed barcode sticker."""
    rng, x, out = random.Random(seed), -w * 0.44, [quad(w, h, mat)]
    while x < w * 0.42:
        t = rng.choice((1, 1, 2, 3)) * w * 0.012
        out.append(quad(t, h * 0.76, ink, x + t / 2, 0, LIFT * 1.6))
        x += t + rng.choice((1, 2, 2)) * w * 0.014
    return Geo.join(out)


def hazard(w, h, stripe=None, colors=("orange", "graphite"), depth=0.0012):
    """Diagonal hazard stripes on a thin plate."""
    stripe = stripe or h * 0.7
    out, x, i = [slab(rect2(w, h, h * 0.06, 1), depth, 0, mat=colors[1], back=False)], -w / 2 - h, 0
    while x < w / 2:
        if i % 2 == 0:
            p = _clip([(x, -h / 2), (x + stripe, -h / 2), (x + stripe + h, h / 2), (x + h, h / 2)], w / 2 * 0.99)
            if len(p) > 2:
                out.append(poly(p, colors[0], depth + 0.001))
        x, i = x + stripe, i + 1
    return Geo.join(out)


def _clip(p, lim):
    for s in (-1, 1):
        out = []
        for i, b in enumerate(p):
            a = p[i - 1]
            ia, ib = a[0] * s <= lim, b[0] * s <= lim
            if ia != ib:
                t = (lim * s - a[0]) / (b[0] - a[0])
                out.append((lim * s, a[1] + (b[1] - a[1]) * t))
            if ib:
                out.append(b)
        p = out
    return p


# ---------------------------------------------------------------- hardware
def screw(r=0.011, mat="steel", drive="cross"):
    """Pan-head screw with a cross, slot or hex recess."""
    h = r * 0.55
    g = lathe([(r, 0), (r, h * 0.35), (r * 0.7, h), (0, h)], 10, mat, edge=(1,), sharp=70).stand("front")
    y = h + LIFT * 0.4
    if drive == "hex":
        return g + poly(circle2(r * 0.42, 6), "graphite", y)
    a = quad(r * 1.15, r * 0.26, "graphite", lift=y)
    return g + a + (a.ry(90) if drive == "cross" else Geo())


def screws(w, h, r=0.011, mat="steel", drive="cross", skip=()):
    """Four corner screws. skip lists corner indices to leave as empty holes."""
    out = []
    for i, (x, z) in enumerate(((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))):
        g = disc(r * 0.7) if i in skip else screw(r, mat, drive).ry(37 * i + 11)
        out.append(g.at(x, 0, z))
    return Geo.join(out)


def bolt(r=0.02, h=0.014, mat="dark_steel"):
    """Hex bolt with washer."""
    return (cyl(r * 1.45, h * 0.25, 0.001, 14, mat) + cyl(r, h, r * 0.12, 6, mat).at(0, 0, h * 0.2)).stand("front")


def led(r=0.012, mat="led_red", bezel="graphite"):
    """Domed indicator lamp in a collar."""
    g = dome(r, r * 1.1, 10, 3, mat, base=False).at(0, 0, r * 0.4)
    return (g + ringcyl(r * 1.35, r * 0.95, r * 0.6, r * 0.12, 12, bezel, True)).stand("front")


def lens(r=0.08, depth=None, rim="graphite", glass="black_glass", ring_mat="steel", pupil=None):
    """Camera lens: stepped barrel, inner rings and curved glass. pupil adds a lit iris."""
    d = depth or r * 0.7
    g = lathe([(r * 1.12, 0), (r * 1.12, d * 0.45), (r * 1.06, d * 0.5), (r, d * 0.52), (r, d * 0.95), (r * 0.95, d),
               (r * 0.84, d), (r * 0.8, d * 0.8), (r * 0.7, d * 0.62)], 28, [rim] * 3 + [ring_mat] + [rim] * 4,
              edge=(1, 5))
    g += dome(r * 0.76, r * 0.3, 24, 4, glass, base=False).at(0, 0, d * 0.62)
    if pupil:
        g += dome(r * 0.3, r * 0.1, 14, 2, pupil, base=False).at(0, 0, d * 0.62 + r * 0.25)
    knurl = box(r * 0.05, r * 0.05, d * 0.3, 0, 1, rim).at(r * 1.13, 0, d * 0.23)
    return (g + ring(knurl, 24)).stand("front")


def vents(w, h, n=6, mat="putty", hole="black_glass", vertical=False, frame=True, depth=0.008):
    """Louvred vent: dark recess, slats, moulded frame."""
    if vertical:
        return vents(h, w, n, mat, hole, False, frame, depth).ry(90)
    pitch = h / n
    slat = box(w * 0.98, depth * 1.6, pitch * 0.42, pitch * 0.09, 1, mat).rot(x=28).at(0, -depth * 0.35, 0)
    out = [quad(w, h, hole), row(slat, n, (0, 0, pitch))]
    if frame:
        b = max(pitch * 0.45, 0.006)
        out.append(slab(rect2(w + 2 * b, h + 2 * b, b, 2), depth, depth * 0.4, [rect2(w, h, b * 0.4, 1)], 1, mat,
                        back=False))
    return Geo.join(out)


def slots(w, h, n=8, mat="black_glass", slant=0.0):
    """Flat dark cooling slots, two triangles each plus rounded ends. The cheap vent."""
    pitch = w / n
    s = poly(rect2(pitch * 0.45, h, pitch * 0.22, 2), mat).ry(slant)
    return row(s, n, (pitch, 0, 0))


def grille(r=0.1, holes=5, mat="putty", hole="black_glass", dome_h=0.012):
    """Round speaker grille with a hex pattern of holes on a shallow raised disc."""
    g = lathe([(r, 0), (r, dome_h * 0.6), (r * 0.94, dome_h), (0, dome_h)], 28, mat, edge=(1,)).stand("front")
    pitch = r * 0.88 / holes
    dots = []
    for i in range(-holes, holes + 1):
        for j in range(-holes, holes + 1):
            x, z = (i + (j % 2) * 0.5) * pitch, j * pitch * 0.866
            if math.hypot(x, z) < r * 0.86:
                dots.append(disc(pitch * 0.32, hole, 6, dome_h + LIFT).at(x, 0, z))
    return g + Geo.join(dots)


def knob(r=0.03, h=0.03, mat="graphite", mark="paper"):
    """Ribbed rotary knob with a pointer line."""
    g = lathe([(r * 1.1, 0), (r, h * 0.15), (r * 0.92, h * 0.88), (r * 0.8, h), (0, h)], 20, mat, edge=(2,))
    ribs = ring(box(r * 0.1, r * 0.12, h * 0.7, 0, 1, mat).at(r * 0.96, 0, h * 0.5), 14)
    return (g + ribs).stand("front") + quad(r * 0.12, r * 0.6, mark, 0, r * 0.4, h + LIFT)


def button(w=0.05, h=0.03, d=0.012, mat="putty_dark", r=0.005):
    """Push button in a dark surround."""
    return poly(rect2(w * 1.14, h + w * 0.14, r * 1.4, 2), "black_glass") + slab(rect2(w, h, r, 2), d, r * 0.6, mat=mat,
                                                                              back=False)


def rocker(w=0.04, h=0.07, on=True, mat="graphite"):
    """Rocker mains switch, tilted on or off."""
    base = slab(rect2(w * 1.3, h * 1.2, w * 0.12, 2), 0.006, 0.002, mat=mat, back=False)
    lever = box(w, 0.02, h, 0.004, 2, "oxblood").rx(9 if on else -9).at(0, -0.008, 0)
    return base + lever


def handle(w=0.2, h=0.05, r=0.009, mat="dark_steel"):
    """Bent carry handle standing off the wall by h."""
    return tube([(-w / 2, 0, 0), (-w / 2, -h * 0.7, 0), (-w * 0.38, -h, 0), (w * 0.38, -h, 0), (w / 2, -h * 0.7, 0),
                 (w / 2, 0, 0)], r, 8, mat, 4)


def tape_strip(w, h, mat="cloth_dark", seed=0):
    """Gaffer-tape patch with torn ends."""
    rng = random.Random(seed)
    n = 5
    l = [(-w / 2 + rng.uniform(-1, 1) * w * 0.03, h / 2 - h * i / n) for i in range(n + 1)]
    r = [(w / 2 + rng.uniform(-1, 1) * w * 0.03, -h / 2 + h * i / n) for i in range(n + 1)]
    return slab(l + r, 0.0025, 0.001, seg=1, mat=mat, back=False)


SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
        "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "", "E": "afged", "r": "eg", "o": "gcde", "A": "abcefg",
        "F": "afge", "P": "abfge", "L": "fed", "H": "fbceg", "n": "ceg", "b": "fgedc", "d": "bgedc", "C": "afed",
        "U": "bcdef", "t": "fged", "Y": "fbgcd"}


def sevenseg(chars="8", h=0.12, lit="led_red", off="graphite", case="black_glass", pad=0.18):
    """Seven-segment display block. chars may hold digits and a few letters (see SEGS)."""
    w, t = h * 0.56, h * 0.13
    pitch, out = h * 0.78, []
    total = pitch * len(chars) + h * pad
    out.append(slab(rect2(total, h * (1 + pad * 2), h * 0.05, 2), h * 0.22, h * 0.03, mat=case, back=False))
    pos = {"a": (0, 1, 0), "g": (0, 0, 0), "d": (0, -1, 0), "f": (-1, .5, 1), "b": (1, .5, 1), "e": (-1, -.5, 1),
           "c": (1, -.5, 1)}
    for i, ch in enumerate(chars):
        cx = (i - (len(chars) - 1) / 2) * pitch
        for s, (x, z, vert) in pos.items():
            ln = (h / 2 if vert else w) - t * 1.15
            p = [(-ln / 2, 0), (-ln / 2 + t / 2, -t / 2), (ln / 2 - t / 2, -t / 2), (ln / 2, 0),
                 (ln / 2 - t / 2, t / 2), (-ln / 2 + t / 2, t / 2)]
            on = s in SEGS.get(ch, "g")
            g = poly(p, lit if on else off, h * 0.22 + (0.0025 if on else 0.0015))
            out.append((g.ry(90) if vert else g).at(cx + x * w / 2, 0, z * h / 2))
    return Geo.join(out)


# ---------------------------------------------------------------- connectors
def dsub(pins=9, scale=1.0, male=True, shell="steel", body="graphite"):
    """D-sub connector: flange, shell, rows of pins, jack screws."""
    w, h = (0.045 + pins * 0.0058) * scale, 0.05 * scale
    fl = slab(rect2(w * 1.5, h * 1.25, h * 0.15, 2), 0.006 * scale, 0.0015, mat=shell, back=False)
    outer, inner = dshape2(w, h, h * 0.18), dshape2(w * 0.93, h * 0.84, h * 0.15)
    g = slab(outer, 0.03 * scale, 0.002, [inner], 1, shell, back=False)
    g += slab(inner, (0.012 if male else 0.026) * scale, 0, mat=body, back=False)
    top, r = (pins + 1) // 2, h * 0.055
    for n, z in ((top, h * 0.17), (pins // 2, -h * 0.17)):
        pin = box(r * 1.7, 0.026 * scale, r * 1.7, 0, 1, "gold_pin").at(0, -0.013 * scale, 0) if male else disc(r * 1.3, "black_glass", 5, 0.028 * scale)
        g += row(pin, n, (w * 0.82 / top, 0, 0)).at(0, 0, z)
    g += row(bolt(h * 0.13, 0.018 * scale, shell), 2, (w * 1.3, 0, 0))
    return fl + g


def usb(scale=1.0, tongue="bone"):
    """USB-style plug: folded steel shell with tongue and contacts, sticking out of the wall."""
    w, h = 0.12 * scale, 0.045 * scale
    g = slab(rect2(w, h, h * 0.08, 2), 0.12 * scale, 0.002, [rect2(w * .9, h * .78, h * .04, 1)], 1, "steel", back=False)
    g += box(w * 0.86, 0.1 * scale, h * 0.3, 0.001, 1, tongue).at(0, -0.055 * scale, h * 0.16)
    g += row(box(w * 0.1, 0.07 * scale, h * 0.05, 0, 1, "gold_pin"), 4, (w * 0.2, 0, 0)).at(0, -0.06 * scale, 0)
    return g + row(quad(w * .16, h * .4, "black_glass").face("top").at(0, -.085 * scale, h * .5), 2, (w * .42, 0, 0))


def usb_port(scale=1.0):
    """Matching socket for usb()."""
    w, h = 0.13 * scale, 0.055 * scale
    return (slab(rect2(w, h, h * 0.1, 2), 0.008 * scale, 0.002, [rect2(w * .88, h * .74, h * .05, 1)], 1, "steel", False)
            + quad(w * .88, h * .74, "black_glass") + box(w * .75, .008, h * .2, .001, 1, "bone").at(0, -.004, h * .1))


def rj45(scale=1.0, mat="graphite"):
    """Network socket with two link lamps."""
    w, h = 0.11 * scale, 0.1 * scale
    hole = [(-w * .36, -h * .36), (w * .36, -h * .36), (w * .36, h * .2), (w * .2, h * .2), (w * .2, h * .36),
            (-w * .2, h * .36), (-w * .2, h * .2), (-w * .36, h * .2)]
    g = slab(rect2(w, h, h * .06, 1), .03 * scale, .003, [hole], 1, mat, False) + poly(hole, "black_glass")
    g += row(box(w * .03, .02 * scale, h * .25, 0, 1, "gold_pin").at(0, -.012 * scale, -h * .2), 8, (w * .075, 0, 0))
    return g + quad(w * .16, h * .1, "led_green", -w * .36, h * .4, .0312 * scale) + quad(
        w * .16, h * .1, "led_amber", w * .36, h * .4, .0312 * scale)


def din(pins=5, r=0.035):
    """Round DIN socket."""
    g = ringcyl(r, r * 0.84, 0.014, 0.002, 22, "steel", True).stand("front") + disc(r * 0.84, "graphite", 20, 0.003)
    for i in range(pins):
        a = math.radians(200 + 140 * i / max(pins - 1, 1))
        g += disc(r * 0.09, "black_glass", 6, 0.0045).at(r * 0.5 * math.cos(a), 0, r * 0.5 * math.sin(a))
    return g


def jack(r=0.018, mat="teal"):
    """Audio jack socket with a coloured collar."""
    return ringcyl(r, r * 0.55, 0.01, 0.002, 12, mat, True).stand("front") + disc(r * 0.55, "black_glass", 12)


def mains_inlet(w=0.12, h=0.1):
    """IEC-style power inlet."""
    out = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h * .28), (w * .34, h / 2), (-w * .34, h / 2), (-w / 2, h * .28)]
    inn = [(x * 0.8, z * 0.78) for x, z in out]
    g = slab(out, 0.012, 0.003, [inn], 1, "graphite", False) + poly(inn, "black_glass")
    return g + Geo.join(box(.008, .02, .026, .001, 1, "brass").at(x, -.01, z) for x, z in ((-w * .2, 0), (w * .2, 0), (0, h * .16)))


# ---------------------------------------------------------------- cables
def sag_pts(a, b, sag=0.1, n=10):
    """Hanging-cable points between a and b."""
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in (i / n for i in range(n + 1))]


def cable(a, b, r=0.01, sag=0.1, a_dir=None, b_dir=None, mat="rubber", seg=7, n=12):
    """Cable from a to b: hanging, or leaving each end along a_dir / b_dir."""
    pts = bezier_pts(a, b, a_dir or (0, 0, 0), b_dir or (0, 0, 0), n) if a_dir or b_dir else sag_pts(a, b, sag, n)
    return tube(pts, r, seg, mat, sub=0)


def bundle(a, b, mats=("oxblood", "graphite", "yellowed"), r=0.007, spread=0.02, sag=0.08, a_dir=None, b_dir=None,
           seed=0):
    """Loose bundle of coloured wires."""
    rng, out = random.Random(seed), []
    for m in mats:
        o = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * spread
        k = rng.uniform(0.7, 1.4)
        ad = Vector(a_dir) * k + o if a_dir else None
        bd = Vector(b_dir) * k - o if b_dir else None
        out.append(cable(Vector(a) + o * .5, Vector(b) + o * .5, r, sag * k, ad, bd, m, 6, 10))
    return Geo.join(out)


def ribbon(pts, w=0.12, wires=10, up=(0, 0, 1), mat="ribbon", stripe="oxblood", sub=6, t=0.004, twist=0.0):
    """Flat ribbon cable through points, ridged per conductor, first wire striped."""
    prof, mats, p = [], [], w / wires
    for i in range(wires):
        x = -w / 2 + p * i
        prof += [(x + p * 0.12, t / 2), (x + p * 0.88, t / 2)]
    prof = list(reversed(prof)) + [(-w / 2, 0), (-w / 2 + p * .12, -t / 2), (w / 2 - p * .12, -t / 2), (w / 2, 0)]
    m = len(prof)
    for k in range(m):
        mx = (prof[k][0] + prof[(k + 1) % m][0]) / 2
        mats.append(stripe if stripe and mx < -w / 2 + p else mat)
    path = curve_pts(pts, sub) if sub else pts
    g = sweep(prof, path, mat, up=up, twist=twist, src="ribbon", sharp=40).pieces[0]
    n = len(path) - 1
    fm = tuple(mats[k] for _ in range(n) for k in range(m)) + (mat, mat)
    return Geo([Piece(g.co, g.faces, fm, g.edge, None, "ribbon", "", 40)])


def paper_strip(pts, w=0.3, mat="paper", ink="graphite", rows=2, holes=True, up=(0, 0, 1), sub=5, seed=0, t=0.003):
    """Sheet of paper through points with printed rows on its upper side and tractor-feed holes.

    up is the side that carries print at the first point."""
    rng, path = random.Random(seed), curve_pts(pts, sub) if sub else [Vector(p) for p in pts]
    side = (path[1] - path[0]).cross(Vector(up)).normalized()  # one across-vector keeps the sheet untwisted
    out, a, co, faces, n = [], None, [], [], len(path)
    for i, p in enumerate(path):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        s = (side - d * side.dot(d)).normalized()
        nm = s.cross(d)
        co += [tuple(p - s * w / 2 + nm * t), tuple(p + s * w / 2 + nm * t), tuple(p + s * w / 2), tuple(p - s * w / 2)]
        if i and rows:
            out += _printed_rows(rng, (a[0], p), (a[1], s), (a[2], nm), w, rows, ink, holes, t)
        a = (p, s, nm)
    for i in range(n - 1):
        b = i * 4
        faces += [(b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j) for j in range(4)]
    faces += [(3, 2, 1, 0), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    m = len(faces)
    return Geo([_outward(Piece(np.array(co), tuple(faces), (mat,) * m, (False,) * m, None, "paper"))]) + Geo.join(out)


def _printed_rows(rng, p, s, nm, w, rows, ink, holes, t):
    """Print between two neighbouring path points."""
    out = []

    def patch(u0, u1, f0, f1, m):
        co = np.array([tuple(p[0].lerp(p[1], f) + s[0].lerp(s[1], f) * u + nm[0].lerp(nm[1], f) * (t + LIFT))
                       for u, f in ((u0, f0), (u1, f0), (u1, f1), (u0, f1))])
        nrm = np.cross(co[1] - co[0], co[2] - co[0])
        f = (0, 1, 2, 3) if np.dot(nrm, np.array(nm[0])) > 0 else (3, 2, 1, 0)
        out.append(Geo([Piece(co, (f,), (m,), (False,), None, "decal")]))
    for r in range(rows):
        f0, u = (r + .3) / rows, -w * .38
        while u < w * .3 and rng.random() < .93:
            e = min(u + rng.uniform(.06, .3) * w, w * .38)
            patch(u, e, f0, f0 + .36 / rows, ink)
            u = e + w * .035
    if holes:
        for x in (-w * .46, w * .46):
            patch(x - w * .014, x + w * .014, .4, .62, "graphite")
    return out


def idc(w=0.13, h=0.035, d=0.05, mat="graphite"):
    """Ribbon-cable header connector, cable entering from +Z, mating face at z=0."""
    g = box(w, h, d, 0.004, 2, mat).at(0, 0, d / 2) + box(w * 1.04, h * .7, d * .3, .003, 1, mat).at(0, 0, d * .95)
    g += box(w * .2, h * .3, d * .5, .002, 1, mat).at(0, -h * .55, d * .4)
    holes = grid(disc(w * .018, "black_glass", 5), 9, 2, (w * .1, 0, 0), (0, 0, h * .4))
    return g + holes.face("bottom")


def plug(r=0.03, l=0.09, mat="graphite", tip="gold_pin", pins=0):
    """Cable plug standing on its mating face: tip down at z=0, strain relief at the top."""
    g = lathe([(r * .8, l * .25), (r, l * .3), (r, l * .7), (r * .7, l * .8), (r * .4, l * .82), (r * .36, l * 1.15),
               (0, l * 1.15)], 16, mat, edge=(0, 2))
    g += ring(box(r * .9, r * .1, l * .035, 0, 1, mat).at(0, 0, 0), 1).at(0, 0, l * .95)
    if pins:
        return g + ring(cyl(r * .1, l * .27, .001, 6, tip).at(r * .45, 0, 0), pins)
    return g + lathe([(0, 0), (r * .22, l * .06), (r * .22, l * .27)], 10, tip)


def clamp(l=0.22, mat="orange", metal="copper", open_deg=16.0):
    """Jump-lead clamp standing on its handles: cable end at z=0, jaws at the top."""
    grip = slab([(l * .02, 0), (l * .14, l * .02), (l * .17, l * .4), (l * .1, l * .56), (l * .02, l * .5)], l * .16, l * .03, mat=mat).at(0, l * .08, 0)
    jaw = slab([(l * .02, l * .5), (l * .13, l * .56), (l * .15, l * .8), (l * .04, l), (l * .015, l * .97), (l * .07, l * .74)], l * .1, l * .012, mat=metal).at(0, l * .05, 0)
    nibs = Geo.join(box(l * .035, l * .09, l * .025, 0, 1, metal).at(l * .045, 0, l * z) for z in (.8, .86, .92))
    half = (grip + jaw + nibs).ry(open_deg / 2)
    return half.both() + cyl(l * .06, l * .2, l * .01, 12, "steel").stand("front").at(0, l * .1, l * .52)


def gauge(r=0.1, lo=-130, hi=130, red_from=0.72, title="", rim="steel", dial="paper", ticks=11, needle=None):
    """Round dial with printed scale and danger zone. Use dial_needle() for a separate animated needle;
    needle 0-1 bakes one in."""
    d = r * .22
    g = ringcyl(r * 1.1, r * .94, d, r * .05, 28, rim, True).stand("front") + disc(r * .95, dial, 28, d * .35)
    at = lambda f: math.radians(90 - (lo + (hi - lo) * f))  # noqa: E731
    n = 8
    a = [at(red_from + (1 - red_from) * i / n) for i in range(n + 1)]
    out, inn = [(r * .86 * math.cos(t), r * .86 * math.sin(t)) for t in a], [(r * .68 * math.cos(t), r * .68 * math.sin(t)) for t in a]
    g += Geo.join(poly([out[i + 1], inn[i + 1], inn[i], out[i]][::-1], "orange", d * .35 + LIFT) for i in range(n))
    for i in range(ticks):
        t, big = at(i / (ticks - 1)), i % 2 == 0
        g += quad(r * (.045 if big else .025), r * (.2 if big else .12), "graphite", 0, r * .76, d * .35 + LIFT * 1.5).ry(-math.degrees(t) + 90)
    if title:
        g += print_text(title, r * .26).at(0, -d * .35, -r * .5)
    return g + (dial_needle(r, lo, hi, needle) if needle is not None else Geo())


def dial_needle(r=0.1, lo=-130, hi=130, value=0.9, mat="oxblood"):
    """Needle for gauge(); origin at the dial centre, turns about Y."""
    d = r * .22
    n = slab([(-r * .035, -r * .2), (r * .035, -r * .2), (r * .012, r * .8), (-r * .012, r * .8)], r * .03, r * .008, mat=mat)
    return n.at(0, -d * .5, 0).ry(lo + (hi - lo) * value) + cyl(r * .1, d * .5, r * .02, 14, "graphite").stand("front").at(0, -d * .35, 0)


def antenna(h=0.4, r=0.008, sections=3, mat="steel", tip="oxblood", base="graphite"):
    """Telescopic antenna standing on a swivel base."""
    g = cyl(r * 2.6, r * 3, r * .5, 14, base) + cyl(r * 1.7, r * 4, r * .4, 10, base).at(0, 0, r * 2.4)
    z, step = r * 5, (h - r * 8) / sections
    for i in range(sections):
        g += cyl(r * (1 - .25 * i), step + r, r * .2, 8, mat).at(0, 0, z)
        z += step
    return g + cyl(r * 1.5, r * 3, r * .8, 10, tip).at(0, 0, z)


def spring(r=0.03, h=0.12, turns=6, wire=0.005, mat="steel", seg=10):
    """Coil spring standing on z=0."""
    n = turns * seg
    pts = [(r * math.cos(math.tau * i / seg), r * math.sin(math.tau * i / seg), wire + (h - 2 * wire) * i / n)
           for i in range(n + 1)]
    return tube(pts, wire, 5, mat, sub=0)


def pipe(pts, r=0.03, mat="copper", flanges=True, sub=5, seg=12):
    """Pipe through points with a bolted flange at both ends."""
    g = tube(pts, r, seg, mat, sub)
    if not flanges:
        return g
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        d = Vector(q) - Vector(p)
        g += (cyl(r * 1.6, r * .5, r * .1, 16, "brass") + ring(cyl(r * .2, r * .7, .001, 6, "dark_steel").at(r * 1.3, 0, 0), 4)
              ).aim(d).at(*p)
    return g
