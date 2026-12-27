"""Shared shapes for the item icons: bold, chunky, few parts. Everything is about one metre across.

A builder is a function returning a Geo, registered with @item("<id in data/>"). The camera never moves
(24 degrees right, 20 up), so turn the object instead: show() for upright things, flat() for things that lie down.
"""
import math

import kit as k

ITEMS = {}


def item(id, **shot):
    """Register a builder under its data id. shot overrides arguments of k.shoot for awkward shapes."""
    def wrap(fn):
        if id in ITEMS:
            raise ValueError(f"two builders for '{id}'")
        ITEMS[id] = (fn, shot)
        return fn
    return wrap


# ---------------------------------------------------------------- posing
def show(g, yaw=8, lean=-8, roll=0):
    """Turn something that faces the front towards the camera: roll it, lean it back, then yaw."""
    return g.ry(roll).rx(lean).rz(yaw)


def flat(g, tilt=34, yaw=8):
    """Tip something lying on the floor towards the camera so its top is what you see."""
    return g.rz(yaw).rx(tilt)


# ---------------------------------------------------------------- signs and symbols (facing the front, back on y=0)
BOLT = [(.06, .50), (-.27, -.06), (-.04, -.06), (-.14, -.50), (.27, .10), (.05, .10), (.21, .50)]
TICK = [(-.34, .02), (-.22, .14), (-.08, .00), (.24, .34), (.36, .22), (-.08, -.24)]


def scaled(pts, s, x=0.0, z=0.0):
    return [(px * s + x, pz * s + z) for px, pz in pts]


def star(points=5, r=.5, inner=.45, turn=90):
    return [(math.cos(a) * q, math.sin(a) * q) for i in range(points * 2)
            for a, q in ((math.radians(turn) + math.pi * i / points, r if i % 2 == 0 else r * inner),)]


def ring(r, r_in, d=.04, mat="steel", n=32):
    return k.slab(k.circle2(r, n), d, d * .25, [k.circle2(r_in, n)], 1, mat)


JET = ([(-.22, 0), (-.36, .20), (-.37, .42), (-.28, .70)], [(-.28, .70), (-.22, .50), (-.14, .50), (-.10, .74), (.06, 1.08)],
       [(.06, 1.08), (.07, .78), (.13, .58), (.22, .60), (.33, .82)], [(.33, .82), (.40, .50), (.36, .20), (.22, 0)])


def jet2(s=1.0, wide=1.0):
    """Smooth flame outline: curved flanks between sharp tips, base on z=0."""
    out = []
    for run in JET:
        out += [(p.x * s * wide, p.z * s) for p in k.curve_pts([(x, 0, z) for x, z in run], 5)][:-1]
    return out + [(.22 * s * wide, 0)]


def flame(h=.6, d=.10, outer="orange", inner="led_amber", wide=1.0):
    """Cartoon flame standing on z=0, centred on y=0, with a brighter heart that shows on both faces."""
    rim = h * .006  # any wider and the bevel folds over itself at the tips
    g = k.slab(jet2(h, wide), d, rim, seg=1, mat=outer).at(0, d / 2, 0)
    return g + k.slab(jet2(h * .62, wide), d * 1.35, rim, seg=1, mat=inner).at(0, d * .675, h * .02)


def drop(r=.1, mat="teal"):
    """Falling drop, point up, centred on its belly."""
    return k.lathe([(0, -r), (r * .55, -r * .84), (r * .93, -r * .36), (r, 0), (r * .86, r * .46), (r * .50, r * 1.15), (r * .18, r * 1.75), (0, r * 2.1)], 20, mat, sharp=80)


def note(s=.5, mat="graphite", pair=True):
    """Quavers, thick enough to read at a distance."""
    head = k.sphere(s * .19, 18, 10, mat).scale(1.15, .55, .82).ry(-20)
    g = head.at(0, -s * .1, 0) + k.box(s * .10, s * .16, s * .92, s * .02, 1, mat).at(s * .165, -s * .1, s * .46)
    if pair:
        g += head.at(s * .60, -s * .1, s * .10) + k.box(s * .10, s * .16, s * .92, s * .02, 1, mat).at(s * .765, -s * .1, s * .56)
        beam = [(s * .115, s * .72), (s * .815, s * .84), (s * .815, s * 1.04), (s * .115, s * .92)]
        return g + k.slab(beam, s * .16, s * .02, seg=1, mat=mat).at(0, -s * .02, 0)
    tail = [(.12, .92), (.22, .92), (.30, .72), (.46, .58), (.48, .38), (.40, .50), (.22, .60), (.12, .62)]
    return g + k.slab(k.round2(scaled(tail, s), s * .03, 2), s * .16, s * .02, seg=1, mat=mat).at(0, -s * .02, 0)


