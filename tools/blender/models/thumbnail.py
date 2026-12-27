"""THUMBNAIL: a very surprised face. Nothing in it is ever that surprising. Fourteen seconds, mostly introduction."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=22, el=6)
W, H, D, CZ = .98, .68, .12, .72
P = k.Pose(x=4, y=-5, z=12, about=(0, 0, .35))


def build():
    m = k.Model("thumbnail", "minion")
    m.part("body", (0, 0, .4), pose=P).add(_frame(), _burst(), _bar(), _back())
    _face(m)
    _arrow(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.6, .75)))
    m.marker("fx_hit", P((0, -.2, .7)))
    return m


def _frame():
    y = D / 2
    g = k.slab(k.rect2(W, H, .055, 4), D, .018, [k.rect2(W - .11, H - .11, .030, 3)], 2, "bone").at(0, y, CZ)
    return g + k.slab(k.rect2(W - .09, H - .09, .03, 2), .05, .004, mat="graphite").at(0, y - .01, CZ)


def _burst():
    """Speed lines. Nothing is moving."""
    w, h, y = W - .115, H - .115, D / 2 - .060
    g, cx, cz = k.quad(w, h, "yellowed", 0, CZ, .0008).at(0, y, 0), .04, CZ - .02
    clip = lambda p: (max(-w / 2, min(w / 2, p[0])), max(CZ - h / 2, min(CZ + h / 2, p[1])))
    for i in range(11):
        a = math.tau * i / 11 + .1
        g += k.poly([(cx, cz)] + [clip((cx + math.cos(a + d) * 1.2, cz + math.sin(a + d) * 1.2)) for d in (-.14, .14)], "paper", .0020).at(0, y, 0) if abs(math.cos(a)) > .02 else k.Geo()
    return g


def _bar():
    """Watched a third of the way. Everybody leaves at the same moment."""
    y, z = -D / 2, CZ - H / 2 + .080
    g = k.box(W - .11, .020, .030, .006, 1, "putty_dark").at(0, y + .020, z) + k.box((W - .11) * .33, .026, .032, .006, 1, "led_red").at(-(W - .11) * .335, y + .016, z) + k.sphere(.028, 12, 8, "oxblood").at(-(W - .11) * .17, y + .010, z)
    tag = k.slab(k.rect2(.155, .078, .012, 2), .016, .004, mat="black_glass", back=False) + k.print_text("0:14", .052, "paper").at(0, -.016, 0)
    return g + tag.at(W / 2 - .150, y + .004, z + .072)


def _back():
    g = k.label(.46, .20, "RECOMMENDED", bar="orange", lines=3, seed=3).face("back").rot(y=4).at(-.08, D / 2 + .001, CZ + .08) + k.vents(.30, .10, 4, "bone").face("back").at(.12, D / 2, CZ - .17)
    return g


def _face(m):
    """Take nineteen. This was the calm one."""
    y, x0, z0 = -.030, .045, CZ - .005
    head = k.hull([(u * .185, y - .02, z0 + v * .235) for u, v in k.circle2(1, 14)] + [(u * .135, y - .125, z0 + v * .185) for u, v in k.circle2(1, 14)] + [(u * .17, y + .05, z0 + v * .21) for u, v in k.circle2(1, 10)], .022, 2, "bone")
    hair = k.hull([(-.178, y, z0 + .10), (.178, y, z0 + .10), (-.185, y + .05, z0 + .08), (.185, y + .05, z0 + .08), (-.13, y - .085, z0 + .185), (.13, y - .085, z0 + .185), (-.10, y + .02, z0 + .245), (.10, y + .02, z0 + .245)], .020, 2, "rust")
    for i, (x, zz, l, r, lean, curl) in enumerate(((-.120, .170, .13, .048, -34, 40), (-.062, .200, .16, .054, -10, 46), (.004, .212, .185, .058, 12, 52), (.072, .200, .165, .054, 30, 52), (.130, .165, .13, .046, 50, 44))):   # a quiff with a sponsor
        hair += k.claw(l, r, curl, "rust", 9).ry(lean).at(x, y - .055 + .012 * (i % 2), z0 + zz)
    h = m.part("head", (x0, 0, z0 - .16), "body", pose=P)
    h.add(head.at(x0, 0, 0), hair.at(x0, 0, 0))
    o = lambda a, b: [(u * a, v * b) for u, v in k.circle2(1, 20)]
    fy = y - .138
    throat = [(.066 * math.cos(math.radians(a)), .080 * math.sin(math.radians(a))) for a in range(0, 181, 20)] + [(-.058, -.088), (-.040, -.118), (.040, -.118), (.058, -.088)]
    mouth = k.slab(throat, .092, .003, mat="black_glass").at(0, .080, 0) + k.slab(o(.040, .034), .020, .004, mat="oxblood", back=False).at(0, -.002, -.052) + k.box(.070, .020, .022, .007, 1, "paper").at(0, -.010, .056)
    h.add(mouth.at(x0, fy, z0 - .110))
    chin = k.hull([(s * w, yy, zz) for s in (-1, 1) for w, yy, zz in ((.090, -.020, -.158), (.058, -.018, -.226), (.108, .064, -.150), (.074, .070, -.244))], .016, 2, "bone") + k.box(.064, .018, .022, .006, 1, "paper").at(0, -.010, -.148)
    m.part("jaw", (x0, fy + .075, z0 - .262), "head", pose=P).add(chin.at(x0, fy, z0))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (x0 + s * .076, fy + .004, z0 + .060)
        e = k.dome(.062, .034, 20, 4, "paper", base=False).stand("front") + k.torus(.062, .006, 20, 5, "graphite").stand("front") + k.dome(.021, .012, 12, 3, "black_glass", base=False).stand("front").at(-.006, -.031, .004)
        m.part(name, at, "head", pose=P).add(e.at(*at))
        h.add(k.box(.088, .022, .020, .008, 1, "rust").ry(-s * 20).at(x0 + s * .084, fy - .006, z0 + .154))


def _arrow(m):
    """Pointing at the thing you were already looking at."""
    root = (-W / 2 + .03, -.06, CZ + H / 2 - .04)
    a = m.part("antenna_arrow", root, "body", pose=P)
    pts = k.curve_pts([(-W / 2 - .03, -.10, CZ + .47), (-W / 2 + .13, -.20, CZ + .465), (-W / 2 + .235, -.225, CZ + .335), (-W / 2 + .265, -.225, CZ + .225)], 5)
    shaft = k.sweep(k.rect2(.066, .034, .010, 1), pts, "orange", up=(0, -1, 0), sharp=45)
    tip = k.slab(k.round2([(-.088, 0), (.088, 0), (0, -.135)], .012, 2), .036, .010, mat="orange").ry(-12).at(-W / 2 + .265, -.207, CZ + .245)
    ring = k.torus(.098, .015, 28, 7, "orange").scale(1.12, .92, 1).stand("front").ry(-9).at(-W / 2 + .288, -.075, CZ - .015)
    a.add(shaft, tip, k.box(.05, .10, .05, .010, 1, "graphite").at(-W / 2 + .035, -.055, CZ + H / 2 - .01), k.segment((-W / 2 + .035, -.09, CZ + H / 2), (-W / 2 + .03, -.13, CZ + .46), .016, .014, "graphite", "tube"))
    m.parts["body"].add(ring, k.sphere(.028, 12, 8, "teal").at(-W / 2 + .288, -.020, CZ - .015))


def _arms(m):
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        sh, el, wr = (s * (W / 2 - .01), 0, CZ - .10), (s * (W / 2 + .115), -.14, CZ - .29), (.045 + s * .275, -.235, CZ - .165)
        m.part(name, sh, "body", pose=P).add(c.arm([sh, el, wr], s, .024, "open", .125, "paper", "bone", aim=(-s * .34, -.05, 1), roll=-s * 62, cap="brass"))


def _legs(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip, knee, ank = (s * .20, 0, .40), (s * .27, -.07, .24), (s * .24, .0, .085)
        m.part(name, hip).add(k.limb([hip, knee, ank], .028, .9, "graphite", "graphite", "brass"), k.foot(.125, .215, .075, "orange", "paper").rz(s * 14).at(ank[0], ank[1] - .015, 0))
