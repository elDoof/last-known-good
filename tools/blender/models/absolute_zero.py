"""ABSOLUTE ZERO: a cryogenic computer built like a chandelier. It came down and brought some of the ceiling."""
import math
import random

import kit as k
from models.fan_wraith import icicle

SHOT = dict(az=22, el=4, lens=62)
#         z    radius
TIERS = ((4.22, 1.34), (3.82, 1.08), (3.40, .92), (2.98, .76))
HEAD = k.Pose(x=5, z=17, move=(0, -.60, 2.02))


def crystal(r, h, mat="ice", n=6):
    """Faceted shard growing up from the origin."""
    return k.lathe([(r * .62, 0), (r, h * .22), (r * .78, h * .68), (0, h)], n, mat, sharp=12)


def cold_eye(w=.27, h=.13, s=1, mat="led_white"):
    """Slanted lamp. s is the side it sits on, the inner end is lower."""
    o = [(-w / 2, -h * .42), (w / 2, -h * .30), (w / 2, h * .58), (-w / 2, h * .02)]
    g = k.slab(o, .022, .006, mat=mat, back=False)
    return g if s > 0 else g.mirror()


def build():
    m = k.Model("absolute_zero", "boss")
    m.part("body", (0, 0, 2.9)).add(_ceiling(), _tiers(), _wiring(), _drops(), _candles())
    _legs(m)
    _head(m)
    _orbit(m)
    _arms(m)
    _pull_cord(m)
    m.marker("fx_cast", HEAD((0, -.9, 0)))
    m.marker("fx_hit", HEAD((0, -.4, .1)))
    return m


# ---------------------------------------------------------------- the chandelier
def _ceiling():
    """Plaster, lath and the hook that was rated for less."""
    rng = random.Random(4)
    o = [(r * math.cos(a), r * math.sin(a)) for a, r in ((math.tau * i / 17, rng.uniform(.86, 1.22)) for i in range(17))]
    g = k.slab(o, .13, .018, mat="putty").face("top").at(0, 0, 4.32) + k.slab([(x * .97 + .02, y * .97) for x, y in o], .05, .008, mat="card_stock").face("top").at(0, 0, 4.45)
    for i in range(6):  # laths
        y = -.62 + i * .25
        l = rng.uniform(1.2, 1.9)
        g += k.box(l, .085, .022, .003, 1, "sepia").rot(z=rng.uniform(-3, 3)).at(rng.uniform(-.2, .2), y, 4.512)
    for x, y, r, h, c in ((-.30, .10, .15, .30, "steel"), (.28, .18, .15, .24, "steel")):  # pulse tubes
        g += k.cyl(r, h, .02, 20, c).at(x, y, 4.50) + k.cyl(r * 1.14, .06, .015, 20, "teal").at(x, y, 4.50 + h * .55) + k.cyl(r * .55, .07, .015, 14, "graphite").at(x, y, 4.50 + h - .01)
    g += k.cable((-.30, .10, 4.83), (.28, .18, 4.77), .028, a_dir=(-.08, -.1, .17), b_dir=(.1, -.1, .17), mat="graphite")
    g += k.cable((.32, .22, 4.77), (1.02, .60, 4.42), .034, a_dir=(.25, .1, .2), b_dir=(0, .05, .3), mat="graphite") + k.cable((-.34, .12, 4.82), (-1.0, .55, 4.42), .034, a_dir=(-.25, .1, .12), b_dir=(0, .05, .3), mat="graphite")
    for x, y, r, s, sd in ((-.55, -.45, .34, .36, 1), (.42, -.55, .30, .40, 2), (.80, .05, .22, .45, 3), (-.92, .02, .24, .4, 4), (.0, .62, .36, .34, 5)):
        g += k.lumpy(k.sphere(r, 18, 9, "frost", s), .06, 5, sd).at(x, y, 4.52)
    return g


