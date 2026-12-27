"""Guestbook Ghost: a bedsheet, a lectern, and a very old guestbook. It only wanted somebody to sign."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=24, el=8)
P = k.Pose(x=7, y=4, z=12, about=(0, 0, .5))


def build():
    m = k.Model("guestbook_ghost", "enemy")
    body = m.part("body", (0, .05, .55), pose=P)
    body.add(_sheet(), _veil())
    _lectern(m)
    _face(m)
    _book(m)
    _sleeves(m)
    m.marker("fx_cast", P((0, -.8, 1.15)))
    m.marker("fx_hit", P((0, -.35, 1.2)))
    return m


RINGS = [(.082, .67, .60, .11, 0, .13), (.19, .62, .56, .105, 0, .12), (.36, .56, .50, .085, 0, .10), (.52, .47, .42, .075, 0, .07), (.78, .37, .33, .055, 0, .04), (1.05, .315, .28, .035, 0, .02),
         (1.30, .30, .265, .022, 0, 0), (1.46, .285, .258, .012, 0, -.01), (1.58, .262, .242, .006, 0, -.015), (1.68, .225, .212, .003, 0, -.012), (1.76, .175, .168, 0, 0, -.006),
         (1.815, .118, .115, 0, 0, 0), (1.845, .058, .058, 0, 0, 0), (1.853, .012, .012, 0, 0, 0)]


def _sheet():
    """Single-bed size, laundered many times."""
    g = c.cloth(RINGS[3:], 9, 64, "paper", 0, .4, .22)
    g = c.paint(g, "lavender", lambda x, y, z: 1.13 < z < 1.24)
    patch = k.slab(k.rect2(.13, .12, .01, 1), .006, .002, mat="lavender", back=False)
    patch += k.Geo.join(k.quad(.024, .005, "oxblood", x, z, .0068) for x, z in ((-.03, .052), (.02, .052), (-.03, -.052), (.02, -.052)))
    tag = k.label(.10, .07, "HOT WASH", lines=1).face("back").rot(z=8).at(.05, .335, .92)
    return g + patch.ry(12).rot(x=-8, z=24).at(.135, -.232, 1.30) + tag


def _veil():
    """Below the knee the sheet has faded into dots. You can see the furniture through it."""
    return c.dither([(z, rx, ry, a, x, y) for z, rx, ry, a, x, y in RINGS[:4]], 64, 7, 9, .4, ("paper", "paper", "paper", "lavender"), .009, 3, (1.0, .5, .5, .25))


def _lectern(m):
    """The stand it has been attached to since opening day."""
    post = k.lathe([(.05, .16), (.075, .19), (.045, .25), (.040, .55), (.062, .62), (.040, .68), (.036, .95)], 16, "sepia", sharp=40)
    m.parts["body"].add(post)
    for i, name in enumerate(("leg_1", "leg_2", "leg_3")):
        a = math.radians(-90 + i * 120)
        d = (math.cos(a), math.sin(a))
        g = k.sweep(k.rect2(.045, .07, .012, 2), k.curve_pts([(d[0] * .03, d[1] * .03, .24), (d[0] * .16, d[1] * .16, .22), (d[0] * .28, d[1] * .28, .09), (d[0] * .40, d[1] * .40, .045)], 4), "sepia", up=(0, 0, 1))
        m.part(name, (d[0] * .05, d[1] * .05, .22)).add(g, k.sphere(.045, 12, 8, "brass").at(d[0] * .41, d[1] * .41, .045))


def _face(m):
    """Three holes cut with kitchen scissors, and somebody still in there."""
    h = m.part("head", (0, 0, 1.30), "body", pose=P)
    oval = lambda w, hh: [(x * w, z * hh) for x, z in k.circle2(1, 18)]
    y = -.252
    mouth = k.slab(oval(.043, .062), .012, .003, mat="black_glass", back=False).rot(x=8).at(.0, y - .012, 1.36)
    h.add(mouth)
    for name, x, w, hh, r in (("eye_L", .092, .052, .082, -8), ("eye_R", -.092, .050, .076, 10)):
        at = (x, y + .030, 1.525)
        e = k.slab(oval(w, hh), .030, .004, mat="black_glass", back=False).ry(r) + k.slab(k.rect2(.024, .040, .010, 2), .034, .002, mat="led_white", back=False).at(0, 0, -.012)
        m.part(name, at, "head", pose=P).add(e.rot(x=-6, z=x * 130).at(*at))


def _leaf(w, h, s, seed):
    """One side of the open book: page block bowed away from the spine, with guests on it."""
    n = 7
    prof = [(w * i / n, -.020 - .062 * math.sin(math.pi * min(1, i / n * 1.25)) * (1 - .35 * i / n)) for i in range(n + 1)]
    front = [(x, y) for x, y in prof]
    outline = front + [(w, .012), (0, .012)]
    g = k.loft([([(x, y) for x, y in outline], (0, 0, -h / 2)), ([(x, y) for x, y in outline], (0, 0, h / 2))], "paper", sharp=30)

    def on(u):
        f = max(0, min(n - 1e-6, u / w * n))
        i = int(f)
        return prof[i][1] + (prof[i + 1][1] - prof[i][1]) * (f - i)
    rng = random.Random(seed)
    for j in range(6):
        z = h * .33 - j * h * .125
        x = w * .12
        while x < w * .84:
            l = min(rng.uniform(.10, .24) * w, w * .88 - x)
            y0, y1 = on(x), on(x + l)
            seg = k.quad((l * l + (y1 - y0) ** 2) ** .5, h * .022, ("graphite", "graphite", "oxblood", "teal")[rng.randrange(4)], lift=.002)
            g += seg.rot(z=math.degrees(math.atan2(y1 - y0, l))).at(x + l / 2, (y0 + y1) / 2, z + rng.uniform(-.004, .004))
            x += l + w * .035
    return g if s > 0 else g.mirror()


def _book(m):
    """Held out, open, at a hopeful angle."""
    at = (0, -.52, 1.02)
    T = k.Pose(x=-24, about=at)
    b = m.part("float_book", (0, -.40, 1.02), "body", pose=P)
    w, h = .40, .50
    cover = k.slab(k.rect2(w + .03, h + .05, .02, 2), .022, .006, mat="lavender")
    g = k.Geo()
    for s in (-1, 1):
        side = cover.at(s * (w + .03) / 2, .036, 0) + _leaf(w, h, s, 11 + s)
        side += k.box(.05, .035, .05, .006, 1, "brass").at(s * (w + .01), .022, h / 2 + .005) + k.box(.05, .035, .05, .006, 1, "brass").at(s * (w + .01), .022, -h / 2 - .005)
        g += side.rot(z=-s * 13)
    g += k.cyl(.034, h + .05, .008, 14, "lavender").at(0, .045, -h / 2 - .025)
    g += k.print_text("WAS HERE", .062, "oxblood").rot(z=-6, y=-7).at(.20, -.118, -.175) + k.sweep(k.rect2(.035, .004), [(0, -.03, h / 2), (.015, -.05, .0), (.01, -.06, -h / 2), (.03, -.05, -h / 2 - .14)], "oxblood", up=(0, -1, 0))
    title = k.print_text("GUESTS", .085, "paper").face("back").at(.21, .06, .12) + k.quad(.24, .008, "paper", .0, .0).face("back").at(.21, .0595, .05)
    b.add(T((g + title.rot(z=-13)).at(*at)))


def _sleeves(m):
    """Arms it only has while the sheet remembers them."""
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        sh = (s * .22, -.02, 1.34)
        path = [sh, (s * .42, -.12, 1.24), (s * .52, -.30, 1.06), (s * (.40 if s > 0 else .46), -.52, .98 if s > 0 else 1.12)]
        a = m.part(name, sh, "body", pose=P)
        a.add(c.sleeve(path, .115, .085, .30, "paper"))
        w = path[-1]
        if s > 0:
            a.add(k.lumpy(k.sphere(.062, 12, 8, "paper", .9), .02, 12, 2).at(w[0], w[1] - .02, w[2] - .01))
        else:
            pen = k.lathe([(0, 0), (.006, .02), (.013, .05), (.013, .20), (.008, .23)], 8, ["steel", "brass", "graphite", "graphite"], sharp=50)
            feather = k.slab(k.round2([(0, .17), (.055, .28), (.075, .46), (.045, .64), (.0, .56), (-.030, .40), (-.022, .26)], .02, 3), .008, .003, mat="bone")
            feather += k.quad(.006, .40, "sepia", .008, .38, .0095)
            a.add(k.lumpy(k.sphere(.060, 12, 8, "paper", .9), .02, 12, 4).at(w[0], w[1] - .02, w[2] - .01), (pen + feather).rot(x=10, y=-24).at(w[0] + .035, w[1] - .085, w[2] - .12))
            beads = k.curve_pts([(w[0], w[1] - .04, w[2] - .04), (-.56, -.46, .82), (-.40, -.40, .66), (-.20, -.36, .74)], 6)
            a.add(k.Geo.join(k.sphere(.011, 6, 4, "steel").at(*p) for p in beads))
