"""Low-poly machinery for region sets. The kit's own parts are built for close-ups and cost ten times more.

Standing parts sit on z=0 and face -Y. Sizes are stage metres: a PC tower is as tall as a fighter.
"""
from __future__ import annotations

import math
import random

import kit as k
from envkit import raw

L = .012  # decal lift: big enough to survive at 60 m


def q(w, h, mat, x=0.0, z=0.0, y=0.0, lift=L):
    """Flat panel facing -Y at depth y."""
    return k.quad(w, h, mat, x, z, lift).at(0, y, 0)


def block(w, d, h, mat, x=0.0, y=0.0, z=0.0, r=0.0):
    """Box whose underside is at z."""
    return k.box(w, d, h, r, 1, mat).at(x, y, z + h / 2)


def panel(w, h, mat, x, y, z, side="front"):
    """Decal on any side of something."""
    return k.quad(w, h, mat, 0, 0, L).face(side).at(x, y, z)


def rows(w, h, n, mat="shade", fill=.45):
    """n dark lines stacked in a w by h field: vents, slats, grilles."""
    step = h / n
    return k.Geo.join(q(w, step * fill, mat, 0, -h / 2 + step * (i + .5)) for i in range(n))


# ------------------------------------------------------------------ desktop hardware
def case(w=.62, d=1.2, h=1.35, body="case", seed=0, face=True):
    """PC tower with something on every side, because heaps show them all."""
    rng = random.Random(seed)
    g = block(w, d, h, body, r=.035)
    y = -d / 2
    if face:
        z = h * .88
        for i in range(3):
            g += q(w * .74, h * .095, "putty_dark" if i else "bone", 0, z, y) + q(w * .6, .016, "shade", 0, z - h * .02, y, .016)
            z -= h * .115
        g += q(w * .5, h * .05, "graphite", -w * .08, z, y) + q(w * .1, w * .1, "graphite", w * .26, h * .44, y)
        g += q(.03, .03, rng.choice(("led_green", "shade", "shade")), w * .26, h * .36, y)
        g += rows(w * .62, h * .2, 5).at(0, y, h * .17)
    b = d / 2
    g += panel(w * .72, h * .2, "dark_steel", 0, b, h * .84, "back") + k.disc(h * .075, "shade", 8, .02).face("back").at(0, b, h * .84)
    for i in range(5):
        g += panel(w * .66, .035, "dark_steel", 0, b, h * (.16 + .06 * i), "back")
    for s, side in ((1, "left"), (-1, "right")):
        g += panel(.014, h * .94, "shade", s * w / 2, -d * .36, h * .5, side) + panel(d * .3, .02, "shade", s * w / 2, d * .2, h * .8, side)
    return g


def open_case(w=.66, d=1.2, h=1.35, body="case"):
    """Tower with the side off and its insides showing."""
    g = block(.05, d, h, body, x=-w / 2) + block(w, d, .05, body) + block(w, d, .05, body, z=h - .05)
    g += block(w, .1, h, body, y=-d / 2 + .05) + block(w, .04, h, "dark_steel", y=d / 2 - .02)
    g += panel(d * .84, h * .8, "pcb_green", -w / 2 + .03, .04, h * .5, "left")
    g += block(w * .7, d * .34, h * .22, "steel", y=d * .3, z=h * .74) + block(w * .5, d * .3, h * .1, "dark_steel", y=-d * .3, z=h * .5)
    g += block(.12, .3, .3, "dark_steel", x=-w * .32, y=.05, z=h * .45) + block(.3, d * .5, .03, "pcb_navy", x=-w * .1, y=.1, z=h * .28)
    for i, m in enumerate(("oxblood", "yellowed", "graphite")):
        g += k.cable((w * .1, d * .22, h * .76), (-w * .2 + i * .1, -d * .3 + i * .1, h * (.2 + i * .1)), .02, .25, mat=m, seg=4, n=6)
    return g + q(w * .7, h * .09, "putty_dark", 0, h * .87, -d / 2) + rows(w * .6, h * .3, 5).at(0, -d / 2, h * .3)


