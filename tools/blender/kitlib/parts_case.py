"""Large parts: monitors, cases, fans, media, keys."""
from __future__ import annotations

import math
import random

import numpy as np

from .geo import Geo, Piece, grid, ring, row
from .parts_fit import (LIFT, button, disc, dsub, jack, label, led, mains_inlet, poly, print_text, quad, rocker, screws,
                        slots)
from .prims import (box, circle2, cyl, inset2, lathe, loft, rect2, ringcyl, round2, slab, sphere)


# ---------------------------------------------------------------- CRT
def screen_glass(w, h, bulge=0.03, mat="screen_amber", n=10, r=0.12):
    """Curved tube face with UV 0-1, facing -Y, rim at y=0. Tagged 'screen'."""
    co, uv = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            x, z = 2 * u - 1, 2 * v - 1
            k = r * 0.55
            x2, z2 = x * math.sqrt(1 - k * z * z), z * math.sqrt(1 - k * x * x)
            y = -bulge * (1 - x * x * .9) * (1 - z * z * .9)
            co.append((x2 * w / 2, y, z2 * h / 2))
            uv.append((u, v))
    faces, fuv = [], []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            f = (a, a + 1, a + n + 2, a + n + 1)
            faces.append(f), fuv.append(tuple(uv[k] for k in f))
    m = len(faces)
    return Geo([Piece(np.array(co), tuple(faces), (mat,) * m, (False,) * m, tuple(fuv), "screen", "screen", 80)])


def crt(w=0.5, h=0.42, d=0.42, mat="putty", glass="screen_amber", bezel="putty_dark", back=0.55, controls=True,
        vent=True, bulge=0.03, chin=0.12, r=0.025):
    """Monitor, centre of the front frame at the origin, front face at y=0, tube going back to y=d.

    Use .only('screen') for the glass part and .without('screen') for the shell.
    """
    fd, m = d * .3, w * .085
    sw, sh, sz = w - 2 * m, h * (1 - chin) - 2 * m, h * chin / 2
    hole = rect2(sw, sh, w * .05, 4, 0, sz)
    front = slab(rect2(w, h, r, 3), fd, r * .55, [hole], 2, mat, back=False).at(0, fd, 0)
    inner = _funnel(sw, sh, w * .05, .024, bezel).at(0, 0, sz)
    glass_g = screen_glass(sw * .95, sh * .95, bulge, glass).at(0, .024, sz)
    o0, o1 = rect2(w * .97, h * .97, r, 3), rect2(w * back, h * back, r * 1.4, 3)
    mid = [(x * .5 + a * .5, z * .5 + b * .5) for (x, z), (a, b) in zip(o0, o1)]
    mid = [(x * 1.1, z * 1.1) for x, z in mid]
    shell = loft([(o0, 0), (mid, -(d - fd) * .55), (o1, -(d - fd) * .96), (inset2(o1, r * .5), -(d - fd))], mat, sharp=40)
    shell = _to_back(shell).at(0, fd * .98, 0)
    seam = slab(rect2(w * .985, h * .985, r, 3), .006, 0, mat="graphite", back=False).at(0, fd + .003, 0)
    g = front + inner + shell + seam + glass_g
    if vent:
        zt = h * .97 / 2 * (1 + (back - 1) * .28)
        s = slots(w * .5, (d - fd) * .32, 9).face("top").rx(-math.degrees(math.atan2(h * (1 - back) * .28, d - fd)))
        g += s.at(0, fd + (d - fd) * .3, zt + h * .012)
    if controls:
        z = -h / 2 + (h * chin + m) * .45
        g += led(w * .014, "led_green").at(w * .36, 0, z)
        g += row(button(w * .05, w * .03, .006, bezel, .003), 3, (w * .075, 0, 0)).at(w * .18, 0, z)
        g += quad(w * .16, h * .028, "graphite", -w * .3, z)
    return g


