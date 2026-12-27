"""TAPE ANGEL: remembers every fight and prefers the beginning. Mind the gown. It is most of 1978."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=22, el=6)
P = k.Pose(x=3, z=10, about=(0, 0, .2))
REELS = (("reel_L", 1, .395, 1.47, .82, 24), ("reel_R", -1, .345, 1.50, .55, -6))


def build():
    m = k.Model("tape_angel", "enemy")
    m.part("body", (0, .02, .7), pose=P).add(_deck(), _shoulders(), _train())
    _gown(m)
    _head(m)
    _wings(m)
    _arms(m)
    m.marker("fx_cast", P((0, -.6, 1.3)))
    m.marker("fx_hit", P((0, -.25, 1.15)))
    return m


def _deck():
    """The part of her that still plays: heads, capstan, counter. Rewind is the only key with any wear."""
    prof = [(.165, .80), (.185, .84), (.170, .98), (.195, 1.14), (.225, 1.28), (.215, 1.37), (.14, 1.43), (.075, 1.455)]
    g = k.lathe(prof, 30, "bone", sharp=60).scale(1, .80, 1)
    plate = k.slab(k.round2([(-.105, -.17), (.105, -.17), (.135, .13), (-.135, .13)], .03, 3), .030, .008, mat="black_glass", back=False)
    tri = lambda x: k.slab([(x - .032, 0), (x + .026, -.036), (x + .026, .036)], .008, .002, mat="led_amber", back=False)
    plate += (tri(-.032) + tri(.036)).at(0, -.030, .052) + k.sevenseg("000", .040, "led_red").at(0, -.026, -.030) + k.Geo.join(k.cyl(.011, .035, .003, 10, m).stand("front").at(x, -.028, -.105) for x, m in ((-.055, "steel"), (0, "brass"), (.055, "steel")))
    g += plate.rot(x=6).at(0, -.150, 1.195)
    g += k.lathe([(.200, .775), (.215, .79), (.215, .825), (.195, .84)], 30, "brass", sharp=50, edge=(1, 2)).scale(1, .82, 1)
    return g + k.vents(.17, .16, 5, "bone").face("back").rot(x=-5).at(0, .158, 1.16) + k.label(.12, .06, "SIDE A", lines=1).face("back").rot(x=8).at(0, .142, .98)


def _shoulders():
    g = k.Geo()
    for s in (-1, 1):
        g += k.sphere(.075, 14, 9, "bone").at(s * .215, 0, 1.335) + k.segment((s * .10, .13, 1.33), (s * .40, .165, 1.45), .024, .018, "brass", "tube")
    return g + k.gooseneck([(0, 0, 1.42), (0, -.01, 1.48), (0, -.02, 1.54)], .036, "brass", 4)


def _gown(m):
    """Ribbons of quarter-inch, brown side out."""
    g = m.part("tail_gown", (0, 0, .86), "body", pose=P)
    rng = random.Random(6)
    core = c.cloth([(.16, .30, .27, .10), (.40, .245, .215, .08), (.65, .195, .165, .05), (.82, .172, .14, .0)], 8, 40, "toner", 0, .5, .3)
    for i in range(22):
        a = math.tau * i / 22 + rng.uniform(-.08, .08)
        d, l = (math.cos(a), math.sin(a)), rng.uniform(.82, 1.25)
        flare = (.44 + rng.uniform(-.05, .08)) * l
        w = .17
        pts = [(d[0] * w, d[1] * w * .82, .84), (d[0] * .215, d[1] * .185, .66), (d[0] * flare * .68, d[1] * flare * .64, .36), (d[0] * flare, d[1] * flare * .95, .110), (d[0] * (flare + .10), d[1] * (flare + .09), .060)]
        if i % 3 == 0:
            pts += [(d[0] * (flare + .17) - d[1] * .05, d[1] * (flare + .16) + d[0] * .05, .085)]
        g.add(k.sweep(k.rect2(.062, .005), k.curve_pts(pts, 4), ("oxblood", "graphite", "oxblood", "sepia")[i % 4], up=(d[0], d[1], .35), sharp=60))
    g.add(core)


def _train():
    """What fell off the reel."""
    pts = [(.10, .20, .80), (.24, .40, .42), (.40, .55, .06), (.62, .56, .030), (.76, .38, .034), (.66, .20, .042), (.52, .30, .050), (.60, .48, .058)]
    return k.sweep(k.rect2(.050, .005), k.curve_pts(pts, 5), "oxblood", up=(.3, 1, .3), sharp=60)


def _head(m):
    """Smooth, calm and slightly behind the conversation."""
    at = (0, -.025, 1.685)
    h = m.part("head", (0, -.01, 1.53), "body", pose=P)
    face = k.lathe([(0, -.165), (.050, -.155), (.092, -.110), (.125, -.02), (.128, .06), (.100, .135), (.050, .175), (0, .185)], 28, "bone", sharp=80).scale(1, .92, 1).at(*at)
    h.add(face, k.box(.012, .012, .085, .004, 1, "brass").at(0, -.140, 1.690), c.wrap(k.slab(k.round2([(-.028, -.004), (0, -.011), (.028, -.004), (0, .005)], .003, 1), .010, .002, mat="oxblood", back=False), .108).at(0, -.022, 1.602))
    for s in (-1, 1):
        h.add(k.cyl(.052, .030, .008, 18, "brass").stand("left" if s > 0 else "right").at(s * .112, -.02, 1.70), k.disc(.030, "oxblood", 14, .0005).face("left" if s > 0 else "right").at(s * .143, -.02, 1.70))
    for name, s in (("eye_L", 1), ("eye_R", -1)):         # closed, mostly
        arc = [(s * .054 + .036 * math.cos(math.radians(t)), .004 - .012 * abs(math.sin(math.radians(t)))) for t in range(180, 361, 30)]
        eye = c.wrap(k.tube([(x, 0, z) for x, z in arc], .0072, 6, "led_amber", 0).at(0, -.004, 0), .120).at(0, -.025, 1.715)
        brow = [(s * .054 - .04, 0, .016), (s * .054, 0, .028), (s * .054 + .04, 0, .016)]
        m.part(name, (s * .054, -.13, 1.715), "head", pose=P).add(eye, c.wrap(k.tube(brow, .004, 5, "sepia", 3).at(0, -.002, 0), .121).at(0, -.025, 1.72))
    # halo: an empty reel, tilted the way they always are
    o = m.part("reel_halo", (0, .045, 1.895), "head", rot=(-74, 0, 0), pose=P)
    o.add_local(k.torus(.165, .010, 32, 6, "brass").stand("front") + k.torus(.050, .007, 18, 5, "brass").stand("front") + k.ring(k.box(.012, .008, .115, .002, 1, "brass").at(0, 0, .108), 3, "y"))
    h.add(k.tube([(0, .085, 1.74), (0, .135, 1.82), (0, .075, 1.890)], .006, 6, "brass", 3))


def _wings(m):
    """Seven inches and ten and a half. The set was never matched."""
    body = m.parts["body"]
    for name, s, r, z, fill, yaw in REELS:
        at = (s * (.215 + r), .150, z)
        m.part(name, at, "body", rot=(0, 0, yaw), pose=P).add_local(k.tape_reel(r, .055, fill, "bone" if s > 0 else "steel", "oxblood", 3))
        body.add(k.cyl(.030, .10, .006, 12, "brass").stand("front").rz(yaw).at(at[0], at[1] + .035, at[2]), k.segment((s * .20, .15, 1.40), (at[0], at[1] + .045, at[2]), .022, .018, "dark_steel", "box"))
        feathers = m.part(f"tail_feathers_{name[-1]}", at, "body", pose=P)
        for i, a in enumerate((62, 40, 18, -4, -26, -48, -70)):  # loose ends, fanned like primaries
            t, l = math.radians(a), (.20, .27, .33, .36, .34, .29, .22)[i] * r / .37
            d = (s * math.cos(t), math.sin(t))
            root = (d[0] * r * .96, .012, d[1] * r * .96)
            pts = [root, (root[0] + d[0] * l * .5, .035, root[2] + d[1] * l * .5 + .012), (root[0] + d[0] * l * .9, .055, root[2] + d[1] * l * .85 - .035), (root[0] + d[0] * l, .058, root[2] + d[1] * l * .95 - .10)]
            feathers.add(k.sweep(k.rect2(.070, .006, .002, 1), k.curve_pts(pts, 4), ("oxblood", "sepia")[i % 2], up=(0, -1, 0), size=lambda f: (1 - .45 * f, 1), sharp=60).rz(yaw).at(at[0], at[1] + .02, at[2]))
        path = [(s * .09, -.185, 1.105), (s * .20, -.10, 1.20), (at[0] - s * r * .30, at[1] - .03, z - r * fill * .92)]
        body.add(k.sweep(k.rect2(.042, .004), k.curve_pts(path, 5), "oxblood", up=(0, 0, 1), sharp=60))


def _arms(m):
    """Open, in case you would like to start again."""
    for name, s, wr, aim, roll in (("arm_L", 1, (.36, -.42, 1.12), (.30, -1, .28), 180), ("arm_R", -1, (-.38, -.36, 1.20), (-.35, -.8, .55), 170)):
        sh, el = (s * .225, -.01, 1.33), (s * .37, -.10, 1.06)
        m.part(name, sh, "body", pose=P).add(c.arm([sh, el, wr], s, .034, "open", .120, "bone", "brass", "bone", "brass", aim=aim, roll=roll, joint="brass", fingers=4))
