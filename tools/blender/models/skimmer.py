"""Skimmer: a card terminal with a burglar's jumper and very long fingers. The card in its mouth is yours."""
import math

import kit as k

SHOT = dict(az=26, el=7)
P = k.Pose(x=13, y=-5, z=16, about=(0, 0, .62))
W, H, D, CZ = .60, .98, .22, 1.14
FY = -D / 2


def build():
    m = k.Model("skimmer", "enemy")
    m.part("body", (0, 0, .66), pose=P).add(_case(), _keypad(), _slot(), _swipe(), _roll())
    s = m.part("screen_face", (0, FY, CZ + .245), "body", pose=P)
    s.add(k.screen_glass(.42, .25, .018, "screen_amber", 8, .035).only("screen").at(0, FY - .012, CZ + .245))
    m.face("screen_face", "smug")
    _receipt(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.7, 1.0)))
    m.marker("fx_hit", P((0, -.2, 1.1)))
    return m


def _case():
    """Rental. Sixty a month, for ever."""
    o = k.round2([(-.25, -.49), (.25, -.49), (.285, -.30), (.265, -.02), (.30, .14), (.30, .43), (.24, .49), (-.24, .49), (-.30, .43), (-.30, .14), (-.265, -.02), (-.285, -.30)], .045, 3)
    g = k.slab(o, D, .040, mat="putty", seg=3).at(0, D / 2, CZ) + k.slab([(x * 1.012, z * 1.008) for x, z in o], .045, .012, mat="graphite").at(0, D / 2 + .012, CZ)
    g += k.slab(k.rect2(.50, .335, .04, 3), .020, .007, [k.rect2(.425, .255, .03, 3)], 2, "graphite", False).at(0, FY, CZ + .245) + k.led(.012, "led_amber").at(.20, FY - .018, CZ + .395) + k.led(.012, "led_red").at(.155, FY - .018, CZ + .395)
    g += k.print_text("APPROVED", .026, "putty_dark").at(-.10, FY - .020, CZ + .395)
    # battery door and a rental sticker behind
    g += k.slab(k.rect2(.40, .36, .03, 2), .014, .005, mat="graphite").face("back").at(0, D / 2 + .012, CZ - .06) + k.label(.26, .16, "IF FOUND, RUN", bar="oxblood", lines=2, seed=4).face("back").rot(y=4).at(0, D / 2 + .027, CZ - .06) + k.vents(.24, .08, 3, "graphite").face("back").at(0, D / 2 + .012, CZ + .28)
    return g


def _keypad():
    """The digits it needs are worn."""
    g = k.slab(k.rect2(.42, .285, .03, 2), .006, .002, mat="putty_dark", back=False).at(0, FY, CZ - .105)
    key = k.box(.092, .034, .046, .012, 1, "keycap", taper=(.92, .86))
    for r in range(4):
        for c in range(4):
            if (r, c) == (2, 1):
                continue
            mat = ("oxblood", "orange", "teal", "teal")[r] if c == 3 else ("yellowed" if (r, c) in ((0, 0), (1, 2)) else "keycap")
            g += key.mat(mat).at((c - 1.5) * .100, FY - .018, CZ - .010 - r * .064)
    return g + k.disc(.018, "black_glass", 10).at(-.05, FY - .006, CZ - .138)


def _slot():
    """Mouth. Insert, remove, regret."""
    z = CZ - .355
    g = k.slab(k.rect2(.44, .100, .045, 4), .030, .012, [k.rect2(.375, .034, .015, 2)], 2, "graphite", False).at(0, FY, z) + k.quad(.38, .040, "black_glass").at(0, FY - .002, z)
    card = k.slab(k.rect2(.31, .44, .025, 3), .012, .003, mat="card_stock") + k.quad(.25, .17, "teal", 0, .07, .0128) + k.poly([(-.10, 0), (.10, 0), (.0, .12)], "oxblood", .0138).at(0, 0, .0) + k.quad(.25, .13, "paper", 0, -.12, .0128)
    card += k.Geo.join(k.quad(.19 - .05 * i, .010, "graphite", -.02, -.085 - i * .028, .0138) for i in range(3)) + k.disc(.028, "brass", 12, .0138).at(-.105, 0, .185)
    return g + card.rx(62).rot(z=5).at(.02, FY - .115, z - .045)


def _swipe():
    """The stripe reader down the side, with an earlier customer still in it."""
    g = k.box(.055, .17, .74, .012, 2, "graphite").at(W / 2 + .010, .0, CZ + .03) + k.box(.060, .020, .76, 0, 1, "black_glass").at(W / 2 + .014, -.012, CZ + .03)
    card = k.slab(k.rect2(.34, .215, .018, 2), .010, .002, mat="lavender") + k.quad(.34, .040, "graphite", 0, .055, .0106) + k.quad(.05, .040, "gold_pin", -.10, -.015, .0106)
    return g + card.face("front").rot(y=-8).at(W / 2 + .115, -.006, CZ + .10) + k.Geo.join(k.quad(.030, .010, "led_amber", 0, .010 * i).face("left").at(W / 2 + .0375, .055, CZ - .20 + i * .030) for i in range(3))


