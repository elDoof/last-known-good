"""GARBAGE COLLECTOR: the politest thing in the building. Please do not get up. It can work around you."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=24, el=6, lens=62)
P = k.Pose(x=6, z=12, about=(0, 0, .3))
HEAD = (0, -.10, 1.90)


def build():
    m = k.Model("garbage_collector", "elite")
    m.part("body", (0, .02, .5), pose=P).add(_canister(), _coat(), _belly(), _back())
    _head(m)
    _wand(m)
    _hat(m)
    _wheels(m)
    m.marker("fx_cast", P((.5, -1.3, .6)))
    m.marker("fx_hit", P((0, -.7, 1.1)))
    return m


def _profile():
    return [(.40, .24), (.60, .27), (.66, .36), (.68, .62), (.665, .90), (.60, 1.14), (.47, 1.34), (.30, 1.46), (.20, 1.50)]


# ---------------------------------------------------------------- body
def _canister():
    """Industrial, 1974, two careful owners."""
    g = k.lathe(_profile(), 44, "black_glass", sharp=60, edge=(1, 2))
    g = c.paint(g, "bone", lambda x, y, z: z > .40 and abs(math.atan2(x, -y)) < .46 + max(0, z - .95) * .30)    # shirt front
    g += k.torus(.685, .045, 44, 8, "rubber").at(0, 0, .335) + k.torus(.683, .014, 44, 6, "brass").at(0, 0, .52)
    return g + k.lathe([(.215, 1.44), (.235, 1.47), (.225, 1.55), (.19, 1.57)], 26, "paper", sharp=50, edge=(1, 2)) + k.gooseneck([(0, 0, 1.50), (0, -.02, 1.60), (0, -.05, 1.70)], .11, "graphite", 4)


def _r(z):
    p = _profile()
    for (ra, a), (rb, b) in zip(p, p[1:]):
        if a <= z <= b:
            return ra + (rb - ra) * (z - a) / (b - a)
    return .2


def _coat():
    """Tailcoat, bow tie, three studs. Standards."""
    g = k.Geo()
    for s in (-1, 1):                                    # lapels follow the edge of the shirt
        pts = []
        for z in c.spread(.98, 1.40, 7):
            a, r = s * (.50 + max(0, z - .95) * .30), _r(z) + .012
            pts.append((math.sin(a) * r, -math.cos(a) * r, z))
        g += k.sweep(k.rect2(.13, .022, .008, 1), pts, "graphite", up=(0, -1, .5), size=lambda f: (1.15 - .55 * abs(f - .35), 1), sharp=50)
    for z in (1.10, 1.22):
        g += k.dome(.022, .016, 10, 3, "brass", base=False).stand("front").rot(x=-24).at(0, -_r(z) - .001, z)
    wing = k.hull([(.02, 0, -.03), (.02, 0, .03), (.19, .02, -.095), (.19, .02, .095), (.02, -.045, -.025), (.02, -.045, .025), (.18, -.04, -.08), (.18, -.04, .08)], .018, 2, "oxblood")
    g += (wing.both() + k.box(.065, .07, .075, .018, 2, "oxblood").at(0, -.028, 0)).at(0, -.275, 1.465)
    hanky = k.hull([(-.05, 0, 0), (.05, 0, 0), (.045, 0, .07), (-.01, 0, .11), (-.05, 0, .06), (0, -.02, .03)], .006, 1, "paper")
    g += hanky.rot(x=-24, z=42).at(.395, -.43, 1.12) + k.label(.20, .11, "HOW DO YOU DO", bar="teal", lines=1).rot(x=-10, z=62).at(.590, -.300, .98)
    return g


def _belly():
    """The bag window. Everything in there was yours, briefly."""
    z, y = .74, -.655
    g = k.slab(k.circle2(.335, 32), .02, 0, mat="card_stock", back=False).at(0, y + .06, z) + k.torus(.335, .040, 36, 8, "brass").stand("front").at(0, y + .005, z)
    g += k.ring(k.bolt(.018, .012, "dark_steel").stand("front").at(0, 0, .335), 8, "y", 22).at(0, y - .034, z)
    for i, (x, dz, ry, rx, rz, mat) in enumerate(((-.14, -.10, 24, 10, 12, "oxblood"), (.12, -.13, -31, -8, -14, "teal"), (-.02, .02, -8, 14, 6, "oxblood"), (.17, .07, 38, 6, -20, "teal"), (-.17, .10, -50, -10, 16, "oxblood"))):
        q = k.slab(k.rect2(.17, .245, .014, 1), .010, .003, mat="putty") + k.quad(.135, .10, mat, 0, .045, .0105) + k.quad(.135, .06, "paper", 0, -.065, .0105)
        g += q.rot(x=rx, y=ry, z=rz).at(x, y - .005 - (i % 3) * .018, z + dz)
    for x, dz, r in ((.02, -.22, .062), (-.09, -.235, .050), (.13, -.215, .048), (.03, .18, .045)):
        g += k.lumpy(k.sphere(r, 9, 6, "paper"), r * .34, 24, int(x * 90) + 9).at(x, y - .035, z + dz)
    return g + k.dome(.318, .135, 28, 5, "glass", base=False).stand("front").at(0, y - .008, z)


def _back():
    """Coat tails, exhaust, and a cord it keeps very neatly."""
    g = k.vents(.40, .26, 6, "graphite").face("back").at(0, .655, .82)
    for s in (-1, 1):
        g += k.hull([(s * .05, .66, .78), (s * .34, .58, .78), (s * .08, .86, .16), (s * .34, .80, .18), (s * .05, .69, .78), (s * .34, .61, .78), (s * .08, .89, .16), (s * .34, .83, .18)], .012, 1, "graphite")
    g += k.Geo.join(k.torus(.12 - i * .004, .016, 22, 6, "rubber").stand("back").at(0, .70 + i * .028, 1.12) for i in range(3)) + k.cyl(.05, .13, .01, 14, "brass").stand("back").at(0, .60, 1.12)
    return g + k.plug(.030, .10, "graphite", "gold_pin", 2).rot(x=-160).at(.12, .75, 1.02)


# ---------------------------------------------------------------- head
def _head(m):
    x, y, z = HEAD
    h = m.part("head", (0, -.04, 1.66), "body", pose=P)
    h.add(k.lathe([(.18, z - .24), (.255, z - .21), (.285, z - .10), (.285, z + .08), (.255, z + .20), (.17, z + .285), (.07, z + .315), (0, z + .32)], 34, "bone", sharp=60).at(x, y, 0), k.torus(.287, .012, 34, 6, "brass").at(x, y, z + .085))
    h.add(k.lathe([(.05, z + .30), (.055, z + .33), (.03, z + .35), (0, z + .352)], 12, "brass", sharp=50).at(x, y, 0))
    for side, s in (("left", 1), ("right", -1)):          # motor vents, or sideburns
        h.add(k.vents(.13, .16, 5, "bone").face(side).at(x + s * .283, y + .05, z - .02))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        a = s * 24
        e = k.lathe([(.040, -.03), (.082, -.02), (.090, .012), (.080, .024), (.070, .012)], 20, "graphite", sharp=45).stand("front") + k.dome(.070, .026, 18, 4, "led_white", base=False).stand("front").at(0, -.008, 0) + k.dome(.026, .012, 12, 3, "black_glass", base=False).stand("front").at(.010, -.032, -.014)
        e += c.lid(.080, .074, 14, s * -7, "putty", 20).at(0, .004, 0)
        at = (x + math.sin(math.radians(a)) * .282, y - math.cos(math.radians(a)) * .282, z + .035)
        m.part(name, at, "head", pose=P).add(e.rz(a).at(*at))
        brow = k.hull([(-.07, 0, -.004), (.07, 0, -.004), (-.05, 0, .022), (.05, 0, .022), (0, -.03, .012)], .008, 1, "sepia")
        h.add(brow.ry(s * 14).rz(a).at(x + math.sin(math.radians(a)) * .256, y - math.cos(math.radians(a)) * .256, z + .168))
    # moustache: the good floor brush
    mz = z - .115
    bar = c.wrap(k.box(.40, .075, .055, .020, 2, "graphite").at(0, -.03, mz), .285)
    wisps = k.Geo.join(c.wrap(k.box(.030, .050, .13 - .045 * abs(u) ** 1.5, .004, 1, "sepia" if i % 2 else "card_stock", taper=(1, .8)).rot(x=180).ry(-u * 30).at(u * .205, -.040, mz - .070 + abs(u) * .012), .285) for i, u in enumerate(c.spread(-1, 1, 15)))
    h.add((bar + wisps).at(x, y, 0))
    j = m.part("jaw", (x, y - .20, z - .20), "head", pose=P)
    j.add(k.lathe([(.074, 0), (.092, .02), (.092, .07), (.074, .09)], 20, "dark_steel", sharp=40, edge=(1, 2)).aim((.10, -1, -.95)).at(x, y - .200, z - .215))   # hose collar, tucked under the moustache


# ---------------------------------------------------------------- arms and hose
def _sleeve(sh, el, wr):
    """Dress sleeve with a cuff and a link."""
    d = [b - a for a, b in zip(el, wr)]
    g = k.joint(.115, .17, "black_glass", "brass", "y").at(*sh) + k.segment(sh, el, .088, .080, "graphite", "tube") + k.sphere(.084, 14, 9, "graphite").at(*el) + k.segment(el, [e + v * .82 for e, v in zip(el, d)], .080, .088, "graphite", "tube")
    cuff = k.lathe([(.060, 0), (.072, .008), (.072, .070), (.058, .078)], 16, "paper", sharp=50)
    return g + cuff.aim(tuple(d)).at(*[e + v * .80 for e, v in zip(el, d)])


def _wand(m):
    """One more, if you have finished with it."""
    sh, el, wr = (.55, -.02, 1.24), (.94, .02, .98), (.86, -.50, .96)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(_sleeve(sh, el, wr), k.hand(.20, "grip", "paper", "bone").mirror().aim((0, -.55, .70)).at(*wr))
    top, tip = (.80, -.44, 1.28), (.92, -1.10, .300)
    a.add(k.segment(top, tip, .036, .036, "steel", "tube"), k.lathe([(.046, 0), (.050, .02), (.050, .10), (.040, .12)], 14, "graphite", sharp=40).aim(tuple(b - q for q, b in zip(top, tip))).at(.829, -.60, 1.042))
    head = k.hull([(x * .27, yy, z) for x in (-1, 1) for yy, z in ((-.10, .0), (.10, .0), (-.10, .055), (.09, .075))], .022, 2, "graphite") + k.box(.20, .10, .07, .02, 2, "dark_steel").at(0, .02, .085) + k.box(.54, .020, .03, .004, 1, "sepia").at(0, -.112, .010) + k.box(.40, .012, .016, .003, 1, "led_amber").at(0, -.112, .045)
    brush = head.rz(12).at(.935, -1.17, .178)
    card = k.slab(k.rect2(.27, .39, .024, 2), .016, .005, mat="putty") + k.quad(.215, .16, "oxblood", 0, .075, .0165) + k.quad(.215, .11, "paper", 0, -.105, .0165)
    a.add(brush, card.face("top").rot(x=24, z=30).at(.965, -1.40, .245))
    hose = [(0, -.36, 1.68), (.10, -.62, 1.46), (.34, -.80, 1.20), (.62, -.74, 1.16), (.77, -.52, 1.30), top]
    m.part("cable_hose", (0, -.36, 1.68), "body", pose=P).add(k.gooseneck(hose, .062, "graphite", 40))


def _hat(m):
    """After you."""
    sh, el, wr = (-.55, -.02, 1.24), (-.98, .02, 1.46), (-.84, -.20, 2.00)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(_sleeve(sh, el, wr), k.hand(.20, "grip", "paper", "bone").aim((.15, -.25, 1)).at(*wr))
    hat = k.lathe([(.30, .035), (.345, .060), (.350, .078), (.335, .078), (.245, .035), (.235, .05), (.238, .16), (.215, .27), (.14, .335), (0, .35)], 34, ["black_glass"] * 4 + ["oxblood", "oxblood"] + ["black_glass"] * 3, sharp=60) + k.disc(.232, "oxblood", 24, .034).face("bottom").at(0, 0, .069)
    a.add(hat.scale(1, 1.12, 1).rot(x=-10, y=-24).at(-.76, -.36, 2.17))


def _wheels(m):
    for i, (x, y) in enumerate(((.40, -.34), (-.40, -.34), (.40, .38), (-.40, .38))):
        m.part(f"leg_{i + 1}", (x, y, .26)).add(k.caster(.25, .095, "dark_steel").at(x, y, 0))