def crt(w=1.15, h=1.0, glass="black_glass", body="case", crack=False):
    """Monitor. glass=None leaves an opening for a separate screen_* node."""
    z = h * .56
    g = k.box(w, .22, h, .035, 1, body).at(0, 0, z)
    g += k.box(w * .9, h * .88, .72, .03, 1, body, taper=(.62, .58)).rx(-90).at(0, .46, z)
    g += q(w * .86, h * .76, "putty_dark", 0, z + h * .04, -.11) + q(w * .74, h * .64, "shade", 0, z + h * .04, -.11, .02)
    if glass:
        g += q(w * .7, h * .6, glass, 0, z + h * .04, -.11, .026)
    if crack:
        for a in (12, 74, 131, 200, 262, 318):
            g += k.poly([(0, -.008), (.3, 0), (0, .008)], "silk", .03).ry(a).at(w * .1, -.11, z + .08)
    g += q(.05, .05, "graphite", w * .36, z - h * .43, -.11) + q(.025, .025, "led_green", w * .28, z - h * .43, -.11)
    return g + block(w * .5, .5, h * .08, "putty_dark", y=.3) + rows(w * .5, .24, 4).face("top").at(0, .42, z + h * .425)


def crt_glass(w=1.15, h=1.0, mat="screen_amber"):
    """Glass for crt(glass=None): put it at the same place as its own screen_* node."""
    return k.screen_glass(w * .7, h * .6, .05, mat, 6, .06).at(0, -.13, h * .6)


def keyboard(w=1.5, d=.56, mat="case"):
    g = k.box(w, d, .1, .02, 1, mat, taper=(.98, .9)).at(0, 0, .05)
    for r in range(4):
        y = -.17 + r * .11
        g += block(w * .9, .085, .045, "keycap" if r % 3 else "keycap_dark", y=y, z=.09)
        for i in range(9):
            g += k.quad(.014, .09, "shade", 0, 0, .002).face("top").at(-w * .4 + i * w * .1 + r * .02, y, .137)
    return g


def printer(mat="case"):
    g = block(1.3, .95, .42, mat, r=.04) + k.box(1.1, .7, .22, .04, 1, "putty_dark", taper=(.86, .7)).at(0, .05, .52)
    g += q(1.0, .11, "shade", 0, .22, -.475) + block(.8, .4, .03, "putty_dark", y=-.62, z=.12)
    g += k.box(.8, .04, .5, 0, 1, "paper").rx(-18).at(0, .3, .78) + q(.05, .05, "led_amber", .5, .34, -.475)
    return g + rows(.3, .12, 3).at(-.42, -.475, .33)


def psu(mat="steel"):
    g = block(.75, .7, .42, mat, r=.015) + k.disc(.17, "shade", 10, L).at(.08, -.35, .21)
    g += k.ring(k.quad(.3, .012, "steel", 0, 0, .02), 3, "y").at(.08, -.35, .21) + q(.12, .1, "graphite", -.27, .28, -.35)
    for i, m in enumerate(("oxblood", "yellowed", "graphite")):
        g += k.tube([(-.2 + i * .06, .34, .2), (-.3 + i * .1, .7, .3), (-.5 + i * .25, 1.0, .04)], .024, 4, m, 3)
    return g


def drive(lid="steel"):
    g = block(.62, .9, .17, "dark_steel", r=.012) + k.quad(.56, .8, lid, 0, 0, .004).face("top").at(0, 0, .17)
    return g + k.disc(.2, "dark_steel", 14, .007).face("top").at(0, .1, .17) + k.quad(.34, .2, "label", 0, 0, .007).face("top").at(0, -.26, .17)


def board(w=1.3, d=1.0, mat="pcb_green", seed=0):
    """Loose circuit board lying on the ground."""
    rng = random.Random(seed)
    g = block(w, d, .03, mat)
    for _ in range(9):
        s = rng.uniform(.08, .26)
        g += block(s, rng.uniform(.08, .2), rng.uniform(.03, .1), rng.choice(("graphite", "graphite", "dark_steel", "bone", "teal")),
                   x=rng.uniform(-.42, .42) * w, y=rng.uniform(-.4, .4) * d, z=.03)
    return g + block(w * .5, .05, .1, "putty_dark", y=d * .3, z=.03)