def _roll():
    """Receipt printer. Also the hairstyle."""
    z = CZ + .49
    g = k.box(.40, .20, .07, .022, 2, "graphite").at(0, .01, z + .010) + k.cyl(.075, .30, .008, 18, "paper").stand("left").at(-.15, .035, z + .075) + k.quad(.32, .022, "black_glass").face("top").at(0, -.055, z + .046)
    return g + k.teeth(.30, 15, .014, .006, "steel", 0, 1).at(0, -.068, z + .044)


def _receipt(m):
    z = CZ + .525
    pts = [P(q) for q in ((0, -.045, z), (0, -.060, z + .10), (0, .0, z + .20), (.01, .12, z + .235), (.02, .22, z + .17), (.02, .245, z + .08), (.02, .20, z + .04))]
    m.part("cable_receipt", pts[0], "body").add(k.paper_strip(pts, .27, rows=2, holes=False, up=(0, -1, .1), sub=4, seed=3))


def _finger(l, bend, r=.017):
    """Three long bones along +Z, curling to -Y, brass at the tip."""
    g, base = k.Geo(), k.Pose()
    p, a = (0.0, 0.0), 0.0
    for i, f in enumerate((.42, .33, .25)):
        a += bend[i]
        q = (p[0] - l * f * math.sin(math.radians(a)), p[1] + l * f * math.cos(math.radians(a)))
        g += k.segment((0, p[0], p[1]), (0, q[0], q[1]), r * (1 - .14 * i), r * (.90 - .14 * i), "graphite" if i < 2 else "bone", "tube") + k.sphere(r * (1.12 - .14 * i), 8, 6, "steel").at(0, p[0], p[1])
        p = q
    return base(g) + k.sphere(r * .66, 8, 6, "bone").at(0, p[0], p[1])


def _long_hand(bends, l=.36, spread=15):
    """Piano hands. No piano has complained yet."""
    g = k.box(.13, .058, .13, .022, 2, "graphite", taper=(1.15, .9)).at(0, 0, .055) + k.cyl(.040, .03, .006, 10, "steel").at(0, 0, -.02)
    for i, b in enumerate(bends):
        g += _finger(l * (.90, 1.0, .98, .84)[i], b).rot(y=(i - 1.5) * spread).at((i - 1.5) * .034, 0, .115)
    return g + _finger(l * .66, (18, 24, 16), .018).rot(y=62).at(.062, -.01, .05)


def _sleeve(sh, el, wr):
    """Striped, obviously."""
    g, bands = k.Geo(), 0
    for a, b, r0, r1, n in ((sh, el, .064, .054, 5), (el, wr, .054, .042, 5)):
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            p, q = (tuple(a[j] + (b[j] - a[j]) * t for j in range(3)) for t in (t0, t1))
            ra, rb = r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1
            d = tuple(q[j] - p[j] for j in range(3))
            g += k.cyl(ra, math.dist(p, q), 0, 12, "cloth_dark" if bands % 2 else "bone", rb).aim(d).at(*p)
            bands += 1
        g += k.sphere(r1 * 1.02, 12, 8, "cloth_dark").at(*b)
    return g + k.sphere(.068, 12, 8, "cloth_dark").at(*sh)


def _arms(m):
    # near hand: reaching for the next one
    sh, el, wr = (.31, .02, 1.10), (.60, .14, .92), (.62, -.24, 1.08)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(_sleeve(sh, el, wr), _long_hand(((10, 24, 26), (2, 20, 26), (6, 26, 28), (16, 28, 26))).rot(x=48, z=-4).at(wr[0], wr[1] - .02, wr[2] + .01))
    # far hand: creeping up over its own shoulder
    sh, el, wr = (-.31, .02, 1.12), (-.62, .06, 1.14), (-.56, -.22, 1.38)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(_sleeve(sh, el, wr), _long_hand(((14, 26, 30), (6, 22, 28), (4, 26, 26), (12, 30, 28)), .33).mirror().rot(x=30, z=10).at(wr[0], wr[1] - .02, wr[2] + .02))


def _legs(m):
    """On tiptoe. It has never knowingly made a noise."""
    for name, s, knee, ank, yaw in (("leg_L", 1, (.24, -.30, .52), (.24, -.16, .19), 16), ("leg_R", -1, (-.18, -.02, .40), (-.19, .24, .19), -4)):
        hip = (s * .15, .02, .70)
        g = k.segment(hip, knee, .058, .048, "cloth_dark", "tube") + k.sphere(.050, 10, 7, "cloth_dark").at(*knee) + k.segment(knee, ank, .046, .034, "cloth_dark", "tube") + k.sphere(.064, 10, 7, "cloth_dark").at(*hip)
        foot = k.hull([(-.045, .05, .15), (.045, .05, .15), (-.038, .03, .20), (.038, .03, .20), (-.062, -.13, .035), (.062, -.13, .035), (-.050, -.22, .012), (.050, -.22, .012), (-.055, -.10, .0), (.055, -.10, .0), (-.040, -.20, .055), (.040, -.20, .055)], .012, 2, "graphite")
        foot += k.cyl(.042, .022, .005, 12, "bone").rot(x=12).at(0, .035, .185) + k.box(.10, .13, .014, .004, 1, "rubber").at(0, -.155, .007)
        m.part(name, hip).add(g + foot.rz(yaw).at(ank[0], ank[1] - .03, 0))