def _tiers():
    """Gold-plated stages, each colder than the last."""
    g = k.Geo()
    for i, (z, r) in enumerate(TIERS):
        mats = ["brass", "bone" if i == 0 else "brass", "brass"]
        g += k.lathe([(r - .02, 0), (r, .02), (r, .075), (r - .02, .095)], 40, mats, edge=(0, 2), sharp=40).at(0, 0, z)
        n = (18, 14, 12, 10)[i]
        g += k.ring(k.cyl(.022, .03, .004, 6, "steel").at(r - .07, 0, z + .09), n, start=7)
        if i:
            top = TIERS[i - 1][0]
            g += k.ring(k.cyl(.028, top - z, .002, 8, "steel").at(r - .14, 0, z + .05), 6, start=30 * (i % 2))
            g += k.cyl(r * .42, top - z, .01, 22, ("steel", "bone", "steel")[i - 1]).at(0, 0, z + .05)
    # cold finger down to the back of the head
    g += k.cyl(.22, .30, .02, 20, "brass").at(0, -.10, 2.72) + k.cyl(.30, .06, .015, 22, "steel").at(0, -.12, 2.68) + k.gooseneck([(0, -.12, 2.70), (0, -.13, 2.45), (0, -.32, 2.22)], .15, "copper", 9)
    g += k.sevenseg("-273", .17, "led_white").rot(x=4).at(0, -TIERS[0][1] + .02, 4.20) + k.label(.30, .11, "K, NOT C", lines=0).rot(x=0, z=26).at(.62, -1.215, 4.268)
    return g


def _wiring():
    """Semi-rigid coax. There is always more of it than you remember."""
    g = k.Geo()
    for i in range(1, 4):
        z0, r0 = TIERS[i]
        z1 = TIERS[i - 1][0]
        n, gap = (16, 14, 12)[i - 1], z1 - z0 - .09
        for j in range(n):
            a = math.tau * (j + .5) / n
            c, s = math.cos(a), math.sin(a)
            bulge = .10 if j % 2 else .055
            t = (-s, c)
            pts = [(r0 - .10, 0, 0), (r0 - .06, 0, gap * .22), (r0 - .06 + bulge, .06, gap * .42), (r0 - .06, .0, gap * .60), (r0 - .10, -.05, gap * .78), (r0 - .10, 0, gap)]
            path = [(p * c + q * t[0], p * s + q * t[1], z0 + .09 + h) for p, q, h in pts]
            g += k.tube(path, .0135, 5, "gold_pin" if j % 3 else "copper", 2)
        g += k.ring(k.box(.10, .07, .13, .012, 1, "graphite").at(r0 * .60, 0, z0 + .16), 6, start=15)
    return g


def _drops():
    """Icicles where the crystal should be, crystal where the lamps should be."""
    g, rng = k.Geo(), random.Random(9)
    for i, (z, r) in enumerate(TIERS):
        n = (30, 22, 18, 14)[i]
        for j in range(n):
            a = math.tau * j / n + .1
            front = max(0, -math.sin(a))
            l = rng.uniform(.12, .30) + (.26 * rng.random() if i == 0 else 0) * (1 - .4 * front)
            x, y = (r - .03) * math.cos(a), (r - .03) * math.sin(a)
            if j % 3 == 2:
                g += icicle(.030 + l * .06, l, "frost").at(x, y, z + .01)
            else:
                g += k.lathe([(0, 0), (.035, .10), (.022, .15), (0, .17)], 5, "ice", sharp=12).at(x, y, z - .19) + k.box(.006, .006, .04, 0, 1, "gold_pin").at(x, y, z - .01)
    return g


def _candles():
    """Cold flames. They burn downwards when nobody is looking."""
    g = k.Geo()
    stick = k.cyl(.060, .025, .006, 12, "brass") + k.cyl(.030, .11, .008, 10, "bone").at(0, 0, .02) + k.lathe([(0, 0), (.026, .025), (.020, .055), (0, .105)], 8, "led_white", sharp=80).at(0, 0, .130)
    for (z, r), n, start in ((TIERS[1], 9, 10), (TIERS[2], 8, 32)):
        g += k.ring(stick.at(r - .035, 0, z + .09), n, start=start)
    return g


