"""Modem Banshee: 14,400 screams a second. Hair by the telephone exchange, gown by the metre."""
import math
import random

import kit as k
from models._mj import curly, floor, handset

SHOT = dict(az=22, el=6)
HEAD = k.Pose(x=-9, y=5, z=12, about=(0, .02, 1.22))
Z, FY = 1.42, -.24


def build():
    m = k.Model("modem_banshee", "enemy")
    m.part("body", (0, .04, .70)).add(_gown(), _bust())
    h = m.part("head", (0, .02, 1.20), "body", pose=HEAD)
    h.add(_face())
    _eyes(m)
    _hair(m)
    _arms(m)
    m.marker("fx_cast", (0, -.7, 1.38))
    m.marker("fx_hit", (0, -.35, 1.1))
    return m


def _gown():
    """Forty metres of extension lead, off the shoulder."""
    r, g = random.Random(5), k.lathe([(.36, .05), (.30, .35), (.19, .75), (.115, 1.02), (.10, 1.14)], 16, "cloth_dark", sharp=80).scale(1, .85, 1)
    skins = ("putty", "bone", "putty_dark", "ribbon", "putty", "bone", "teal", "putty", "putty_dark")
    for i in range(44):
        a = math.tau * i / 44 + r.uniform(-.05, .05)
        c, s, w = math.cos(a), math.sin(a) * .86, r.uniform(-.05, .05)
        long = r.choice((.50, .58, .66, .78))
        pts = [(c * .125, s * .125, 1.13), (c * .175, s * .175, .98), (c * (.25 + w), s * (.25 + w), .66), (c * (.37 - w), s * (.37 - w), .32), (c * (.46 + w), s * (.46 + w), .06), (c * long, s * long, .018), (c * (long + .06) + r.uniform(-.09, .09), s * (long + .06) + r.uniform(-.09, .09), .018)]
        g += k.tube(pts, .0215, 5, skins[i % 9], 2)
        if i % 5 == 0:
            e = pts[-1]
            g += k.rj45(.62, "bone").rz(math.degrees(a) + 90).at(e[0], e[1], .026)
    return floor(g, .003)


def _bust():
    """Collar: a wall socket and the wreath it was buried with."""
    g = k.cyl(.075, .16, .01, 14, "graphite").at(0, .01, 1.09) + k.Geo.join(k.torus(.085, .018, 16, 6, "rubber").at(0, .01, 1.12 + i * .035) for i in range(3))
    g += k.segment((-.24, .02, 1.04), (.24, .02, 1.04), .050, .050, "putty", "box")
    plate = k.slab(k.rect2(.15, .15, .02, 3), .020, .006, mat="bone", back=False) + k.quad(.055, .050, "black_glass", 0, .005, .0205) + k.quad(.030, .014, "black_glass", 0, .036, .0205) + k.screws(.13, .010, .010, "brass", skip=(0, 1)).at(0, -.020, 0)
    return g + plate.at(0, -.175, .985)


def _face():
    """External modem, front panel forward, lights on, nobody connected."""
    w, h = .62, .56
    g = k.slab(k.round2([(-.25, -.30), (.25, -.30), (.31, -.10), (.31, .25), (-.31, .25), (-.31, -.10)], .045, 4), .40, .030, [k.circle2(.158, 26, 0, -.115)], 2, "putty", False).at(0, FY + .40, Z)
    g += k.slab(k.round2([(-.235, -.285), (.235, -.285), (.292, -.095), (.292, .235), (-.292, .235), (-.292, -.095)], .04, 3), .014, .005, [k.circle2(.170, 26, 0, -.115)], 1, "graphite", False).at(0, FY, Z)
    # the mouth is the speaker, and the speaker is a cone going in
    throat = k.lathe([(.185, .000), (.182, .026), (.160, .030), (.150, .004), (.085, -.10), (.045, -.125), (0, -.130)], 26, "rubber", edge=(1,), sharp=45).stand("front") + k.torus(.152, .016, 26, 6, "graphite").rx(90).at(0, -.012, 0)
    throat += k.Geo.join(k.ringcyl(r, r - .006, .004, .001, 22, "oxblood", True).stand("front").at(0, y, 0) for r, y in ((.128, .046), (.105, .074))) + k.dome(.045, .022, 14, 3, "oxblood", False).stand("front").at(0, .118, 0)
    throat += k.teeth(.19, 5, .050, .022, "bone", .30, 2).at(0, -.016, -.140) + k.teeth(.21, 6, .055, .022, "bone", .30, 5).rx(180).at(0, -.016, .142)
    g += throat.at(0, FY - .012, Z - .115)
    # status lights, all of them bad
    for i, (c, t) in enumerate((("led_red", "TX"), ("led_red", "RX"), ("led_amber", "CD"), ("graphite", "OK"))):
        x = (i - 1.5) * .125
        g += k.quad(.040, .014, c, x, .206, .0155).at(0, FY, Z) + k.print_text(t, .024, "label", lift=.0155).at(x, FY, Z + .180)
    g += k.box(.62, .36, .05, .018, 2, "graphite").at(0, FY + .22, Z + .262) + k.label(.20, .12, "14.4 k", bar="orange", lines=1, seed=2).face("left").at(.312, .0, Z + .06)
    back = k.round2([(-.25, -.30), (.25, -.30), (.31, -.10), (.31, .25), (-.31, .25), (-.31, -.10)], .045, 4)
    g += k.slab(k.inset2(back, .006), .014, .005, mat="putty_dark", back=False).face("back").at(0, FY + .390, Z)
    rear = k.dsub(25, 1.0).at(-.10, 0, .02) + k.din(5, .03).at(.12, 0, .02) + k.label(.24, .10, "LINE", lines=1, seed=5).at(0, 0, -.12)
    return g + rear.face("back").at(0, FY + .404, Z)