def bale(seed=0):
    """Compacted cube of cases, strapped."""
    rng = random.Random(seed)
    g = k.lumpy(k.box(1.7, 1.5, 1.4, 0, 1, "putty_dark").subdivide(2), .13, 1.4, seed).at(0, 0, .7)
    for side, w, off in (("front", 1.6, (0, -.77)), ("left", 1.4, (.87, 0)), ("right", 1.4, (-.87, 0)), ("top", 1.5, (0, 0))):
        for _ in range(8):
            pw, ph = rng.uniform(.2, .6), rng.uniform(.1, .45)
            p = k.box(pw, .12, ph, 0, 1, rng.choice(("case", "case", "putty_dark", "graphite", "steel", "teal", "oxblood"))).ry(rng.uniform(-30, 30))
            p = p.at(rng.uniform(-.3, .3) * w, 0, rng.uniform(-.42, .42)).face(side)
            g += p.at(off[0], off[1], 1.42 if side == "top" else .7)
    return g + k.Geo.join(block(1.78, .05, 1.5, "dark_steel", y=y, z=-.02) for y in (-.35, .38))


def mouse():
    return k.box(.32, .5, .17, .06, 1, "case", taper=(.8, .8)).at(0, 0, .085) + k.quad(.012, .22, "shade", 0, 0, .003).face("top").at(0, -.1, .17)


def speaker():
    return block(.5, .45, .85, "putty_dark", r=.03) + k.disc(.17, "shade", 10, L).at(0, -.225, .3) + k.disc(.07, "graphite", 8, .02).at(0, -.225, .3) \
        + k.disc(.08, "shade", 8, L).at(0, -.225, .65)


# ------------------------------------------------------------------ board components as buildings
def capacitor(r=.6, h=2.4, sleeve="graphite", stripe="silk", seg=14, band=None):
    g = k.lathe([(r * .94, 0), (r, .06), (r, h * .9), (r * .93, h * .925), (r, h * .95), (r, h * .985), (r * .9, h)], seg, sleeve, edge=(3, 5))
    g += k.disc(r * .82, "steel", seg, .004).face("top").at(0, 0, h)
    for a in (0, 60, 120):
        g += k.quad(r * 1.3, r * .05, "shade", 0, 0, .008).face("top").rz(a).at(0, 0, h)
    for i in range(3):
        g += q(r * .22, h * .1, stripe, 0, h * (.25 + i * .2), 0, 0).at(0, -r * 1.012, 0).rz(-35)
    if band:
        g += k.ringcyl(r * 1.02, r * .9, h * .05, 0, seg, band).at(0, 0, h * .12)
    return g


def dimm(l=9.0, h=3.4, chips=8, seed=0, lit=.35, mat="pcb_green"):
    """Memory module standing on its slot along X: a tenement whose chips are flats."""
    rng = random.Random(seed)
    g = block(l + .5, .5, .5, "graphite") + block(.25, .4, 1.5, "putty_dark", x=-l / 2 - .2) + block(.25, .4, 1.5, "putty_dark", x=l / 2 + .2)
    g += block(l, .12, h, mat, z=.35) + k.Geo.join(q(.09, .22, "gold_pin", -l / 2 + .2 + i * .24, .62, -.06) for i in range(int(l / .24) - 1))
    step = l / chips
    for i in range(chips):
        x, cw, ch = -l / 2 + step * (i + .5), step * .74, h * .56
        g += block(cw, .14, ch, "graphite", x=x, y=-.12, z=h * .34)
        for r in range(4):
            for c in range(2):
                on = rng.random() < lit
                g += q(cw * .3, ch * .13, "window" if on else "shade", x + (c - .5) * cw * .46, h * .34 + ch * (.16 + r * .225), -.19)
    return g + block(l * .96, .2, .12, "dark_steel", z=h + .32)


def heatsink(w=3.0, d=3.0, h=2.4, fins=11, mat="steel", base=.3):
    g = block(w, d, base, mat)
    t = w / fins
    return g + k.Geo.join(block(t * .3, d, h - base, mat, x=-w / 2 + t * (i + .5), z=base) for i in range(fins))


def chip(w=2.0, d=2.0, h=.35, pins=8, text=None, mat="graphite"):
    g = block(w, d, h, mat, z=.08, r=.02) + k.disc(w * .05, "shade", 8, .004).face("top").at(-w * .4, -d * .4, h + .08)
    for i in range(pins):
        x = -w * .42 + w * .84 * i / max(1, pins - 1)
        for s in (-1, 1):
            g += block(.06, .2, .06, "steel", x=x, y=s * (d / 2 + .08)) + block(.2, .06, .06, "steel", x=s * (w / 2 + .08), y=x * d / w)
    if text:
        g += k.print_text(text, w * .16, "silk").face("top").at(0, 0, h + .09)
    return g


