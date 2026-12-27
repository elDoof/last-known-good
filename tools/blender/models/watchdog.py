"""WATCHDOG: counts down from three and bites whatever has stopped responding. It would love to be wrong about you."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=38, el=7)
P = k.Pose(z=8, about=(0, 0, 0))
HEAD = (0, -.565, 1.180)


def build():
    m = k.Model("watchdog", "enemy")
    m.part("body", (0, .05, .78), pose=P).add(_trunk(), _neck())
    _head(m)
    _legs(m)
    _tail(m)
    _tag(m)
    m.marker("fx_cast", P((0, -.95, 1.12)))
    m.marker("fx_hit", P((0, -.45, .85)))
    return m


def _trunk():
    """Deep chest, no lunch. The ribs are heatsink."""
    secs = [(.115, .115, -.43, .87), (.175, .215, -.33, .835), (.180, .235, -.14, .815), (.150, .185, .08, .845), (.118, .135, .26, .885), (.135, .150, .40, .885), (.105, .110, .50, .870)]
    ring = lambda a, b: [(x * a, z * b) for x, z in k.circle2(1, 22)]
    g = k.loft([(ring(a, b), (0, z, -y)) for a, b, y, z in secs], "graphite", sharp=80).rot(x=90)
    for i in range(8):                                   # ribs
        y = -.325 + i * .070
        f = max(0, min(1, (y + .33) / .55))
        a, b, z = .186 - .042 * f, .238 - .078 * f, .822 + .040 * f
        g += k.sweep(k.rect2(.018, .030, .005, 1), [(math.cos(t) * a, y, z + math.sin(t) * b) for t in c.spread(-math.pi * .30, math.pi * 1.30, 17)], "steel", up=(0, -1, 0), sharp=50)
    spine = [k.box(.070, .050, .055, .014, 1, "bone", taper=(.7, .8)).at(0, -.36 + i * .085, 1.060 - abs(i - 2) * .010 - max(0, i - 5) * .012) for i in range(11)]
    g += k.Geo.join(spine)
    sat = k.slab(k.round2([(-.21, -.115), (.21, -.115), (.21, .125), (-.21, .125)], .03, 3), .028, .009, mat="oxblood") + k.print_text("WATCHDOG", .052, "paper").at(0, -.028, .045) + k.print_text("DO NOT PET", .032, "paper").at(0, -.028, -.012) + c.lamps(7, 1, .046, .03, .0115, ("led_red", "graphite", "led_red"), 3).at(0, -.0285, -.070)
    for s, side in ((1, "left"), (-1, "right")):
        g += sat.rot(x=-9).face(side).at(s * .172, -.02, .895)
    return g + (k.joint(.085, .075, "graphite", "brass").at(.170, -.30, .82) + k.joint(.095, .070, "graphite", "brass").at(.135, .38, .88)).both()


def _neck():
    g = k.gooseneck([(0, -.36, .93), (0, -.46, 1.02), (0, -.505, 1.10)], .082, "graphite", 7)
    collar = k.lathe([(.108, 0), (.114, .008), (.114, .052), (.108, .060)], 24, "oxblood", sharp=50) + k.ring(k.lathe([(.016, 0), (.012, .02), (0, .045)], 8, "steel", sharp=60).stand("front").at(0, -.110, .030), 9, "z", 20)
    return g + collar.rot(x=36).at(0, -.405, .945) + k.cable((.03, -.30, 1.02), (.02, -.44, 1.16), .012, .02, a_dir=(.10, 0, .10), b_dir=(.10, .06, .02), mat="yellowed", seg=6, n=8)


# ---------------------------------------------------------------- head
def _head(m):
    """Three. Two. It is watching your hands."""
    x, y, z = HEAD
    h = m.part("head", (0, -.48, 1.09), "body", pose=P)
    T = k.Pose(x=4, z=17, about=(0, -.49, 1.10))
    skull = k.box(.30, .27, .285, .035, 3, "bone", taper=(.92, .9)).at(x, y, z) + k.box(.315, .10, .30, .030, 2, "graphite").at(x, y + .10, z)
    fy = y - .132
    skull += k.sevenseg("3", .175, "led_red", pad=.12).rot(x=-3).at(x, fy - .002, z + .032)
    skull += k.vents(.13, .13, 5, "bone").face("left").rot(y=-3).at(x + .146, y - .02, z + .02) + k.vents(.13, .13, 5, "bone").face("right").rot(y=3).at(x - .146, y - .02, z + .02)
    # snout: upper jaw, a pressed-steel shroud
    snout = k.hull([(sx * w, yy, zz) for sx in (-1, 1) for w, yy, zz in ((.105, fy + .06, z - .075), (.115, fy + .06, z - .150), (.062, fy - .220, z - .090), (.074, fy - .225, z - .148))], .018, 2, "bone")
    nose = k.box(.076, .045, .050, .016, 2, "black_glass").at(0, fy - .238, z - .090)
    teeth = k.Geo()
    for s in (-1, 1):
        teeth += k.teeth(.21, 6, .036, .016, "paper", .3, 3).rot(x=180).rz(s * 80).at(s * .080, fy - .100, z - .150) + k.cyl(.014, .062, .002, 7, "paper", r2=.003).rot(x=180).at(s * .058, fy - .212, z - .146)
    h.add(T(skull + snout + nose + teeth))
    for s, name in ((1, "L"), (-1, "R")):                # ears: two relays, one always up
        up = 0 if s > 0 else 24
        ear = k.hull([(-.050, -.018, 0), (.050, -.018, 0), (-.050, .022, 0), (.050, .022, 0), (.012, .0, .205), (-.012, .004, .195)], .010, 1, "graphite") + k.poly([(-.030, .014), (.030, .014), (.004, .150)], "oxblood", .0195)
        h.add(T(ear.rot(x=up, y=s * 14, z=s * 14).at(s * .098, y + .06, z + .130)))
        e = k.slab(k.rect2(.058, .022, .009, 2), .014, .003, mat="led_amber", back=False)
        # eyes sit low, either side of the bridge
        m.part(f"eye_{name}", T((s * .094, fy - .030, z - .078)), "head", pose=P).add(T((e + k.box(.080, .024, .018, .006, 1, "graphite").at(0, -.006, .020)).ry(s * 16).rz(s * 26).at(s * .102, fy - .022, z - .066)))
    root = T((0, fy + .070, z - .160))
    j = m.part("jaw", root, "head", pose=P)
    low = k.hull([(sx * w, yy, zz) for sx in (-1, 1) for w, yy, zz in ((.090, fy + .060, z - .168), (.088, fy + .060, z - .215), (.050, fy - .205, z - .186), (.054, fy - .200, z - .222))], .014, 2, "graphite")
    for s in (-1, 1):
        low += k.teeth(.18, 5, .032, .014, "paper", .3, 5).rz(s * 80).at(s * .060, fy - .085, z - .184)
    low += k.box(.060, .19, .014, .006, 1, "oxblood").at(0, fy - .080, z - .172)
    j.add(T(low.rot(x=13, about=(0, fy + .07, z - .16))))


# ---------------------------------------------------------------- legs
def _legs(m):
    """Pointing. The front paw is up because something moved."""
    spec = (("leg_FL", 1, (.170, -.30, .82), (.185, -.20, .52), (.182, -.29, .092), 0),
            ("leg_FR", -1, (-.170, -.30, .82), (-.190, -.42, .60), (-.185, -.40, .335), 1),
            ("leg_BL", 1, (.135, .38, .88), (.175, .27, .56), (.170, .50, .32), 2),
            ("leg_BR", -1, (-.135, .38, .88), (-.175, .19, .58), (-.170, .40, .31), 2))
    for name, s, hip, knee, ank, kind in spec:
        l = m.part(name, P(hip))
        g = k.segment(hip, knee, .062, .036, "bone", "box") + k.joint(.044, .070, "graphite", "brass").at(*knee)
        if kind == 2:                                    # hock and pastern
            foot = (ank[0], ank[1] - .06, .075)
            g += k.segment(knee, ank, .036, .026, "graphite", "piston") + k.joint(.034, .058, "graphite", "brass").at(*ank) + k.segment(ank, foot, .026, .024, "bone", "box")
        else:
            foot = (ank[0], ank[1], ank[2] - .03) if kind == 0 else (ank[0], ank[1] + .035, ank[2] - .075)
            g += k.segment(knee, ank, .036, .026, "graphite", "piston") + k.joint(.032, .056, "graphite", "brass").at(*ank)
        paw = k.box(.095, .130, .058, .020, 2, "graphite", taper=(.86, .80)).at(0, -.030, .034) + k.box(.092, .126, .014, .004, 1, "rubber").at(0, -.030, .007) + k.Geo.join(k.cyl(.011, .040, .002, 6, "steel", r2=.003).stand("front").rot(x=14).at((i - 1) * .029, -.088, .026) for i in range(3))
        l.add(P(g + (paw.rot(x=-34) if kind == 1 else paw).at(foot[0], foot[1], 0 if kind != 1 else foot[2] - .060)))


def _tail(m):
    """Receives, mostly."""
    root = (0, .50, .915)
    t = m.part("tail_antenna", root, "body", pose=P)
    t.add(k.spring(.028, .13, 6, .006, "steel", 9).rot(x=-38).at(*root), k.cyl(.036, .03, .008, 12, "graphite").rot(x=-38).at(root[0], root[1] - .01, root[2] - .012))
    d = (0, math.sin(math.radians(38)), math.cos(math.radians(38)))
    p = tuple(a + b * .125 for a, b in zip(root, d))
    t.add(k.tube([p, (0, p[1] + .10, p[2] + .17), (0, p[1] + .13, p[2] + .36), (0, p[1] + .09, p[2] + .50)], .0095, 7, "steel", 5), k.sphere(.026, 12, 8, "led_red").at(0, p[1] + .088, p[2] + .515))


def _tag(m):
    at = (0, -.505, .885)
    t = m.part("antenna_tag", at, "body", pose=P)
    tag = k.slab(k.circle2(.068, 22), .012, .004, mat="brass") + k.print_text("GOOD", .034, "graphite").at(0, -.012, .014) + k.print_text("DOG", .034, "graphite").at(0, -.012, -.024)
    t.add(k.torus(.016, .004, 10, 5, "steel").stand("left").at(0, at[1], at[2] - .012), tag.rot(x=10).at(0, at[1] - .008, at[2] - .092))