def _eyes(m):
    """Wide, slanted, and online since 1994."""
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .158, FY - .014, Z + .105)
        out = k.round2([(-.095, -.030), (.040, -.062), (.095, .010), (.075, .052), (-.060, .040)], .020, 3)
        g = k.slab(out, .020, .006, mat="led_red", back=False) + k.slab(out, .028, .004, [k.inset2(out, .012)], 1, "graphite", False) + k.disc(.021, "black_glass", 12, .0215).at(-.012, 0, -.006)
        brow = k.box(.21, .030, .026, .008, 1, "graphite").ry(24).at(.005, -.018, .068)
        m.part(name, at, "head", pose=HEAD).add(((g + brow) if s > 0 else (g + brow).mirror()).at(*at))


def _hair(m):
    """Curly cords, blown back by the volume. Three still have somebody on the line."""
    spec = (("tail_hair_L", ((.24, .02, 1.70), (.50, .10, 1.81), (.72, .22, 1.70), (.80, .26, 1.40), (.74, .24, 1.18)), True),
            ("tail_hair_R", ((-.24, .02, 1.70), (-.52, .06, 1.82), (-.78, .16, 1.73), (-.90, .20, 1.50), (-.86, .18, 1.26)), True),
            ("tail_hair_B", ((.02, .10, 1.72), (.06, .30, 1.80), (.10, .56, 1.70), (.10, .64, 1.46), (.08, .60, 1.20)), True))
    for i, (name, pts, phone) in enumerate(spec):
        p = m.part(name, HEAD(pts[0]), "head")
        g = curly(pts, .046, 24, .0125, ("graphite", "graphite", "graphite")[i], 6, 4)
        if phone:
            e = pts[-1]
            g += handset(.44, ("oxblood", "putty", "graphite")[i]).ry(82 if e[0] > 0 else -82).rz((20, -14, 70)[i]).at(e[0], e[1], e[2] - .16)
        p.add(g.rot(-9, 5, 12, about=(0, .02, 1.22)))
    top = k.Geo()
    for x, y, dx, dz, c in ((-.14, .04, -.26, .16, "graphite"), (.12, .02, .20, .17, "graphite"), (-.02, .06, -.06, .20, "graphite"), (.20, .10, .36, .16, "putty_dark"), (-.22, .10, -.40, .12, "putty_dark")):
        top += curly([(x, y, 1.70), (x + dx * .35, y + .02, 1.70 + dz * .8), (x + dx, y + .14, 1.70 + dz), (x + dx * 1.35, y + .26, 1.70 + dz * .55)], .034, 13, .010, c, 6, 4)
    m.parts["head"].add(top)


def _arms(m):
    """Reaching for anyone who might pick up."""
    for name, s, el, wr in (("arm_L", 1, (.50, -.06, .92), (.66, -.44, 1.06)), ("arm_R", -1, (-.56, -.08, 1.12), (-.70, -.40, 1.36))):
        sh = (s * .25, .02, 1.04)
        g = k.limb([sh, el, wr], .030, .80, "bone", "graphite", "brass", axis="y")
        for f, (dx, dz) in enumerate(((-.075, .085), (-.028, .125), (.026, .120), (.078, .070))):
            a = (wr[0] + dx * .5, wr[1] - .035, wr[2] + dz * .3)
            b = (wr[0] + dx * 1.15, wr[1] - .115, wr[2] + dz * .95)
            c = (wr[0] + dx * 1.35, wr[1] - .215, wr[2] + dz * .80)
            g += k.tube([a, b, c], .0135, 5, "bone", 0) + k.box(.022, .055, .010, .002, 1, "gold_pin").at(c[0], c[1] - .020, c[2])
        g += k.box(.10, .06, .085, .02, 2, "graphite").at(wr[0], wr[1] - .015, wr[2] + .010)
        for j in range(4):  # rags of cable from the forearm
            t = .15 + j * .24
            q = [el[i] + (wr[i] - el[i]) * t for i in range(3)]
            g += k.tube([(q[0], q[1], q[2] - .02), (q[0] + s * .02, q[1] + .02, q[2] - .13), (q[0] - s * .01, q[1] + .03, q[2] - .24 - .05 * (j % 2))], .013, 5, ("putty", "teal", "bone", "putty_dark")[j], 2)
        m.part(name, sh, "body").add(g)