def coil(r=.8, h=1.1, turns=6, mat="copper"):
    g = block(r * 2.1, r * 2.1, .25, "graphite") + k.cyl(r * .5, h + .2, .02, 10, "graphite").at(0, 0, .2)
    for i in range(turns):
        g += k.torus(r * .72, h / turns * .46, 14, 5, mat).at(0, 0, .3 + h / turns * (i + .5))
    return g


def rotor(r=1.0, blades=9, mat="putty_dark", hub="graphite", pitch=34.0, seg=3):
    """Axial fan blades and hub, facing -Y, two-sided blades."""
    co, fs = [], []
    ph = math.radians(pitch)
    for b in range(blades):
        a0, base = math.tau * b / blades, len(co)
        for i in range(seg + 1):
            t = i / seg
            rr, ch = r * (.26 + .7 * t), r * (.24 + .16 * t)
            tw, sweep = ph * (1.25 - .55 * t), .3 * t * t
            for s in (-1, 1):
                a = a0 + sweep + s * ch * math.cos(tw) / rr / 2 * 1.5
                co.append((rr * math.cos(a), s * ch * math.sin(tw) * .5, rr * math.sin(a)))
        for i in range(seg):
            j = base + i * 2
            fs += [(j, j + 1, j + 3, j + 2), (j + 2, j + 3, j + 1, j)]
    # Front and back faces need their own vertices, or their normals cancel out.
    split_co, split_fs = [], []
    for n, f in enumerate(fs):
        off = n % 2 * len(co)
        split_fs.append(tuple(i + off for i in f))
    split_co = co + co
    g = raw(split_co, split_fs, mat, sharp=60)
    return g + k.cyl(r * .29, r * .3, r * .03, 14, hub).stand("front").at(0, r * .14, 0) + k.disc(r * .17, "label", 12, r * .17)


def fan_frame(r=1.0, d=.4, mat="graphite", struts=4, seg=28, square=True):
    """Static housing for rotor(). Opening faces -Y."""
    holes = [k.circle2(r * 1.02, seg)]
    outline = k.rect2(r * 2.24, r * 2.24, r * .16, 2) if square else k.circle2(r * 1.16, seg)
    g = k.slab(outline, d, r * .02, holes, 1, mat).at(0, d / 2, 0)
    for i in range(struts):
        g += block(r * .09, d * .12, r * .8, mat, y=d * .42, z=r * .22).ry(45 + 360 / struts * i)
    if square:
        g += k.Geo.join(k.disc(r * .07, "shade", 8, .006).at(x * r * .98, -d / 2, z * r * .98) for x in (-1, 1) for z in (-1, 1))
    return g


def io_port(kind="dsub", w=4.0):
    """A connector as a gatehouse."""
    if kind == "dsub":
        g = k.slab(k.dshape2(w, w * .42, w * .05, .12, 2), .7, .06, mat="steel") + k.slab(k.dshape2(w * .86, w * .3, w * .04, .12, 2), .1, 0, mat="teal", back=False).at(0, -.7, 0)
        for r, n in ((0, 5), (1, 4)):
            g += k.Geo.join(k.disc(w * .028, "shade", 6, .82).at((i - (n - 1) / 2) * w * .14, 0, w * (.06 - r * .12)) for i in range(n))
        return g + k.Geo.join(k.cyl(w * .06, .8, .02, 6, "brass").stand("front").at(s * w * .62, 0, 0) for s in (-1, 1))
    if kind == "din":
        return k.cyl(w * .3, .5, .05, 16, "graphite").stand("front") + k.Geo.join(
            k.disc(w * .03, "shade", 6, .52).at(w * .17 * math.cos(math.radians(a)), 0, w * .17 * math.sin(math.radians(a))) for a in (0, 45, 90, 135, 180))
    return k.slab(k.rect2(w * .5, w * .42, .05, 1), .5, .04, mat="steel") + q(w * .38, w * .28, "shade", 0, 0, -.5)