def waves(n=3, h=.34, gap=.17, r=.028, mat="orange", amp=.045):
    """Rising heat or steam, standing on z=0."""
    out = []
    for i in range(n):
        tall = h * (1.0 if i % 2 or n < 3 else .78)
        pts = [(amp * math.sin(math.tau * t / 8), 0, tall * t / 8) for t in range(9)]
        out.append(k.tube(pts, r, 9, mat, 3, size=lambda t: .55 + .9 * math.sin(math.pi * min(max(t, .04), .96))).at((i - (n - 1) / 2) * gap, 0, 0))
    return k.Geo.join(out)


# ---------------------------------------------------------------- small props
def padlock(s=.4, mat="brass"):
    """Closed padlock facing the front, body centred on the origin."""
    g = k.box(s, s * .42, s * .78, s * .10, 3, mat)
    arch = [(-s * .30, 0, s * .30), (-s * .30, 0, s * .62), (-s * .20, 0, s * .82), (0, 0, s * .90), (s * .20, 0, s * .82), (s * .30, 0, s * .62), (s * .30, 0, s * .30)]
    g += k.tube(arch, s * .075, 10, "steel", 4)
    return g + k.disc(s * .10, "graphite", 14).at(0, -s * .211, s * .05) + k.quad(s * .07, s * .22, "graphite", 0, -s * .09).at(0, -s * .211, 0)


def key(s=.6, mat="brass", d=None):
    """Old-fashioned key lying in the front plane, bow at the top, bit at the bottom."""
    d = d or s * .09
    g = k.slab(k.circle2(s * .22, 26), d, d * .3, [k.circle2(s * .11, 20)], 2, mat).at(0, 0, s * .28)
    shank = [(-.045, .10), (.045, .10), (.045, -.24), (.19, -.24), (.19, -.31), (.11, -.31), (.11, -.37), (.19, -.37), (.19, -.45), (.045, -.45), (.045, -.50), (-.045, -.50)]
    return g + k.slab(scaled(shank, s), d, d * .2, seg=1, mat=mat)


def big_screw(l=.6, r=.07, mat="steel", drive="cross"):
    """Pan-head screw standing on its tip."""
    n, z0 = 7, l * .16
    prof = [(0, 0), (r * .5, z0 * .8)]
    pitch = (l * .86 - z0) / n
    for i in range(n):
        prof += [(r * .72, z0 + pitch * i), (r, z0 + pitch * (i + .45)), (r * .72, z0 + pitch * (i + .9))]
    g = k.lathe(prof + [(r * .72, l * .88)], 18, mat, sharp=40)
    g += k.lathe([(r * 1.2, l * .86), (r * 2.1, l * .88), (r * 2.15, l * .93), (r * 1.6, l), (0, l * 1.02)], 24, mat, edge=(1, 2), sharp=45)
    slot = k.quad(r * 2.4, r * .5, "graphite").face("top")
    return g + (slot + (slot.rz(90) if drive == "cross" else k.Geo())).at(0, 0, l * 1.018)


def mug(mat="bone", r=.30, h=.62, fill="toner", level=.86):
    """Straight mug standing on z=0, handle to the viewer's right."""
    g = k.lathe([(r * .90, 0), (r * .98, h * .04), (r, h * .12), (r, h * .97), (r * .96, h), (r * .88, h * .97), (r * .87, h * .3), (0, h * .28)], 36, mat, edge=(3, 4), sharp=50)
    g += k.disc(r * .885, fill, 32).face("top").at(0, 0, h * level)
    return g + k.tube([(r * .93, 0, h * .80), (r * 1.42, 0, h * .80), (r * 1.62, 0, h * .50), (r * 1.36, 0, h * .20), (r * .93, 0, h * .22)], r * .125, 12, mat, 5)


def steam(h=.42, mat="bone"):
    return waves(3, h, .16, .030, mat, .05)


def crumple(r=.18, seed=1, mat="paper"):
    """Balled-up sheet of paper: a faceted lump with creases."""
    g = k.sphere(r, 14, 9, mat)
    g = k.lumpy(k.lumpy(g, r * .42, 2.2 / r, seed), r * .22, 5 / r, seed + 7)
    p = g.pieces[0]
    return k.Geo([type(p)(p.co, p.faces, p.mats, p.edge, None, p.src, p.tag, 18.0)])


