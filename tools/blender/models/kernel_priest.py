"""KERNEL PRIEST: ring zero, black glass, very little patience. Every task is a prayer until it stands up."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=24, el=7)
P = k.Pose(x=3, z=12, about=(0, 0, .1))
HZ = 1.405                                               # centre of the head


def build():
    m = k.Model("kernel_priest", "enemy")
    m.part("body", (0, .02, .3), pose=P).add(_rack(), _vestments(), _stole(), _neck())
    _head(m)
    _halo(m)
    _crozier(m)
    _palm(m)
    for i, (x, y) in enumerate(((.19, -.15), (-.19, -.15), (.19, .19), (-.19, .19))):
        m.part(f"leg_{i + 1}", (x, y, .1), pose=P).add(k.cyl(.040, .07, .012, 12, "rubber").at(x, y, 0) + k.cyl(.018, .06, .003, 8, "steel").at(x, y, .06))
    m.marker("fx_cast", P((-.4, -.6, 1.5)))
    m.marker("fx_hit", P((0, -.3, .9)))
    return m


def _rack():
    """A narrow cabinet, blessed and never patched."""
    g = k.box(.52, .48, 1.04, .022, 2, "graphite").at(0, .02, .63) + k.box(.57, .53, .07, .02, 2, "bone").at(0, .02, .135) + k.box(.56, .52, .05, .016, 2, "bone").at(0, .02, 1.155)
    y = -.222
    g += k.slab(k.rect2(.43, .90, .016, 2), .014, .004, mat="black_glass", back=False).at(0, y, .62)
    for j in range(6):                                   # the congregation
        z = .245 + j * .105
        g += k.box(.39, .012, .082, .006, 1, "dark_steel" if j % 2 else "black_glass").at(0, y - .016, z) + c.lamps(8, 2, .026, .026, .0072, ("led_red", "oxblood", "oxblood", "led_red", "graphite"), 30 + j).at(-.07, y - .022, z) + k.quad(.09, .010, "bone", .125, z + .012, .0232).at(0, y, 0)
    for s, side in ((1, "left"), (-1, "right")):
        g += k.vents(.30, .30, 7, "graphite").face(side).at(s * .26, .03, .42)
    return g + k.vents(.32, .50, 9, "graphite").face("back").at(0, .26, .52) + k.cable((.08, .27, .30), (.30, .52, .03), .022, a_dir=(0, .2, -.05), b_dir=(-.12, -.05, .08), mat="oxblood", seg=7, n=9)


def _vestments():
    """Chasuble in bone, orphrey in red. The hem is cut for maintenance access."""
    rings = [(.655, .435, .385, .050, 0, .02), (.75, .425, .375, .046, 0, .02), (.92, .395, .335, .036, 0, .02), (1.06, .350, .285, .020, 0, .02), (1.16, .265, .220, .008, 0, .015), (1.215, .150, .140, 0, 0, .005)]
    g = c.cloth(rings, 10, 60, "bone", .035, .3, .45)
    return c.paint(g, "oxblood", lambda x, y, z: z < .722 or abs(math.atan2(x, -y)) < .16 or abs(math.atan2(x, y)) < .16)


def _stole():
    """Two ends of a process tree."""
    g = k.Geo()
    for s in (-1, 1):
        path = [(s * .100, -.185, 1.205), (s * .150, -.292, 1.13), (s * .165, -.372, .96), (s * .172, -.420, .74), (s * .174, -.425, .50)]
        g += k.sweep(k.rect2(.092, .012, .003, 1), k.curve_pts(path, 4), "black_glass", up=(0, -1, .3), sharp=50)
        for i, z in enumerate((.90, .80, .70, .60)):
            y = -.392 - (.95 - z) * .10 if z > .72 else -.434
            g += k.led(.010, "led_red" if (i + s) % 3 else "led_amber", "brass").at(s * .171, y, z)
        g += k.Geo.join(k.box(.010, .010, .055, 0, 1, "brass").at(s * .174 + (i - 2) * .019, -.425, .475) for i in range(5))
    sign = k.slab(k.circle2(.062, 22), .020, .005, [k.circle2(.040, 18)], 1, "brass", False) + k.box(.014, .012, .10, .002, 1, "brass").ry(28).at(0, -.008, 0)
    return g + sign.rot(x=-14).at(0, -.352, 1.00)


def _neck():
    return k.lathe([(.13, 1.19), (.145, 1.215), (.135, 1.265), (.115, 1.27)], 22, "black_glass", sharp=50) + k.quad(.05, .04, "paper", lift=.002).at(0, -.139, 1.238) + k.gooseneck([(0, 0, 1.24), (0, -.01, 1.29), (0, -.02, 1.34)], .062, "graphite", 3)


# ---------------------------------------------------------------- head
def _head(m):
    """Two rack units of authority under a finned mitre."""
    h = m.part("head", (0, -.01, 1.29), "body", pose=P)
    y = -.215
    h.add(k.box(.42, .36, .165, .018, 2, "bone").at(0, -.03, HZ), k.slab(k.rect2(.385, .128, .012, 2), .012, .003, mat="black_glass", back=False).at(0, y + .006, HZ), (k.box(.035, .02, .165, .005, 1, "dark_steel").at(.226, y + .02, HZ) + k.screw(.009, "brass").at(.226, y + .01, HZ + .05) + k.screw(.009, "brass").at(.226, y + .01, HZ - .05)).both())
    h.add(k.Geo.join(k.quad(.010, .036 - abs(i - 4) * .004, "putty", (i - 4) * .020, HZ - .040, .0008).at(0, y - .006, 0) for i in range(9)))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .098, y - .004, HZ + .018)
        m.part(name, at, "head", pose=P).add((k.slab(k.rect2(.110, .036, .012, 2), .012, .003, [k.rect2(.096, .022, .007, 1)], 1, "dark_steel", False) + k.slab(k.rect2(.092, .020, .007, 2), .010, .003, mat="led_red", back=False)).ry(s * 13).at(*at))
    # mitre: a heatsink that was ordained
    o = [(-.150, 0), (.150, 0), (.178, .135), (.150, .265), (.075, .375), (0, .425), (-.075, .375), (-.150, .265), (-.178, .135)]
    fins = k.Geo()
    for i in range(7):
        t = abs(i - 3)
        fins += k.slab([(x * (1 - .05 * t), z * (1 - .07 * t)) for x, z in o], .018, .005, seg=1, mat="bone" if i == 0 else "steel").at(0, -.135 + i * .043, 0)
    band = k.box(.325, .305, .055, .010, 1, "brass").at(0, -.015, .020)
    # the sign of his faith: the power symbol
    front = k.torus(.082, .013, 26, 6, "brass", arc=286).rot(z=127).stand("front").at(0, -.006, .185)
    front += k.slab(k.rect2(.026, .118, .010, 2, 0, .245), .014, .004, mat="brass", back=False)
    h.add((fins + band + front.at(0, -.1535, .012)).at(0, -.02, HZ + .080))
    lappets = k.sweep(k.rect2(.052, .008), k.curve_pts([(.055, .15, HZ + .09), (.060, .200, HZ - .02), (.065, .200, HZ - .22)], 4), "oxblood", up=(0, 1, 0))
    h.add(lappets.both())


def _halo(m):
    """Sixteen process lights. One is always about to go out."""
    at = (0, .205, HZ + .115)
    r = m.part("reel_halo", at, "body", pose=P)
    g = k.torus(.305, .013, 36, 6, "brass").stand("front") + k.ring(k.led(.017, "led_red", "brass").at(0, -.010, .305), 14, "y") + k.ring(k.box(.010, .010, .055, 0, 1, "brass").at(0, 0, .335), 14, "y", 13)
    r.add_local(g)
    m.parts["body"].add(k.box(.024, .024, .36, .005, 1, "dark_steel").at(0, .235, 1.36), k.cyl(.030, .03, .006, 12, "dark_steel").stand("front").at(0, .245, HZ + .115))


# ---------------------------------------------------------------- arms
def _crozier(m):
    sh, el, wr = (-.27, -.02, 1.09), (-.46, -.12, .86), (-.44, -.38, .98)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(c.sleeve([sh, (-.38, -.05, .98), el, (-.45, -.28, .925)], .095, .100, .30, "bone"), k.torus(.074, .012, 16, 5, "oxblood").aim((.02, -.85, .35)).at(-.450, -.275, .925), c.arm([el, wr], -1, .032, "grip", .125, "graphite", "rubber", aim=(0, -.4, 1), cap="brass"))
    staff = k.lathe([(.016, 0), (.020, .02), (.015, .05), (.014, .62), (.022, .64), (.022, .67), (.014, .69), (.014, 1.36), (.024, 1.39), (.024, 1.42), (.012, 1.46)], 12, "brass", sharp=45)
    o = lambda a, b: [(x * a, z * b) for x, z in k.circle2(1, 28)]
    zero = k.slab(o(.125, .165), .045, .012, [o(.077, .117)], 2, "brass") + k.box(.022, .030, .25, .004, 1, "dark_steel").ry(30).at(0, -.020, 0) + k.dome(.030, .022, 14, 3, "led_red", base=False).stand("front").at(0, -.036, 0)
    a.add((staff + zero.at(0, .022, 1.61)).rot(x=2.5, y=1.5).at(-.440, -.430, .015))


def _palm(m):
    """Signal nine."""
    sh, el, wr = (.27, -.02, 1.09), (.50, -.12, .93), (.52, -.32, 1.13)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(c.sleeve([sh, (.39, -.05, 1.01), el, (.512, -.23, 1.035)], .095, .105, .34, "bone"), k.torus(.080, .012, 16, 5, "oxblood").aim((.06, -.65, .75)).at(.512, -.225, 1.030), c.arm([el, wr], 1, .032, "open", .165, "graphite", "oxblood", aim=(.06, -.10, 1), cap="brass", roll=-8, fingers=4))
    a.add(k.print_text("HALT", .036, "paper").at(0, -.165 * .305, .165 * .42).rz(-8).aim((.06, -.10, 1)).at(*wr))