# ------------------------------------------------------------------ racks, tape, cooling
def rack(w=1.5, d=1.7, h=4.2, seed=0, frame="graphite", door=False, lit=.5):
    """Server cabinet, 12 units of mixed equipment."""
    rng = random.Random(seed)
    g = block(w, d, h, frame, r=.03) + q(w * .86, h * .93, "shade", 0, h * .5, -d / 2)
    n, z = 12, h * .055
    unit = h * .89 / n
    while n > 0:
        u = min(n, rng.choice((1, 1, 1, 2, 2, 3)))
        uh = unit * u * .92
        mat = rng.choice(("dark_steel", "putty_dark", "graphite", "steel", "shade", "putty_dark"))
        cz = z + uh / 2
        g += q(w * .8, uh, mat, 0, cz, -d / 2, .03)
        if mat != "shade":
            if u >= 2:
                g += k.Geo.join(q(w * .1, uh * .8, "graphite" if mat != "graphite" else "dark_steel", w * (-.3 + i * .12), cz, -d / 2, .045) for i in range(5))
            else:
                g += q(w * .4, uh * .34, "shade", -w * .14, cz, -d / 2, .045)
            for i in range(3):
                if rng.random() < lit:
                    g += q(.05, .05, rng.choice(("blink_green", "blink_green", "blink_amber", "led_white")), w * (.2 + .06 * i), cz, -d / 2, .05)
        z += unit * u
        n -= u
    for s, side in ((1, "left"), (-1, "right")):
        g += panel(d * .8, h * .86, "dark_steel" if frame == "graphite" else frame, s * w / 2, 0, h * .5, side) + rows(d * .6, h * .3, 6).face(side).at(s * (w / 2 + .012), 0, h * .7)
    if door:
        g += block(.04, w * .95, h * .92, "dark_steel", x=-w / 2 - .02, y=-d / 2 - w * .46, z=h * .04)
    return g


def reel(r=.6, d=.14, tape="oxblood", rim="bone", spokes=3, seg=20):
    """Tape reel facing -Y: open flange, pack of tape, hub."""
    g = k.cyl(r * .72, d * .7, 0, seg, tape).stand("front").at(0, d * .35, 0)
    win = [k.circle2(r * .2, 7, r * .52 * math.cos(math.radians(a)), r * .52 * math.sin(math.radians(a))) for a in [90 + 360 / spokes * i for i in range(spokes)]]
    flange = k.slab(k.circle2(r, seg), d * .1, 0, win, 1, rim, back=False)
    return g + flange.at(0, -d * .36, 0) + k.cyl(r * .16, d * .3, 0, 8, "graphite").stand("front").at(0, -d * .3, 0)


def tape_drive(w=2.0, d=1.8, h=4.6, body="putty_dark", seed=0, reels=True):
    """Free-standing tape unit: window with two reels, vacuum columns, lamp strip."""
    rng = random.Random(seed)
    y = -d / 2
    g = block(w, d, h, body, r=.05) + q(w * .9, h * .47, "graphite", 0, h * .68, y) + q(w * .82, h * .42, "black_glass", 0, h * .68, y, .02)
    if reels:
        for s in (-1, 1):
            g += reel(w * .19, .1, rng.choice(("oxblood", "graphite", "sepia")), seg=14).at(s * w * .2, y - .06, h * .75)
    g += q(w * .16, h * .16, "steel", 0, h * .56, y, .03) + q(w * .03, h * .14, "sepia", -w * .12, h * .56, y, .035) + q(w * .03, h * .14, "sepia", w * .12, h * .56, y, .035)
    g += q(w * .9, h * .05, "graphite", 0, h * .945, y)
    for i in range(7):
        g += q(w * .05, h * .018, rng.choice(("blink_red", "shade", "blink_red", "shade", "blink_amber")), w * (-.33 + .1 * i), h * .945, y, .03)
    g += rows(w * .8, h * .22, 7).at(0, y, h * .16) + q(w * .3, h * .04, "label", -w * .25, h * .37, y)
    for s, side in ((1, "left"), (-1, "right")):
        g += panel(.02, h * .92, "shade", s * w / 2, 0, h * .5, side) + rows(d * .5, h * .16, 5).face(side).at(s * (w / 2 + .012), 0, h * .16)
    return g


def pipe(pts, r=.2, mat="steel", seg=10, sub=4, flanges=True):
    g = k.tube(pts, r, seg, mat, sub)
    if flanges:
        for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            v = [b[i] - a[i] for i in range(3)]
            g += k.cyl(r * 1.5, r * .4, r * .06, seg, mat).aim(v).at(*a)
    return g