def _legs(m):
    """Vacuum lines, bent under the weight, bolted to nothing."""
    for name, deg in (("leg_L", 27), ("leg_R", 153), ("leg_B", 92)):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        run = [(1.24, 4.24), (1.62, 4.02), (1.92, 3.30), (1.98, 2.30), (1.76, 1.20), (1.62, .50), (1.66, .10)]
        pts = [(r * c, r * s, z) for r, z in run]
        g = k.tube(pts, .098, 12, "bone", 4)
        for i, tilt in ((1, 0), (3, 0), (5, 0)):
            d = tuple(pts[i + 1][j] - pts[i - 1][j] for j in range(3))
            g += (k.cyl(.165, .10, .012, 18, "steel").at(0, 0, -.05) + k.ring(k.cyl(.018, .14, 0, 6, "dark_steel").at(.135, 0, -.07), 6)).aim(d).at(*pts[i])
        bell = [(.115, 0), (.145, .03), (.115, .06), (.145, .09), (.115, .12), (.145, .15), (.115, .18), (.145, .21), (.115, .24)]
        d = tuple(pts[4][j] - pts[3][j] for j in range(3))
        g += k.lathe(bell, 14, "teal", sharp=30).aim(d).at(*[(pts[3][j] * .45 + pts[4][j] * .55) for j in range(3)])
        g += k.lathe([(.34, 0), (.34, .05), (.30, .08), (.15, .10), (.12, .20)], 22, ["rubber", "dark_steel", "dark_steel", "dark_steel"], edge=(1,)).at(pts[-1][0], pts[-1][1], 0)
        g += k.ring(k.bolt(.03, .03, "brass").face("top").at(.24, 0, .08), 5, start=deg).at(pts[-1][0], pts[-1][1], 0)
        g += k.lumpy(k.sphere(.19, 14, 8, "frost", .8), .05, 7, deg).at(pts[2][0], pts[2][1], pts[2][2] + .05) + k.lumpy(k.sphere(.26, 14, 7, "frost", .35), .06, 6, deg + 1).at(pts[-1][0] + .08, pts[-1][1] - .05, .125)
        for i, l in ((2, .42), (3, .30), (2, .24)):
            q = pts[i]
            g += icicle(.045, l).at(q[0] * (.96 + .04 * (l > .3)), q[1] * .96, q[2] - .09)
        m.part(name, pts[0]).add(g)


# ---------------------------------------------------------------- the face
def _head(m):
    h = m.part("head", HEAD((0, .38, .30)), "body")
    f = -.36
    skull = k.hull([(-.50, f, .36), (.50, f, .36), (-.58, f, .04), (.58, f, .04), (-.36, f, -.30), (.36, f, -.30), (-.44, .32, .44), (.44, .32, .44), (-.52, .34, .0), (.52, .34, .0), (-.32, .28, -.32), (.32, .28, -.32)], .05, 3, "bone")
    visor = k.slab(k.round2([(-.50, .04), (-.36, -.13), (-.10, -.07), (.10, -.07), (.36, -.13), (.50, .04), (.46, .24), (-.46, .24)], .04, 3), .03, .010, mat="black_glass", back=False).at(0, f, 0)
    g = skull + visor + k.Geo.join(k.screw(.022, "brass", "hex").at(s * .43, f, -.02 - .10) for s in (-1, 1))
    # cold finger for a nose
    g += k.cyl(.052, .22, .012, 14, "copper").rx(8).at(0, f - .045, -.20) + k.Geo.join(k.torus(.062, .012, 14, 5, "copper").at(0, f - .045, -.15 + i * .035) for i in range(4)) + k.sphere(.062, 14, 8, "brass").at(0, f - .055, -.20)
    # eyebrows by accumulation
    for s in (-1, 1):
        brow = k.lumpy(k.hull([(.06, f - .02, .17), (.06, f + .06, .30), (.30, f - .06, .25), (.34, f + .05, .37), (.60, f - .01, .30), (.60, f + .10, .43), (.05, f - .07, .22), (.44, f - .10, .32)], .03, 2, "frost").subdivide(1), .035, 7, 3)
        g += brow if s > 0 else brow.mirror()
        g += icicle(.034, .20).at(s * .56, f + .0, .27) + icicle(.026, .12).at(s * .47, f - .04, .24)
        g += k.vents(.26, .20, 5, "bone").face("left" if s > 0 else "right").rot(y=s * -7).at(s * .562, -.02, .10) + k.cyl(.10, .07, .014, 16, "brass").stand("left" if s > 0 else "right").at(s * .52, .18, .10)
        # moustache
        for i, (x, l, r, t) in enumerate(((.07, .26, .042, 16), (.15, .30, .046, 30), (.24, .27, .040, 44))):
            g += icicle(r, l, "frost" if i % 2 else "ice").rot(x=-10, y=-s * t).at(s * x, f - .06, -.21)
    # crown
    for x, l, r, t in ((-.38, .24, .055, -20), (-.20, .34, .065, -9), (.0, .46, .078, 0), (.20, .34, .065, 9), (.38, .24, .055, 20)):
        g += (crystal(r, l) + k.cyl(r * .9, .06, .01, 10, "brass")).rot(x=8, y=t).at(x, f + .12, .37 + .02 * (abs(x) < .3))
    g += k.sweep(k.rect2(.03, .10, .008, 1), [(-.52, f + .06, .375), (-.28, f + .0, .395), (0, f - .015, .40), (.28, f + .0, .395), (.52, f + .06, .375)], "brass", up=(0, 0, 1), sharp=40)
    h.add(HEAD(g))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .25, f - .03, .075)
        eye = cold_eye(.29, .15, s) + k.Geo.join(k.quad(.31, .009, "graphite", 0, z, .0235) for z in (-.030, .012, .050))
        m.part(name, HEAD(at), "head").add(HEAD(eye.at(*at)))
    _beard(m, f)


