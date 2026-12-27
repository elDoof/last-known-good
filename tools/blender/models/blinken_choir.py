"""BLINKEN CHOIR: twelve pilot lamps in good voice. Tonight's programme is a list of things that were switched off."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=22, el=8)
P = k.Pose(z=14, about=(0, 0, 0))
ROWS = ((4, .640, -.310, .335), (4, .900, -.090, .345), (3, 1.170, .110, .350))     # singers, height of the neck, depth, spacing
ROBES = ("oxblood", "bone", "oxblood", "graphite")


def build():
    m = k.Model("blinken_choir", "enemy")
    m.part("body", (0, .1, .1), pose=P).add(_stalls(), _reredos(), _stand())
    _singers(m)
    _soloist(m)
    m.marker("fx_cast", P((0, -.8, 1.2)))
    m.marker("fx_hit", P((0, -.4, .9)))
    return m


def _lancet(w, z0, zs, n=7, f=1.0):
    right = [(-w / 2 + w * math.cos(math.radians(a)), zs + w * math.sin(math.radians(a)) * f) for a in c.spread(0, 60, n)]
    return [(-w / 2, z0), (w / 2, z0)] + right + [(-x, z) for x, z in reversed(right[:-1])]


def _stalls():
    """Three steps in black glass, each with its own nosing. Mind the third."""
    g = k.Geo()
    for i, (y0, z, w) in enumerate(((-.52, .20, 1.56), (-.215, .46, 1.50), (.005, .73, 1.42))):
        g += k.box(w, .50 - y0, z - (0 if i else .0) - .02, .022, 2, "black_glass").at(0, (y0 + .50) / 2, z / 2 + .01)
        g += k.box(w + .01, .020, .026, .005, 1, "brass").at(0, y0 - .002, z - .012)
        g += c.lamps(17, 1, .080, .04, .0125, ("led_red", "oxblood", "oxblood", "graphite", "led_amber"), 5 + i).at(0, y0 - .001, z - .085)
    for s, side in ((1, "left"), (-1, "right")):          # bench ends
        o = k.round2([(-.50, .02), (.52, .02), (.52, .20), (.215, .46), (.205, .98), (.11, 1.06), (-.02, .98), (-.02, .80), (-.50, .80)], .035, 3)
        o = [(-x, z) for x, z in reversed(o)]
        e = k.slab(o, .055, .014, mat="bone").face("left").at(.795, 0, 0) + k.slab(k.circle2(.075, 18), .012, .003, mat="brass", back=False).face("left").at(.850, -.02, .62) + k.disc(.034, "led_red", 12, .013).face("left").at(.850, -.02, .62)
        g += e if s > 0 else e.mirror()
    return g


def _reredos():
    """The board. Every lamp on it means something, or meant something, or was spare."""
    w, y, zs = 1.44, .46, 1.065
    g = k.slab(_lancet(w, .05, zs, 8, .62), .075, .016, mat="graphite").at(0, y + .075, 0) + k.slab(_lancet(w - .14, .6, zs - .005, 8, .60), .020, 0, mat="black_glass", back=False).at(0, y, 0)
    pts = _lancet(w - .05, .60, zs, 8, .62)
    g += k.sweep(k.rect2(.070, .12, .014, 2), [(x, y - .005, z) for x, z in pts[1:] + pts[:1]], "bone", up=(0, -1, 0), sharp=35)
    rng = random.Random(4)
    for j in range(12):
        z = 1.20 + j * .058
        half = (w - .14) / 2 if z < zs else (w - .14) * math.cos(math.asin(min(1, (z - zs) / (.60 * (w - .14))))) - (w - .14) / 2
        n = int((half - .04) / .062)
        for i in range(-n, n + 1):
            if rng.random() < .80:
                g += k.disc(.0145, rng.choice(("led_red", "oxblood", "oxblood", "graphite", "led_red", "oxblood", "led_amber")), 6, .0215).at(i * .062, y, z)
    top = zs + (w - .05) * .866 * .62
    g += k.lathe([(.040, -.05), (.055, 0), (.050, .03), (.026, .05), (.008, .15), (0, .155)], 10, "bone", sharp=30).at(0, y + .02, top + .005) + k.sphere(.014, 8, 6, "led_red").at(0, y + .02, top + .165)
    back = k.vents(.70, .30, 6, "graphite").at(0, 0, 1.05) + k.label(.34, .20, "OUT OF SERVICE", bar="oxblood", lines=3).ry(-4).at(.05, 0, .70)
    return g + back.face("back").at(0, y + .075, 0)


def _face(r, mouth, tilt=0.0, wide=1.0):
    """Two shut eyes and an open mouth with the light on inside."""
    g = k.Geo()
    for s in (-1, 1):
        arc = [(s * r * .40 + r * .20 * math.cos(math.radians(t)), 0, r * .30 - r * .15 * abs(math.sin(math.radians(t)))) for t in (180, 225, 270, 315, 360)]
        g += k.tube(arc, r * .062, 5, "black_glass", 0)
    o = [(x * mouth * wide, z * mouth * 1.18) for x, z in k.circle2(1, 14)]
    g += (k.slab([(x * 1.32, z * 1.32) for x, z in o], .010, .003, mat="black_glass", back=False) + k.slab([(x * .86, z * .86) for x, z in o], .013, .002, mat="led_amber", back=False)).at(0, .004, -r * .30)
    return g.ry(tilt)


def _singer(i, r=.092):
    """Panel lamp, chromed collar, small robe. Neck at the origin."""
    cap = ("yellowed", "bone", "lavender", "bone", "yellowed", "teal")[i % 6]
    head = k.lathe([(r * .82, 0), (r * 1.14, .010), (r * 1.14, .040), (r * .98, .048)], 18, "brass" if i % 3 else "steel", sharp=45)
    head += k.lathe([(r * .98, .046), (r * 1.04, r * .95), (r * .98, r * 1.45), (r * .74, r * 1.90), (r * .36, r * 2.16), (0, r * 2.22)], 20, cap, sharp=80)
    mouth = (r * .23, r * .30, r * .19, r * .26)[i % 4]
    face = c.wrap(_face(r, mouth, (i * 37 % 13) - 6, (1, .8, 1.15)[i % 3]), r * 1.035).at(0, 0, r * 1.18)
    return head + face


def _robe(i, h=.20):
    mat = ROBES[i % 4]
    g = k.lathe([(.150, -h), (.142, -h * .55), (.105, -.045), (.060, -.008)], 14, mat, sharp=80)
    ruff = k.lathe([(.060, -.022), (.118, -.014), (.122, -.002), (.066, .008)], 16, "paper", sharp=50)
    leaf = k.box(.078, .008, .108, .002, 1, "paper") + k.Geo.join(k.quad(.052, .0045, "oxblood" if j == 0 else "graphite", 0, .032 - j * .017, .0050) for j in range(5))
    book = leaf.rz(-22).at(.037, 0, 0) + leaf.rz(22).at(-.037, 0, 0)   # a hymn sheet, folded so that the back row can cheat
    return g + ruff + (book.rot(x=-34).at(0, -.175, -.085) if i % 3 != 1 else k.Geo())


def _singers(m):
    n = 0
    for j, (count, z, y, dx) in enumerate(ROWS):
        for i in range(count):
            n += 1
            x = (i - (count - 1) / 2) * dx + (.03 if j == 1 else 0)
            turn = -x * 26 + 8
            m.parts["body"].add(_robe(n + j, z - (.20, .46, .73)[j] + .02 if j else .24).rz(turn).at(x, y, z))
            m.part(f"head_{n}", (x, y, z), "body", pose=P).add(_singer(n + j * 2, .096 - j * .003).rot(x=3 - j * 2, y=(n * 29 % 11) - 5).rz(turn).at(x, y, z))


def _stand():
    """Conductor's lectern. The conductor was a process."""
    g = k.lathe([(.075, 0), (.080, .01), (.050, .03), (.014, .045), (.012, .50)], 14, "brass", sharp=45)
    desk = k.slab(k.rect2(.30, .21, .015, 2), .014, .004, mat="black_glass") + k.slab(k.rect2(.24, .17, .003, 1), .004, 0, mat="paper", back=False).at(0, -.014, .006) + k.print_text("STATUS: ALL CLEAR", .019, "graphite").at(0, -.018, .066) + k.Geo.join(k.quad(.19 - (i % 2) * .05, .006, "graphite", 0, .032 - i * .022, .0192) for i in range(5))
    return (g + desk.face("back").rot(x=38).at(0, .01, .50)).at(-.50, -.64, 0).rz(0)


def _soloist(m):
    """Five damage, unaccompanied. The one in front has always wanted this."""
    x, y, z = .46, -.66, .40
    m.part("leg_solo", (x, y, 0), pose=P).add(k.lathe([(.165, 0), (.170, .012), (.170, .10), (.155, .115)], 20, "black_glass", sharp=45).at(x, y, 0), k.torus(.171, .008, 22, 5, "brass").at(x, y, .100), _robe(1, .285).rz(8).at(x, y, z))
    m.part("head_solo", (x, y, z), "leg_solo", pose=P).add(_singer(7, .104).rot(x=-9, y=-5).rz(8).at(x, y, z))
