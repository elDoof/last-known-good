"""Shapes shared by the Motherboard, Junkyard and minion creatures: grips, handsets, curly cords and low-cost scrap."""
import math
import random

import numpy as np

import kit as k

SCRAP = ("putty", "putty_dark", "yellowed", "graphite", "putty", "pcb_green", "steel", "rust", "bone", "oxblood", "teal")


def floor(geo, z=0.004):
    """Nothing sinks into the ground: lift every vertex to at least z."""
    def up(c):
        c[:, 2] = c[:, 2].clip(z, None)
        return c
    return geo.warp(up)


# ---------------------------------------------------------------- hands and telephones
def grip(r=.04, s=.22, mat="rubber", back="graphite", side=1):
    """Fist closed round a bar of radius r that runs along Z through the origin. Knuckles to -Y, wrist at +Y."""
    w = 2 * r + s * .30
    g = k.Geo.join(k.box(w, w, s * .235, s * .07, 2, mat).at(0, 0, (i - 1.5) * s * .25) for i in range(4))
    g += k.box(w * .95, s * .38, s * 1.04, s * .09, 2, back).at(0, r + s * .24, 0)
    g += k.box(s * .24, w * .95, s * .26, s * .08, 2, mat).rot(x=24).at(side * (r + s * .20), -s * .02, s * .34)
    return g + k.cyl(s * .24, s * .22, s * .04, 14, back).stand("back").at(0, r + s * .36, 0)


def handset(l=.5, mat="graphite", face="black_glass"):
    """Telephone handset lying along X with both cups facing down."""
    path = k.curve_pts([(-l * .40, 0, -l * .02), (-l * .22, 0, l * .085), (0, 0, l * .115), (l * .22, 0, l * .085), (l * .40, 0, -l * .02)], 3)
    g = k.sweep(k.rect2(l * .17, l * .11, l * .04, 2), path, mat, up=(0, 0, 1), sharp=45)
    cup = k.lathe([(l * .115, -l * .15), (l * .145, -l * .125), (l * .135, -l * .03), (l * .10, l * .035), (0, l * .05)], 16, mat, edge=(0,), sharp=60)
    holes = k.disc(l * .10, face, 14).face("bottom").at(0, 0, -l * .15) + k.Geo.join(
        k.disc(l * .016, "steel", 5).face("bottom").at(l * .055 * math.cos(a), l * .055 * math.sin(a), -l * .151) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25))
    return g + (cup + holes).at(l * .40, 0, 0).both()


def curly(pts, r=.03, turns=24, wire=.008, mat="graphite", seg=7, wseg=4, size=None):
    """Coiled telephone cord: only the winding, no core."""
    return k.Geo(k.coil_along(pts, r, turns, wire, mat, mat, seg, wseg, size, 5).pieces[1:])


# ---------------------------------------------------------------- scrap, all cheap, all standing on z=0
def case(w=.42, d=.80, h=1.0, mat="putty", bays=3, seed=0, side="label"):
    """Tower case at about 350 triangles. Front at y=-d/2."""
    rng = random.Random(seed)
    g = k.box(w, d, h, .018, 2, mat).at(0, 0, h / 2)
    g += k.slab(k.rect2(w * .98, h * .98, .03, 2), .035, .012, mat=mat, back=False).at(0, -d / 2, h / 2)
    y = -d / 2 - .035
    for i in range(bays):
        z = h * .90 - i * h * .095
        g += k.quad(w * .84, h * .084, "black_glass").at(0, y, z) if rng.random() < .3 else k.slab(k.rect2(w * .84, h * .080, .008, 1), .010, .003, seg=1, mat=rng.choice((mat, mat, "yellowed", "putty_dark")), back=False).at(0, y, z)
        g += k.quad(w * .70, h * .010, "black_glass", 0, z, .0115).at(0, y, 0)
    z = h * .90 - bays * h * .095 - h * .05
    g += k.button(w * .13, w * .13, .014, "putty_dark", .01).at(w * .24, y, z) + k.quad(.018, .018, "led_amber" if rng.random() < .3 else "graphite", w * .06, z).at(0, y, 0)
    g += k.slots(w * .62, h * .10, 8).at(0, y, h * .11)
    if side:
        g += k.label(w * .5, w * .34, lines=2, bar=rng.choice(("orange", "teal", "oxblood")), seed=seed).face("left").at(w / 2, -d * .1, h * .6)
    return g


def keyboard(w=1.0, mat="putty", cols=13, rows=4, seed=0, lost=.10):
    """Keyboard lying flat, space bar to -Y."""
    rng, d, p = random.Random(seed), w * .34, w * .90 / cols
    g = k.box(w, d, w * .05, .012, 2, mat).at(0, 0, w * .025) + k.quad(w * .93, d * .80, "graphite").face("top").at(0, 0, w * .0505)
    for j in range(rows):
        for i in range(cols):
            if rng.random() < lost:
                continue
            m = "keycap_dark" if i in (0, cols - 1) else "keycap"
            g += k.box(p * .84, p * .84, w * .030, 0, 1, m, taper=(.78, .78)).at((i - (cols - 1) / 2) * p, d * .32 - j * p, w * .063)
    return g + k.box(p * 5, p * .84, w * .030, 0, 1, "keycap", taper=(.96, .78)).at(-p * .5, d * .32 - rows * p, w * .063)