def _beard(m, f):
    """Three metres of patience, hanging off the chin."""
    j = m.part("jaw", HEAD((0, .10, -.28)), "head")
    g = k.hull([(-.33, f + .02, -.36), (.33, f + .02, -.36), (-.30, .20, -.36), (.30, .20, -.36), (-.24, f + .0, -.50), (.24, f + .0, -.50), (-.20, .12, -.48), (.20, .12, -.48)], .03, 2, "bone")
    g += k.quad(.44, .035, "black_glass", 0, -.385, .0).at(0, f + .012, 0)
    rows = ((f - .02, 9, .066, .62, .064), (f + .12, 8, .070, .84, .070), (f + .28, 6, .078, .60, .066))
    for q, (y, n, step, long, r) in enumerate(rows):
        for i in range(n):
            x = (i - (n - 1) / 2) * step
            l = long * (1 - .62 * (abs(x) / (step * n / 2)) ** 1.5) * (.82 + .18 * ((i * 7 + q) % 3) / 2)
            g += k.lathe([(r * .75, 0), (r, .05), (r * .72, l * .45), (r * .30, l * .82), (0, l)], 6, ("ice", "frost", "ice")[(i + q) % 3], sharp=40).rx(180).rot(y=-x * 26).at(x, y, -.45)
    j.add(HEAD(g))


# ---------------------------------------------------------------- moving parts
def _orbit(m):
    """Seed crystals on a rail. One of them has your card in it."""
    z, r = 2.86, 1.13
    o = m.part("orbit_seeds", (0, 0, z), "body")
    g = k.torus(r, .020, 44, 6, "steel").at(0, 0, z) + k.ring(k.box(r - .30, .030, .022, .004, 1, "steel").at((r + .30) / 2, 0, z), 3, start=20) + k.ringcyl(.36, .30, .05, .008, 24, "dark_steel").at(0, 0, z - .025)
    for i in range(5):
        a = math.radians(72 * i + 32)
        x, y, l = r * math.cos(a), r * math.sin(a), .34 + .08 * (i % 2)
        g += k.cyl(.034, .05, .006, 8, "brass").at(x, y, z - .06) + crystal(.085, l).rx(180).at(x, y, z - .04) + crystal(.045, l * .6, "frost").rot(x=180, y=14).at(x + .05, y, z - .05)
    o.add(g)


def _claw(size, n=4):
    """Hand of icicles on a brass collar, reaching along +Z."""
    g = k.cyl(.13, .12, .02, 16, "brass") + k.cyl(.10, .08, .015, 14, "steel").at(0, 0, .10)
    for i in range(n):
        a = -52 + i * 104 / (n - 1)
        f = k.segment((0, 0, 0), (0, .06, size * .42), .050, .042, "bone", "box") + k.sphere(.052, 10, 6, "brass").at(0, .06, size * .42)
        f += k.lathe([(.046, 0), (.052, .05), (.030, size * .36), (0, size * .62)], 6, "ice", sharp=20).rx(26).at(0, .06, size * .42)
        g += f.rx(-12).rot(y=a * .55).at(math.sin(math.radians(a)) * .12, 0, .14)
    thumb = k.segment((0, 0, 0), (0, -.10, size * .30), .046, .040, "bone", "box") + k.lathe([(.042, 0), (.046, .04), (0, size * .45)], 6, "ice", sharp=20).rx(-14).at(0, -.10, size * .30)
    return g + thumb.at(0, -.09, .12)