def icicle(r=.07, l=.9, mat="ice"):
    """Hangs from z=0."""
    return k.lathe([(0.0, -l), (r * .45, -l * .55), (r, 0)], 5, mat, sharp=80)


def cable(a, b, r=.05, sag=.5, mat="rubber", seg=5, n=9):
    return k.cable(a, b, r, sag, mat=mat, seg=seg, n=n)


# ------------------------------------------------------------------ street furniture
def sign(text, w=2.4, h=.8, board="putty", ink="graphite", frame="graphite", size=None, depth=.08, lines=None):
    """Board centred on the origin, reads from the front."""
    g = k.box(w, depth, h, .015, 1, frame) + q(w * .95, h * .88, board, 0, 0, -depth / 2)
    rows_ = lines or [text]
    size = size or min(h * .56 / len(rows_), w * 1.5 / max(len(t) for t in rows_))
    for i, t in enumerate(rows_):
        g += k.print_text(t, size, ink, lift=.025).at(0, -depth / 2, (len(rows_) / 2 - i - .5) * size * 1.15)
    return g


def pole(h=4.0, r=.07, mat="graphite"):
    return k.cyl(r, h, 0, 8, mat) + k.cyl(r * 2.2, .18, .02, 8, mat)


def camera(mat="putty"):
    """Watching camera on an elbow, looking to -Y, hung from its origin."""
    g = block(.08, .08, .3, "graphite", z=-.3) + k.box(.34, .8, .3, .03, 1, mat).rx(14).at(0, -.2, -.42)
    return g + k.cyl(.12, .1, .01, 10, "graphite").stand("front").rx(14).at(0, -.58, -.52) + k.disc(.08, "black_glass", 10, .1).rx(14).at(0, -.6, -.53) \
        + q(.05, .05, "blink_red", .1, -.3, -.62, .02)


def signal(lit=0):
    """Three-lamp signal head, centred on the origin."""
    g = k.box(.42, .3, 1.15, .03, 1, "graphite")
    lamps = (("led_red", "oxblood"), ("led_amber", "sepia"), ("led_green", "pcb_green"))
    for i, (on, off) in enumerate(lamps):
        g += k.disc(.13, on if i == lit else off, 10, .02).at(0, -.15, .36 - i * .36) + block(.36, .2, .03, "graphite", y=-.24, z=.5 - i * .36)
    return g


def barrier(l=3.4):
    """Closed barrier arm on its post, arm along +X."""
    g = block(.42, .42, 1.15, "putty", r=.03) + q(.3, .2, "graphite", 0, .8, -.21) + q(.07, .07, "blink_red", 0, .82, -.21, .03)
    g += k.hazard(l, .2, .3, ("oxblood", "bone"), .05).at(l / 2 + .1, -.26, 1.02)
    return g + block(.5, .16, .3, "graphite", x=-.36, y=-.2, z=.88) + k.disc(.2, "oxblood", 8, .07).at(l * .55, -.26, 1.02) + q(.26, .06, "bone", l * .55, 1.02, -.26, .08)


def lamp(r=.42, l=1.2, shade="graphite", bulb="window"):
    """Pendant lamp hanging from its origin."""
    g = k.tube([(0, 0, 0), (0, 0, -l)], .02, 4, "rubber", 0) + k.lathe([(r, -l - .34), (r * .3, -l - .08), (r * .14, -l)], 12, shade, sharp=70)
    g += k.lathe([(r * .28, -l - .1), (r * .94, -l - .33)], 12, "bone", sharp=70)
    return g + k.sphere(r * .3, 8, 5, bulb).at(0, 0, -l - .28)


def shaft(length=6.0, r0=.5, r1=1.8, seg=14):
    """Light beam hanging from its origin. UV.y is 0 at the lamp and 1 at the far end."""
    co, fs, uv = [], [], []
    for i in range(seg + 1):
        a = math.tau * i / seg
        co += [(r0 * math.cos(a), r0 * math.sin(a), 0), (r1 * math.cos(a), r1 * math.sin(a), -length)]
    for i in range(seg):
        j = i * 2
        fs.append((j, j + 1, j + 3, j + 2))
        u, v = i / seg, (i + 1) / seg
        uv.append(((u, 1), (u, 0), (v, 0), (v, 1)))
    return raw(co, fs, "led_white", tuple(uv), 80)