def _to_back(g: Geo) -> Geo:
    """Map a loft built along -Z so that it runs towards +Y with X and Z kept."""
    out = []
    for p in g.pieces:
        co = np.stack([p.co[:, 0], -p.co[:, 2], p.co[:, 1]], 1)
        faces = tuple(tuple(reversed(f)) for f in p.faces)
        vol = sum(float(np.dot(co[f[0]], np.cross(co[f[i]], co[f[i + 1]]))) for f in faces for i in range(1, len(f) - 1))
        out.append(Piece(co, faces if vol > 0 else p.faces, p.mats, p.edge, None, "loft", p.tag, p.sharp))
    return Geo(out)


def _funnel(w, h, r, depth, mat):
    """Sloped inner frame between a bezel opening and the glass."""
    a, b = rect2(w, h, r, 4), rect2(w * .9, h * .9, r, 4)
    n = len(a)
    co = [(x, 0, z) for x, z in a] + [(x, depth, z) for x, z in b]
    faces = tuple((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    faces = tuple(tuple(reversed(f)) for f in faces)
    return Geo([Piece(np.array(co), faces, (mat,) * n, (False,) * n, None, "funnel")])


# ---------------------------------------------------------------- fan
def fan(size=0.24, d=0.05, blades=7, frame="graphite", blade="putty_dark", hub_label="label", shroud=True, pitch=32.0,
        thick=0.0035):
    """Axial fan facing -Y, centred on the axis, back at y=0.

    Tags: 'rotor' (put it in a fan* part with add_local) and 'shroud' (static frame).
    """
    r, hub = size * .455, size * .17
    rotor = lathe([(hub, d * .1), (hub, d * .8), (hub * .9, d * .88), (0, d * .88)], 20, blade, edge=(1,)).stand("front")
    if hub_label:
        rotor += disc(hub * .72, hub_label, 18, d * .88 + LIFT) + quad(hub * .8, hub * .12, "graphite", 0, hub * .2, d * .88 + .002)
        rotor += quad(hub * .5, hub * .1, "graphite", 0, -hub * .1, d * .88 + .002)
    rotor += ring(_blade(hub * .96, r * .97, d * .62, pitch, blade, thick, 360 / blades * .86).at(0, -d * .46, 0), blades, "y")
    out = rotor.tag("rotor")
    if shroud:
        o = rect2(size, size, size * .09, 3)
        f = slab(o, d, d * .1, [circle2(r * 1.02, 32)], 1, frame)
        strut = box(r * .9, d * .12, size * .035, .002, 1, frame).at(hub * .9 + r * .42, -d * .08, 0)
        f += ring(strut, 4, "y", 25) + cyl(hub * .95, d * .12, .002, 18, frame).stand("front")
        f += Geo.join(disc(size * .022, "black_glass", 8, d + .0012).at(x * size * .43, 0, z * size * .43)
                      for x in (-1, 1) for z in (-1, 1))
        out += f.tag("shroud")
    return out


def _blade(r0, r1, chord, pitch, mat, t, span):
    """One swept, cambered, twisted blade around the Y axis, starting at angle 0."""
    nr, nc, rows = 4, 4, []
    for side in (0, 1):
        for i in range(nr + 1):
            f = i / nr
            r = r0 + (r1 - r0) * f
            tw = math.radians(pitch) * (1.25 - .5 * f)
            for j in range(nc + 1):
                c = j / nc - .5
                a = math.radians(span * c * (.72 + .38 * f) + 16 * f * f)
                camber = chord * .16 * (1 - 4 * c * c)
                y = c * chord * math.sin(tw) * 1.9 - camber + (t if side else 0)
                rows.append((r * math.cos(a), y, r * math.sin(a)))
    n = (nr + 1) * (nc + 1)
    faces = []
    for i in range(nr):
        for j in range(nc):
            a = i * (nc + 1) + j
            q = (a, a + 1, a + nc + 2, a + nc + 1)
            faces += [q, tuple(reversed([k + n for k in q]))]
    rim = [j for j in range(nc + 1)] + [i * (nc + 1) + nc for i in range(1, nr + 1)]
    rim += [nr * (nc + 1) + j for j in range(nc - 1, -1, -1)] + [i * (nc + 1) for i in range(nr - 1, 0, -1)]
    for i, a in enumerate(rim):
        b = rim[(i + 1) % len(rim)]
        faces.append((b, a, a + n, b + n))
    m = len(faces)
    return Geo([Piece(np.array(rows), tuple(faces), (mat,) * m, (False,) * m, None, "blade", "", 60)])


def fan_guard(r=0.11, rings=4, wire=0.003, mat="steel"):
    """Concentric wire finger guard, facing -Y."""
    from .prims import torus
    g = Geo.join(torus(r * (i + 1) / rings, wire, 24, 5, mat) for i in range(rings))
    spoke = cyl(wire, r, 0, 5, mat).stand("left").at(0, 0, 0)
    return (g + ring(spoke, 4, start=45)).stand("front")


# ---------------------------------------------------------------- cases
def bay_blank(w=0.36, h=0.085, mat="putty", kind="blank"):
    """Drive-bay cover. kind: blank, optical, floppy, vent."""
    g = slab(rect2(w, h, .006, 2), .012, .003, mat=mat, back=False)
    if kind == "optical":
        g += slab(rect2(w * .92, h * .3, .004, 2, 0, h * .14), .018, .002, mat=mat, back=False)
        g += led(.005, "led_green").at(-w * .38, -.012, -h * .28) + button(w * .08, h * .16, .006, "putty_dark").at(w * .38, -.012, -h * .28)
        g += quad(w * .92, .003, "black_glass", 0, h * -.025, .013) + disc(.006, "black_glass", 8, .0135).at(-w * .28, 0, -h * .28)
    elif kind == "floppy":
        g += quad(w * .66, h * .12, "black_glass", 0, h * .1, .0132) + button(w * .09, h * .2, .012, "putty_dark").at(w * .3, -.012, -h * .22)
        g += led(.005, "led_amber").at(-w * .32, -.012, -h * .25) + quad(w * .2, h * .3, "black_glass", 0, 0, .0132)
    elif kind == "vent":
        g += slots(w * .8, h * .6, 14).at(0, -.012, 0)
    return g


def tower(w=0.42, d=0.7, h=0.9, mat="putty", bays=("optical", "optical", "blank"), open_side=None, r=0.012, feet=True,
          floppy=True, power=True, vent=True, rear=True):
    """PC tower standing on z=0 (feet included), front at y=-d/2.

    open_side 'left'/'right' leaves that panel off and shows a dark steel chassis with trays.
    """
    z0 = .03 if feet else 0
    t = .018
    front = slab(rect2(w, h, .03, 3), .05, .016, mat=mat, back=False).at(0, -d / 2 + .05, z0 + h / 2)
    g = front
    if open_side is None:
        g += box(w * .97, d - .05, h * .985, r, 2, mat).at(0, .025, z0 + h / 2)
    else:
        s = 1 if open_side == "left" else -1
        cy, cd = .025, d - .05
        g += box(w * .97, cd, t, .005, 1, mat).at(0, cy, z0 + h * .985 - t / 2) + box(w * .97, cd, t, .005, 1, mat).at(0, cy, z0 + t / 2)
        g += box(t, cd, h * .97, .005, 1, mat).at(-s * (w * .485 - t / 2), cy, z0 + h / 2)
        g += box(w * .95, t, h * .95, .003, 1, "putty_dark").at(0, d / 2 - t / 2, z0 + h / 2)
        g += box(w * .93, .01, h * .93, 0, 1, "dark_steel").at(0, -d / 2 + .055, z0 + h / 2)
        g += box(.006, cd * .96, h * .93, 0, 1, "putty_dark").at(-s * (w * .485 - t - .004), cy, z0 + h / 2)
        g += box(.014, .02, h * .94, .002, 1, "steel").at(s * w * .475, -d / 2 + .062, z0 + h / 2)
        g += box(.014, .02, h * .94, .002, 1, "steel").at(s * w * .475, d / 2 - .02, z0 + h / 2)
    y, z = -d / 2, z0 + h - .035
    bw, bh = w * .84, .085
    for k in bays:
        z -= bh / 2 + .004
        g += bay_blank(bw, bh, mat, k).at(0, y, z)
        z -= bh / 2 + .004
    if floppy:
        z -= .036
        g += bay_blank(bw * .72, .055, mat, "floppy").at(-w * .08, y, z)
        z -= .04
    if power:
        g += button(.055, .055, .014, "putty_dark", .012).at(w * .27, y, z - .05)
        g += led(.007, "led_green").at(w * .14, y, z - .035) + led(.007, "led_amber").at(w * .14, y, z - .065)
    if vent:
        g += slots(w * .6, h * .1, 12).at(0, y, z0 + h * .1)
    if rear:
        g += tower_rear(w * .9, h * .94).face("back").at(0, d / 2, z0 + h / 2)
    if feet:
        f = cyl(.028, .032, .005, 14, "rubber")
        g += Geo.join(f.at(sx * w * .38, sy * d * .38, 0) for sx in (-1, 1) for sy in (-1, 1))
    return g


def tower_rear(w=0.4, h=0.85):
    """Rear panel dressing: supply vent and inlet, port cluster, expansion covers."""
    s = w * .30
    g = slab(rect2(w * .92, w * .5, .006, 1), .004, 0, mat="dark_steel", back=False).at(0, 0, h * .5 - w * .3)
    g += (disc(s * .62, "black_glass", 20, .0055) + ring(quad(s * 1.2, .006, "steel", 0, 0, .0065), 3, "y", 0, 120)).at(-w * .2, 0, h * .5 - w * .3)
    g += mains_inlet(w * .24, w * .2).at(w * .27, -.004, h * .5 - w * .24) + rocker(w * .07, w * .1).at(w * .27, -.004, h * .5 - w * .43)
    for i, m in enumerate(("teal", "lavender", "putty_dark", "graphite")):
        g += jack(w * .045, m).at(-w * .36, 0, h * .06 - i * w * .13)
    g += dsub(9, w * 1.5).ry(90).at(-w * .12, 0, h * .02) + dsub(9, w * 1.5, False, body="teal").ry(90).at(-w * .12, 0, -h * .18)
    for i in range(5):
        z = -h * .06 - i * h * .078
        g += quad(w * .5, h * .052, "black_glass", w * .2, z, .002)
        if i != 2:
            g += box(w * .48, .008, h * .044, .002, 1, "steel").at(w * .2, -.004, z) + disc(h * .008, "graphite", 6, .009).at(w * .41, 0, z)
    return g


def psu(w=0.3, d=0.28, h=0.17):
    """Power supply block standing on z=0; fan hole faces -Y."""
    g = box(w, d, h, .006, 1, "steel").at(0, 0, h / 2)
    face = disc(h * .4, "black_glass", 24) + ring(quad(h * .7, .004, "steel", 0, 0, .003), 4, "y", 0, 135) + screws(h * .74, h * .74, .008)
    return g + face.at(-w * .16, -d / 2, h / 2) + label(w * .3, h * .7, "250 W", bar="orange", lines=4).at(w * .3, -d / 2, h / 2)


# ---------------------------------------------------------------- media
def floppy(s=0.18, mat="graphite", label_mat="label", title=None, ink="oxblood", shutter=True):
    """3.5 inch disk facing -Y, centred, shutter at the bottom."""
    t = s * .038
    o = [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s * .44), (s * .44, s / 2), (-s / 2, s / 2)]
    g = slab(round2(o, s * .02, 2), t, t * .25, seg=1, mat=mat)
    g += slab(rect2(s * .74, s * .5, s * .02, 1, 0, s * .21), .0012, 0, mat=label_mat, back=False).at(0, -t, 0)
    g += quad(s * .74, s * .09, ink, 0, s * .41, t + .0026)
    if title:
        g += print_text(title, min(s * .14, s / len(title))).at(0, -t - .001, s * .25)
    else:
        g += Geo.join(quad(s * .6, s * .008, "teal", 0, z * s, t + .0026) for z in (.3, .22, .14, .06))
    if shutter:
        g += slab(rect2(s * .5, s * .32, s * .01, 1, s * .02, -s * .34), t * .3, .001, [rect2(s * .12, s * .22, 0, 1, s * .12, -s * .34)],
                  1, "steel", False).at(0, -t, 0) + quad(s * .12, s * .22, "black_glass", s * .12, -s * .34, t + .0008)
    return g + poly(rect2(s * .05, s * .05, 0, 1, -s * .44, -s * .44), "black_glass", t + LIFT)


def cd(r=0.12, mat="steel", tint="lavender", title=None):
    """Optical disc facing -Y, centred on its axis."""
    g = ringcyl(r, r * .13, r * .02, r * .006, 40, mat).stand("front")
    t = r * .02
    g += slab(circle2(r * .4, 28), .0008, 0, [circle2(r * .32, 28)], 1, tint, False).at(0, -t, 0)
    g += slab(circle2(r * .26, 24), .0008, 0, [circle2(r * .14, 24)], 1, "clear_tint", False).at(0, -t, 0)
    return g + (print_text(title, r * .22).at(0, -t, r * .62) if title else Geo())


def tape_reel(r=0.2, d=0.05, fill=0.7, mat="bone", tape="oxblood", spokes=3):
    """Open tape reel facing -Y, centred on its axis (use in a reel* part)."""
    win = [round2([(math.cos(a) * k * r, math.sin(a) * k * r) for a, k in
                   ((-.62, .36), (-.72, .86), (-.36, .9), (0, .91), (.36, .9), (.72, .86), (.62, .36))], r * .05, 2)]
    holes = [[(x * math.cos(b) - z * math.sin(b), x * math.sin(b) + z * math.cos(b)) for x, z in win[0]]
             for b in (math.tau * i / spokes for i in range(spokes))]
    fl = slab(circle2(r, 40), d * .1, d * .025, holes, 1, mat)
    g = fl + fl.at(0, -d * .9, 0) + cyl(r * fill, d * .84, .001, 36, tape).stand("front").at(0, -d * .08, 0)
    g += cyl(r * .27, d * 1.12, d * .06, 20, mat).stand("front") + disc(r * .09, "black_glass", 6, d * 1.12 + LIFT)
    return g + ring(quad(r * .05, r * .1, "black_glass", 0, r * .16, d * 1.12 + LIFT), 3, "y")


def platter(r=0.2, discs=2, gap=0.03, mat="steel", hub="dark_steel"):
    """Hard-drive platter stack standing on z=0, axis up. Mirror finish."""
    p = ringcyl(r, r * .28, r * .018, r * .005, 48, mat)
    g = Geo.join(p.at(0, 0, gap * (i + .5)) for i in range(discs))
    top = gap * (discs + .2)
    g += cyl(r * .29, top, r * .015, 28, hub) + cyl(r * .22, r * .04, r * .01, 24, mat).at(0, 0, top)
    return g + ring(disc(r * .025, "graphite", 6).face("top").at(r * .15, 0, top + r * .04), 6)


def actuator(l=0.22, arms=2, gap=0.03, mat="steel"):
    """Drive actuator: pivot at the origin (axis Z), arms reaching to -Y, coil behind."""
    o = [(-l * .11, l * .02), (-l * .03, -l * .55), (-l * .012, -l), (l * .012, -l), (l * .03, -l * .55), (l * .11, l * .02),
         (l * .07, l * .1), (-l * .07, l * .1)]
    o = [(x, z) for x, z in o]
    hole = [(0 + x, z) for x, z in ((-l * .035, -l * .14), (l * .035, -l * .14), (l * .012, -l * .5), (-l * .012, -l * .5))]
    arm = slab(o, l * .025, l * .006, [hole], 1, mat).face("top")
    g = Geo.join(arm.at(0, 0, gap * (i + .5)) for i in range(arms))
    g += Geo.join(box(l * .035, l * .06, l * .02, .001, 1, "graphite").at(0, -l * .98, gap * (i + .5) - l * .01) for i in range(arms))
    h = gap * (arms + .3)
    g += cyl(l * .09, h, l * .01, 18, "dark_steel") + cyl(l * .04, h + l * .03, l * .008, 12, "brass")
    yoke = [(-l * .1, 0), (l * .1, 0), (l * .2, l * .2), (l * .16, l * .28), (-l * .16, l * .28), (-l * .2, l * .2)]
    inner = [(x * .62, z * .62 + l * .07) for x, z in yoke]
    return g + slab(round2(yoke, l * .02), h * .4, l * .008, [inner], 1, "copper").face("top").at(0, l * .06, h * .1)


def drive_case(w=0.4, d=0.56, h=0.1, mat="steel", lid=False):
    """Hard-drive casting, open top, long side on Y, standing on z=0."""
    o = rect2(w, d, .02, 3)
    base = slab(o, h * .3, .006, mat=mat, seg=1).face("top")
    wall = slab(o, h, .006, [rect2(w * .88, d * .9, .05, 5)], 1, mat).face("top")
    g = base + wall + screws(w * .92, d * .94, .009).face("top").at(0, 0, h)
    ribs = box(.012, d * .7, h * .5, .003, 1, mat).at(w / 2, 0, h * .5)
    return g + ribs.both() + (slab(o, .008, .002, mat=mat).face("top").at(0, 0, h) if lid else Geo())


# ---------------------------------------------------------------- keys
def keycap(char=None, s=0.06, w=1.0, mat="keycap", ink="graphite", h=None):
    """Sculpted keycap standing on z=0, legend readable from the front. w is the width in units."""
    h = h or s * .62
    ww = s * w
    c = box(ww * .94, s * .94, h, s * .07, 2, mat, taper=(1 - .3 / w, .68), shift=(0, s * .05)).at(0, 0, h / 2)
    dish = slab(rect2(ww * .94 - s * .36, s * .5, s * .09, 2), .0012, 0, mat=mat, back=False)
    g = c + dish.face("top").at(0, s * .05, h - .0004)
    if char:
        size = s * (.42 if len(char) == 1 else .9 * w / len(char))
        g += print_text(char, min(size, s * .42), ink).face("top").at(0, s * .05, h + .0006)
    return g


def keyboard_rows(rows=("QWERTY", "ASDFGH", "ZXCVBN"), s=0.06, stagger=0.25, seed=0, missing=(), mat="keycap"):
    """Block of keycaps, first row at the back, centred. missing lists (row, col) gaps."""
    rng, out = random.Random(seed), []
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if (j, i) in missing:
                out.append(box(s * .25, s * .25, s * .2, .002, 1, "graphite").at(*_kpos(i, j, r, rows, s, stagger), s * .1))
                continue
            m = "keycap_dark" if rng.random() < .12 else mat
            out.append(keycap(ch, s, mat=m).rot(rng.uniform(-3, 3), rng.uniform(-3, 3)).at(*_kpos(i, j, r, rows, s, stagger), 0))
    return Geo.join(out)


def _kpos(i, j, r, rows, s, stagger):
    return (i - (len(r) - 1) / 2 + j * stagger) * s, ((len(rows) - 1) / 2 - j) * s


def mouse_body(l=0.24, mat="putty"):
    """Ball mouse pointing to -Y, standing on z=0."""
    w, h = l * .58, l * .34
    secs = []
    for f, k, z in ((0, .96, 0), (0, 1, .12), (0, .98, .45), (.02, .84, .78), (.04, .6, .95), (.05, .3, 1.0)):
        secs.append((rect2(w * k, l * (.35 + .65 * k), w * k * .42, 5), (0, l * f, h * z)))
    g = loft(secs, mat, sharp=60)
    return g + quad(.003, l * .4, "black_glass").face("top").at(0, -l * .24, h * .9)


def speaker_box(w=0.26, d=0.2, h=0.4, mat="putty_dark"):
    """Desktop speaker standing on z=0, cone faces -Y."""
    g = box(w, d, h, .012, 2, mat).at(0, 0, h / 2)
    return g + cone(w * .38).at(0, -d / 2, h * .38) + cone(w * .17).at(0, -d / 2, h * .8) + led(.006, "led_green").at(w * .36, -d / 2, h * .08)


def cone(r=0.1, mat="graphite", surround="rubber", cap="graphite"):
    """Loudspeaker driver facing -Y."""
    g = lathe([(r * 1.12, 0), (r * 1.12, r * .3), (r * 1.06, r * .35), (r, r * .34), (r * .93, r * .4), (r * .84, r * .32),
               (r * .34, r * .03)], 28, ["steel", "steel", "steel", surround, surround, mat], sharp=60)
    g = Geo([Piece(p.co, p.faces[:-2], p.mats[:-2], p.edge[:-2], None, "cone", "", 60) for p in g.pieces])
    return (g + sphere(r * .36, 16, 8, cap, .6).at(0, 0, r * .08)).stand("front")