def _arms(m):
    """Service arms. The far one is keeping something of yours."""
    sh, el, wr = (.98, -.30, 3.62), (1.86, -.02, 2.86), (1.74, -.78, 1.72)
    a = m.part("arm_L", sh, "body")
    a.add(_arm_run(sh, el, wr), _claw(.60).rz(30).aim((-.18, -.50, -.85)).at(*wr))
    a.add(k.lumpy(k.sphere(.17, 14, 8, "frost", .7), .05, 8, 21).at(el[0], el[1], el[2] + .13), icicle(.05, .46).at(el[0] - .02, el[1] - .08, el[2] - .12), icicle(.036, .28).at(el[0] - .06, el[1] - .22, el[2] - .22))
    sh, el, wr = (-.98, -.30, 3.62), (-1.78, -.42, 2.98), (-1.62, -1.12, 3.12)
    a = m.part("arm_R", sh, "body")
    a.add(_arm_run(sh, el, wr), _claw(.52, 3).rz(-20).aim((.10, -.35, .9)).at(*wr))
    block = k.lumpy(k.box(.46, .24, .58, .05, 2, "ice"), .02, 5, 2) + k.Geo.join(crystal(r, l).rot(x=x, y=y).at(px, 0, pz) for r, l, x, y, px, pz in ((.08, .26, 0, 24, .16, .24), (.07, .22, 6, -28, -.16, .24), (.06, .20, -8, 80, .20, -.05)))
    card = k.slab(k.rect2(.26, .38, .02, 2), .012, .003, mat="card_stock") + k.quad(.20, .15, "teal", 0, .07, .0128) + k.quad(.20, .13, "paper", 0, -.10, .0128)
    a.add((block + card.rot(y=9).at(0, -.135, 0) + k.lumpy(k.sphere(.19, 14, 7, "frost", .36), .035, 9, 14).at(0, .02, .30)).rot(x=-6, y=8, z=14).at(-1.58, -1.32, 3.72))
    a.add(k.lumpy(k.sphere(.15, 14, 8, "frost", .7), .05, 8, 22).at(el[0], el[1], el[2] + .12), icicle(.045, .36).at(el[0], el[1], el[2] - .12), icicle(.030, .22).at(el[0] + .06, el[1] - .24, el[2] - .06))


def _arm_run(sh, el, wr):
    g = k.joint(.15, .30, "brass", "steel", axis="y").at(*sh) + k.segment(sh, el, .105, .085, "bone", "tube") + k.joint(.135, .27, "copper", "steel", axis="y").at(*el)
    mid = tuple((el[j] + wr[j]) / 2 for j in range(3))
    g += k.segment(el, wr, .090, .070, "steel", "piston") + k.cyl(.105, .10, .012, 14, "teal").aim(tuple(wr[j] - el[j] for j in range(3))).at(*mid)
    return g + k.cable((sh[0], sh[1] - .10, sh[2] - .05), (mid[0], mid[1] - .10, mid[2]), .024, a_dir=(sh[0] * .40, -.25, -.25), b_dir=(sh[0] * .10, -.18, .30), mat="graphite", seg=6, n=10)


def _pull_cord(m):
    """Chandeliers have a switch. This one has never worked."""
    at = (.92, -.94, 4.20)
    g = k.Geo.join(k.sphere(.016, 7, 5, "brass").at(at[0], at[1], at[2] - i * .052) for i in range(17))
    tag = k.slab([(-.07, -.10), (.07, -.10), (.07, .06), (.03, .10), (-.03, .10), (-.07, .06)], .010, .003, mat="card_stock") + k.print_text("OFF", .062, "graphite").at(0, -.010, -.02)
    g += k.lathe([(.012, 0), (.05, .03), (.045, .12), (.015, .15)], 12, "bone").at(at[0], at[1], at[2] - 1.03) + tag.rot(z=20).at(at[0] + .01, at[1] - .04, at[2] - .80)
    m.part("cable_pull", at, "body").add(g)