def monitor(w=.75, mat="putty", glass="black_glass", d=None):
    """Dead monitor, centre of its front frame at the origin like k.crt, without the extras."""
    return k.crt(w, w * .80, d or w * .80, mat, glass, controls=False, vent=False, chin=.10, bulge=w * .035)


def printer(w=.9, mat="putty", tray="putty_dark"):
    """Squat office printer with its mouth open."""
    d, h = w * .72, w * .42
    g = k.box(w, d, h, .03, 2, mat, taper=(.96, .90), shift=(0, .02)).at(0, 0, h / 2) + k.quad(w * .74, h * .20, "black_glass", 0, h * .42).at(0, -d / 2 - .004, 0)
    g += k.box(w * .70, d * .36, h * .06, .01, 1, tray).rx(6).at(0, -d * .62, h * .28) + k.box(w * .72, d * .5, .02, .006, 1, tray).rx(24).at(0, d * .30, h * 1.10)
    return g + k.button(w * .07, w * .05, .01, "orange").face("top").at(w * .34, -d * .22, h) + k.quad(w * .20, h * .10, "screen_green", w * .25, h * .80).at(0, -d * .49, 0).mat("graphite")


def drive(w=.40):
    """Bare hard disk, label up."""
    g = k.box(w, w * 1.4, w * .22, .012, 1, "steel").at(0, 0, w * .11)
    return g + k.label(w * .7, w * .5, bar="teal", lines=3, seed=5).face("top").at(0, w * .2, w * .22) + k.disc(w * .10, "graphite", 14).face("top").at(0, -w * .35, w * .22)


def cube(s=.4, seed=0, plates=6):
    """One item, reduced. Centred on the origin."""
    rng = random.Random(seed)
    g = k.box(s, s, s, s * .05, 1, "putty_dark")
    for side in ("front", "back", "left", "right", "top"):
        for _ in range(plates):
            w, h = rng.uniform(.24, .62) * s, rng.uniform(.14, .38) * s
            x, z = rng.uniform(-.5, .5) * (s * .94 - w), rng.uniform(-.5, .5) * (s * .94 - h)
            t = rng.uniform(.012, .055) * s
            plate = k.box(w, t, h, 0, 1, rng.choice(SCRAP)).ry(rng.uniform(-14, 14)).at(x, -t * .3, z)
            g += plate.at(0, -s / 2, 0).rot(*k.FACING[side])
        if side in ("front", "left"):
            key = k.keycap(None, s * .19, mat=rng.choice(("keycap", "yellowed", "orange"))).rx(90 - rng.uniform(0, 16)).ry(rng.uniform(-40, 40))
            g += key.at(rng.uniform(-.3, .3) * s, -s * .48, rng.uniform(-.3, .3) * s).rot(*k.FACING[side])
    for x in (-.22, .22):
        g += k.slab(k.rect2(s * 1.06, s * 1.06), s * .07, 0, [k.rect2(s * 1.03, s * 1.03)], 1, "steel").face("left").at(x * s - s * .035, 0, 0)
    return g


def tangle(r=.35, n=4, wire=.018, seed=0, mats=("graphite", "putty_dark", "oxblood", "teal"), seg=5):
    """Heap of loose cable, roughly r across, resting on z=0."""
    rng, out = random.Random(seed), []
    for i in range(n):
        pts, a = [], rng.uniform(0, 6.28)
        for _ in range(7):
            a += rng.uniform(.8, 1.5)
            q = r * rng.uniform(.35, 1.0)
            pts.append((q * math.cos(a), q * math.sin(a), wire + rng.uniform(0, r * .5)))
        out.append(k.tube(pts, wire * rng.uniform(.7, 1.1), seg, mats[i % len(mats)], 4))
    return k.Geo.join(out)


MOUND = [(1.0, 0), (.97, .10), (.86, .34), (.68, .60), (.45, .83), (.22, .96), (0, 1.0)]  # radius, height


def mound(rx=1.0, ry=.8, h=.6, seed=0, mat="graphite", seg=26):
    """Dark packed scrap that fills the gaps between the recognisable pieces."""
    g = k.lathe(MOUND, seg, mat, sharp=35).scale(rx, ry, h)
    low = k.lumpy(g, min(rx, h) * .16, 3.2 / max(rx, .5), seed)

    def floor(c):
        c[:, 2] = c[:, 2].clip(0, None)
        return c
    return low.warp(floor)


def litter(rx, ry, h, n=60, seed=0, size=(.05, .16), mats=SCRAP, z0=.0, arc=(0, 360)):
    """Plates, blocks and off-cuts scattered over a mound of the same size. Twelve triangles each."""
    rng, out = random.Random(seed), []
    for _ in range(n):
        a, t = math.radians(rng.uniform(*arc)), rng.random() ** .7
        q = 1.0 - .82 * t
        z = z0 + h * float(np.interp(q, [r for r, _ in MOUND[::-1]], [u for _, u in MOUND[::-1]]))
        w = rng.uniform(*size)
        b = k.box(w, w * rng.uniform(.4, 1.2), w * rng.uniform(.10, .5), 0, 1, rng.choice(mats))
        out.append(b.rot(rng.uniform(-40, 40), rng.uniform(-40, 40), rng.uniform(0, 180)).at(math.cos(a) * rx * q, math.sin(a) * ry * q, max(z, w * .35)))
    return k.Geo.join(out)