# ---------------------------------------------------------------- media
def bold_floppy(body="graphite", label="label", band="oxblood", shutter="steel", motif=None, d=.10):
    """3.5 inch disk with toy proportions: thick shell, big label, one motif. Centred, facing the front."""
    o = k.round2([(-.5, -.5), (.5, -.5), (.5, .40), (.40, .5), (-.5, .5)], .035, 3)
    g = k.slab(o, d, .022, seg=2, mat=body).at(0, d / 2, 0)
    f = -d / 2
    if label:
        g += k.slab(k.rect2(.82, .60, .03, 3, 0, .165), .010, .003, seg=1, mat=label, back=False).at(0, f, 0)
        if band:
            g += k.slab(k.rect2(.82, .085, .02, 2, 0, .4225), .014, .003, seg=1, mat=band, back=False).at(0, f, 0)
    if shutter:
        g += k.slab(k.rect2(.50, .275, .015, 2, -.02, -.355), .022, .006, [k.rect2(.12, .19, .008, 2, .10, -.355)], 1, shutter, False).at(0, f, 0)
        g += k.quad(.12, .19, "black_glass", .10, -.355).at(0, f, 0)
    g += k.quad(.065, .065, "black_glass", .43, -.43).at(0, f, 0)
    return g + (motif.at(0, f - .010, .135 if band else .165) if motif else k.Geo())


def bold_cd(face="steel", ring_mat="lavender", r=.5, art=None):
    """Compact disc with a printed face."""
    g = k.slab(k.circle2(r, 56), .035, .008, [k.circle2(r * .13, 24)], 1, face)
    g += k.slab(k.circle2(r * .36, 36), .006, .001, [k.circle2(r * .29, 36)], 1, ring_mat, False).at(0, -.035, 0)
    return g + (art.at(0, -.035, 0) if art else k.Geo())


def handset(l=1.0, mat="oxblood"):
    """Telephone handset in the front plane: ear and mouth cups pointing down, grip arched above them."""
    arch = [(-.42 * l, 0, .02 * l), (-.30 * l, 0, .115 * l), (0, 0, .155 * l), (.30 * l, 0, .115 * l), (.42 * l, 0, .02 * l)]
    g = k.sweep(k.rect2(.15 * l, .115 * l, .045 * l, 4), k.curve_pts(arch, 6), mat, up=(0, 0, 1), sharp=80)
    cup = k.lathe([(0, 0), (.115 * l, 0), (.135 * l, .02 * l), (.135 * l, .06 * l), (.105 * l, .15 * l), (.06 * l, .19 * l), (0, .20 * l)], 26, mat, edge=(1,))
    cup += k.lathe([(0, -.018 * l), (.09 * l, -.018 * l), (.10 * l, 0)], 22, "graphite")
    return g + k.Geo.join(cup.ry(s * 10).at(s * .40 * l, 0, -.10 * l) for s in (1, -1))


def flexi(body="graphite", label="label", motif=None, d=.045):
    """5.25 inch disk: thin square sleeve, hub hole, head slot, big label across the top half."""
    o = [(-.5, -.5), (-.05, -.5), (-.05, -.485), (.05, -.485), (.05, -.5), (.5, -.5), (.5, .20), (.465, .20), (.465, .30), (.5, .30), (.5, .5), (-.5, .5)]
    g = k.slab(o, d, .012, [k.circle2(.115, 28, 0, -.17)], 1, body).at(0, d / 2, 0)
    f = -d / 2
    g += k.cyl(.112, .012, 0, 28, "sepia").stand("front").at(0, .006, -.17) + k.slab(k.circle2(.135, 30, 0, -.17), .006, .001, [k.circle2(.108, 28, 0, -.17)], 1, "dark_steel", False).at(0, f, 0)
    g += k.poly(k.rect2(.075, .16, .036, 5, 0, -.385), "sepia", .001).at(0, f, 0)
    if label:
        g += k.slab(k.rect2(.88, .46, .025, 3, 0, .225), .010, .003, seg=1, mat=label, back=False).at(0, f, 0)
    return g + (motif.at(0, f - .010, .225) if motif else k.Geo())


def cassette(body="graphite", label="bone", band="oxblood", d=.15):
    """Compact cassette, centred, facing the front, with a wide tape window."""
    g = k.slab(k.rect2(1.08, .70, .05, 4), d, .025, seg=2, mat=body).at(0, d / 2, 0)
    f = -d / 2
    g += k.slab(k.round2([(-.36, -.35), (.36, -.35), (.31, -.19), (-.31, -.19)], .02, 2), .035, .010, seg=1, mat=body, back=False).at(0, f, 0)
    g += k.slab(k.rect2(.94, .46, .03, 3, 0, .06), .010, .003, seg=1, mat=label, back=False).at(0, f, 0) + k.slab(k.rect2(.94, .10, .02, 2, 0, .235), .014, .003, seg=1, mat=band, back=False).at(0, f, 0)
    g += k.slab(k.rect2(.60, .20, .09, 6, 0, .02), .016, .004, seg=1, mat="black_glass", back=False).at(0, f, 0)
    hub = k.slab(k.circle2(.072, 22), .014, .003, [k.gear2(.042, 6, .3)], 1, "bone", False)
    return g + k.Geo.join(hub.at(x, f - .016, .02) for x in (-.19, .19))