def crate(w=1.1, d=.8, h=.7, mat="teal"):
    g = block(w, d, h, mat) + block(w * 1.06, d * 1.06, .08, mat, z=h - .08) + block(w * 1.04, d * 1.04, .06, mat)
    return g + rows(w * .8, h * .5, 3).at(0, -d / 2, h * .5) + k.quad(w * .9, d * .86, "shade", 0, 0, .004).face("top").at(0, 0, h)


def awning(w=3.4, d=1.6, drop=.55, mats=("tarp", "bone"), n=7):
    """Striped cloth sheet: back edge at the origin, sagging to -Y."""
    step, out = w / n, []
    for i in range(n):
        x0, m = -w / 2 + step * i, mats[i % len(mats)]
        co = []
        for j in range(4):
            t = j / 3
            z = -drop * t - .10 * math.sin(t * math.pi)
            co += [(x0, -d * t, z), (x0 + step, -d * t, z)]
        co += [(x0, -d - .02, -drop - .22), (x0 + step, -d - .02, -drop - .22 + .06 * (i % 2))]
        fs = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(4)]
        out.append(raw(co + co, fs + [tuple(v + 10 for v in reversed(f)) for f in fs], m, sharp=80))
    return k.Geo.join(out)


def ribbon_sheet(w, l, mat="oxblood", wave=.12, n=8, seed=0):
    """Hanging strip (tape banner) from its origin down, two-sided."""
    co = []
    for i in range(n + 1):
        t = i / n
        y = math.sin(t * 5 + seed) * wave * t
        co += [(-w / 2, y, -l * t), (w / 2, y + .05 * math.sin(t * 9 + seed), -l * t)]
    fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
    m = len(co)
    return raw(co + co, fs + [tuple(v + m for v in reversed(f)) for f in fs], mat, sharp=80)


# ------------------------------------------------------------------ market life
def figure(cloak="cloth_dark", head="putty_dark", seed=0):
    """Somebody shopping: a cloaked machine seen from behind, 1.7 m tall. Meant as a silhouette in the middle distance."""
    rng = random.Random(seed)
    g = k.Geo.join(block(.12, .16, .4, "graphite", x=s * .14) for s in (-1, 1)) + k.box(.66, .46, 1.0, .03, 1, cloak, taper=(.62, .7)).at(0, 0, .82)
    g += block(.42, .4, .36, head, z=1.36, r=.03).rz(rng.uniform(-30, 30)) + block(.03, .03, .22, "graphite", x=.14, z=1.7)
    return g + block(.3, .22, .34, rng.choice(("card_stock", "teal", "oxblood")), x=.4, y=.05, z=.5)


def booth(seed=0):
    """A far shop: lit back wall, goods as dark shapes, a flap for a roof. Under a hundred triangles."""
    rng = random.Random(seed)
    w = rng.uniform(1.9, 2.4)
    cloth = ("tarp", "oxblood", "cloth_dark", "teal", "yellowed")[seed % 5]
    g = block(w, .9, 2.2, "cloth_dark", y=.2) + q(w * .62, .42, "window", 0, 1.34, -.26) + block(w, .4, .95, cloth, y=-.55)
    for _ in range(5):
        g += block(rng.uniform(.16, .4), .2, rng.uniform(.16, .5), "graphite", x=rng.uniform(-.4, .4) * w, y=-.45, z=.95)
    return g + k.box(w * 1.1, 1.0, .05, 0, 1, cloth).rx(20).at(0, -.7, 2.12)


def lantern(r=.26, mat="window"):
    """Paper lantern hanging from its origin."""
    g = k.tube([(0, 0, 0), (0, 0, -.35)], .015, 3, "rubber", 0) + k.lathe([(r * .5, -.35 - r * 2.1), (r * .88, -.35 - r * 1.65), (r, -.35 - r * 1.05), (r * .88, -.35 - r * .45), (r * .5, -.35)], 12, mat, sharp=80)
    return g + k.cyl(r * .52, .05, 0, 8, "graphite").at(0, 0, -.36) + k.cyl(r * .52, .05, 0, 8, "graphite").at(0, 0, -.38 - r * 2.1)
