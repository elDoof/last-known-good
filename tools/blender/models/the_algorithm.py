"""THE ALGORITHM: one eye, one conveyor, and a merry-go-round of thumbnails. It watched you watch it."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=24, el=7, lens=60)
EYE = (0, -.02, 3.12)
P = k.Pose(x=5, about=(0, 0, .6))
KINDS = ("wow", "card", "arrow", "wow", "text", "versus", "card", "wow", "arrow")


def build():
    m = k.Model("the_algorithm", "boss")
    m.part("body", (0, .05, .7), pose=P).add(_cabinet(), _front(), _neck(), _rear())
    _head(m)
    _feed(m)
    _carousel(m)
    _trend(m)
    _arms(m)
    _wheels(m)
    m.marker("fx_cast", P((0, -1.5, 2.9)))
    m.marker("fx_hit", P((0, -.7, 2.2)))
    return m


# ---------------------------------------------------------------- body
def _cabinet():
    """A preference engine the size of a wardrobe, in a cheerful colour."""
    o = k.round2([(-.66, .52), (.66, .52), (.74, .74), (.70, 1.86), (.50, 2.06), (-.50, 2.06), (-.70, 1.86), (-.74, .74)], .07, 3)
    g = k.slab(o, 1.04, .035, mat="lavender", seg=3).at(0, .54, 0)
    g += k.slab(k.inset2(o, -.028), .07, .02, mat="putty").at(0, -.40, 0) + k.slab(k.inset2(o, -.028), .07, .02, mat="putty").at(0, .50, 0)
    g += k.box(1.10, .86, .20, .04, 2, "graphite").at(0, .02, .47) + k.box(.96, .74, .12, .03, 2, "putty_dark").at(0, .02, 2.10)
    for s, side in ((1, "left"), (-1, "right")):
        panel = k.vents(.46, .46, 9, "lavender").at(0, 0, 1.12) + k.screws(.66, .98, .024, "steel", "cross", skip=(1,) if s > 0 else (3,)).at(0, 0, 1.24)
        g += panel.face(side).rot(y=s * -2).at(s * .725, .06, 0)
    g += k.label(.34, .24, "FOR YOU", bar="orange", lines=2, seed=4).face("left").rot(y=-2, x=5).at(.728, .10, 1.66)
    return g


def _front():
    """Counter, mouth, and four buttons that all mean more."""
    y = -.502
    g = k.slab(k.round2([(-.58, .66), (.58, .66), (.56, 1.90), (-.56, 1.90)], .05, 3), .03, .008, mat="black_glass", back=False).at(0, y + .03, 0)
    g += k.print_text("RECOMMENDED FOR YOU", .074, "yellowed").at(0, y - .001, 1.815)
    g += k.sevenseg("9999", .17, "led_red").at(-.17, y, 1.63) + k.print_text("WATCHING", .046, "putty").at(.33, y - .001, 1.665) + k.print_text("1", .10, "putty").at(.33, y - .001, 1.58)
    lip = k.slab(k.rect2(.92, .30, .09, 4), .13, .04, [k.rect2(.78, .155, .06, 4)], mat="orange", back=False)
    g += lip.at(0, y, 1.305) + k.quad(.80, .17, "black_glass").at(0, y - .004, 1.305)
    g += k.teeth(.72, 9, .06, .035, "bone", .25, 3).rx(180).at(0, y - .07, 1.376)
    for i, (mat, sym) in enumerate((("oxblood", "+"), ("teal", "+"), ("yellowed", "+"), ("putty", "+"))):
        x = -.36 + i * .24
        g += k.slab(k.rect2(.17, .13, .03, 3), .035, .012, mat=mat, back=False).at(x, y, .80) + k.print_text(sym, .11, "paper" if i < 2 else "graphite").at(x, y - .0355, .80)
    return g + k.led(.018, "led_red").at(.49, y, .93) + k.led(.018, "led_amber").at(.43, y, .93) + k.tape_strip(.22, .06, "yellowed", 6).ry(-24).at(-.50, y - .004, 1.52)


def _neck():
    g = k.gooseneck([(0, .06, 2.10), (0, .08, 2.34), (0, .06, 2.62)], .20, "graphite", 7)
    for s in (-1, 1):
        g += k.bundle((s * .30, .24, 2.12), (s * .22, .30, 2.78), ("oxblood", "yellowed", "graphite"), .018, .03, -.04, a_dir=(s * .20, .12, .22), b_dir=(s * .16, .12, -.14), seed=s)
    return g + k.lathe([(.34, 2.12), (.36, 2.15), (.34, 2.20), (.25, 2.22)], 28, "brass", sharp=50, edge=(1, 2))


def _rear():
    """Everything it knows about you, on two reels and a great deal of cable."""
    y = .575
    g = k.slab(k.rect2(1.12, .98, .05, 3), .02, .006, mat="dark_steel", back=False).face("back").at(0, y - .02, 1.30)
    g += k.pcb(.60, .46, .016, "pcb_green", seed=12, traces=14, parts=6).face("back").at(-.20, y, 1.46)
    g += k.heatsink(.34, .30, .16, 7, "steel").stand("back").at(.32, y, 1.52) + k.fan_guard(.15, 4, .006).face("back").at(.32, y + .01, 1.05)
    g += k.Geo.join(k.dsub(15, 2.2).face("back").at(-.32 + i * .32, y, .92) for i in range(2)) + k.label(.40, .26, "DO NOT ASK", bar="oxblood", lines=3).face("back").rot(y=-4).at(-.28, y + .001, 1.12)
    for i, x in enumerate((-.34, -.10, .16)):
        g += k.cable((x, y + .04, .92), (x * 1.8 + .2, 1.15, .05), .030, a_dir=(0, .45, -.1), b_dir=(-.1, -.25, .25), mat=("graphite", "oxblood", "teal")[i], seg=7, n=10)
    return g


# ---------------------------------------------------------------- head
def _head(m):
    """A single camera eye in a padded shell. The pupil is a play button."""
    ex, ey, ez = EYE
    h = m.part("head", (0, .06, 2.66), "body", pose=P)
    shell = k.lathe([(.05, -.60), (.30, -.56), (.50, -.42), (.615, -.20), (.64, .02), (.60, .22), (.565, .30), (.565, .36), (.50, .37)], 40, "bone", sharp=60, edge=(5, 6)).stand("front").at(ex, ey, ez)
    seams = k.torus(.642, .012, 40, 5, "putty_dark").stand("front").at(ex, ey - .02, ez) + k.torus(.44, .010, 32, 5, "putty_dark").stand("front").at(ex, ey + .47, ez)
    h.add(shell, seams, k.vents(.34, .22, 5, "bone").face("back").at(ex, ey + .585, ez))
    for s in (-1, 1):                                    # hinges for the lids
        h.add(k.joint(.095, .15, "graphite", "brass").at(ex + s * .655, ey - .04, ez))
    lid = lambda lo, hi, r, mat: k.lathe([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in c.spread(lo, hi, 7)], 24, mat, arc=180, sharp=80, edge=(0,))
    # lids: quarter shells wrapped round the eye, heavy with interest
    up = lid(26, 88, .672, "lavender").rot(z=180).rot(x=-6).at(ex, ey - .01, ez)
    dn = lid(-80, -38, .672, "lavender").rot(z=180).rot(x=4).at(ex, ey - .01, ez)
    h.add(up, dn)
    e = m.part("eye_main", (ex, ey + .10, ez), "head", pose=P)
    y = ey - .34
    ball = k.lathe([(.50, 0), (.49, .05), (.40, .13), (.28, .185), (.14, .215), (0, .22)], 36, "black_glass", sharp=80).stand("front").at(ex, y, ez)
    rings = k.Geo.join(k.torus(r, .011, 36, 6, mat).stand("front").at(ex, y - d, ez) for r, d, mat in ((.44, .10, "brass"), (.33, .165, "steel")))
    iris = k.slab(k.circle2(.255, 28), .012, .004, mat="oxblood", back=False).at(ex, y - .19, ez) + k.ring(k.quad(.012, .10, "orange", 0, .195, .0135), 20, "y").at(ex, y - .19, ez)
    play = k.slab(k.round2([(-.075, -.115), (.13, 0), (-.075, .115)], .02, 3), .035, .010, mat="led_amber", back=False).at(ex, y - .20, ez)
    glint = k.quad(.07, .045, "led_white").ry(-24).at(ex + .22, y - .185, ez + .22)
    e.add(ball, rings, iris, play, glint)


# ---------------------------------------------------------------- feed
def _feed(m):
    """The infinite scroll. It comes out of the mouth and does not stop at the floor."""
    root = P((0, -.46, 1.29))
    j = m.part("tail_feed", root, "body")
    pts = [P((0, -.30, 1.29)), P((0, -.62, 1.285)), P((0, -.84, 1.12)), (0, -.955, .80), (0, -.965, .50), (0, -1.04, .22), (0, -1.27, .062), (0, -1.60, .040)]
    curl = [(0, -1.60 - .20 * math.sin(a) * (1 - a * .07), .040 + .20 * (1 - math.cos(a)) * (1 - a * .07)) for a in (math.radians(d) for d in range(40, 420, 40))]
    path = k.curve_pts(pts + curl, 4)
    j.add(k.sweep(k.rect2(.66, .018, .003, 1), path, "graphite", up=(0, -.3, 1), sharp=40))
    # frames printed on the belt
    import numpy as np
    pp = [np.array(p) for p in path]
    d = [0.0]
    for a, b in zip(pp, pp[1:]):
        d.append(d[-1] + float(np.linalg.norm(b - a)))
    s, i = .34, 0
    while s < 2.65:
        q = max(0, min(len(pp) - 2, int(np.searchsorted(d, s)) - 1))
        t = (pp[q + 1] - pp[q]) / np.linalg.norm(pp[q + 1] - pp[q])
        p = pp[q] + t * (s - d[q])
        ang = math.degrees(math.atan2(-t[1], -t[2]))      # 0 when hanging straight down
        j.add(c.tile(.54, .34, KINDS[(i * 2 + 1) % 9], 20 + i, .022, "putty", False).rot(x=-ang).at(p[0], p[1] - .004, p[2]))
        s, i = s + .385, i + 1
    holes = [k.box(.030, .024, .030, 0, 1, "black_glass")]
    for q in range(4, len(pp) - 10, 2):
        j.add(holes[0].at(.302, pp[q][1], pp[q][2]).both())


def _rail(a, r=1.56, lift=0.0):
    """A point on the merry-go-round's rail, a degrees round from the front. It rises and falls twice a lap."""
    t = math.radians(a)
    return (r * math.sin(t), -r * math.cos(t), .115 * math.sin(2 * t + .7) + lift)


def _carousel(m):
    """Nine suggestions going round. Clear one and it finds another just like it."""
    o = m.part("orbit_feed", P((0, .02, 2.46)), "body")  # level: it turns about the true vertical
    laps = [i * 360 / 54 for i in range(54)]
    g = k.tube([_rail(a, 1.50) for a in laps], .028, 7, "brass", 0, closed=True) + k.tube([_rail(a, 1.50, -.11) for a in laps], .018, 6, "steel", 0, closed=True)
    g += k.lathe([(.27, -.13), (.31, -.10), (.31, .02), (.27, .05)], 24, "brass", sharp=40)
    for i in range(6):
        a, d = i * 60 + 12, _rail(i * 60 + 12, 1.0)
        g += k.segment((d[0] * .29, d[1] * .29, -.05), _rail(a, 1.49, -.055), .026, .018, "steel", "tube")
    for i, kind in enumerate(KINDS):
        a, jig = i * 40 + 4, (i * 37) % 7 - 3
        t = c.tile(.74, .50, kind, i * 3 + 2, .055, "bone" if i % 3 else "graphite")
        t += k.box(.10, .09, .22, .012, 1, "graphite").at(0, .035, -.05) + k.box(.14, .05, .05, .01, 1, "brass").at(0, .03, .02)
        bank = math.degrees(math.atan(.23 / 1.56 * math.cos(2 * math.radians(a) + .7)))
        g += t.rot(y=jig * .8 - bank, x=-5).rz(a).at(*_rail(a, 1.59, .06))
    o.add_local(g)


def _trend(m):
    """This is doing numbers."""
    root = (-.18, .46, 2.92)
    a = m.part("antenna_trend", root, "body", pose=P)
    pts = [(-.95, .50, 3.02), (-.62, .50, 3.46), (-.22, .50, 3.24), (.22, .50, 3.92), (.46, .50, 3.72), (.92, .50, 4.32)]
    bars = k.Geo.join(k.segment(p, q, .052, .052, "orange", "box", up=(0, -1, 0)) + k.joint(.058, .12, "orange", "oxblood", "y").at(*q) for p, q in zip(pts, pts[1:-1]))
    p, q = pts[-2], pts[-1]
    bars += k.segment(p, q, .052, .052, "orange", "box", up=(0, -1, 0)) + k.joint(.058, .12, "orange", "oxblood", "y").at(*pts[0])
    ang = math.degrees(math.atan2(q[0] - p[0], q[2] - p[2]))
    bars += k.slab(k.round2([(-.17, -.02), (.17, -.02), (0, .26)], .02, 2), .10, .02, mat="orange").at(0, .05, 0).ry(ang).at(*q)
    a.add(bars, k.limb([root, (-.20, .56, 3.18)], .05, .9, "dark_steel", "graphite", "brass", first=False), k.segment((-.20, .54, 3.12), (-.20, .51, 3.26), .04, .04, "dark_steel", "box"))


# ---------------------------------------------------------------- limbs
def _arms(m):
    sh, el, wr = (.70, .04, 1.92), (1.20, -.10, 1.44), (1.22, -.74, 1.60)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .085, .85, "graphite", "lavender", "brass"))
    s = .40                                              # one very large thumb, up
    fist = k.box(s * .66, s * .86, s * .98, s * .17, 3, "bone").at(s * .06, 0, 0)
    fist += k.Geo.join(k.box(s * (.86 - .05 * abs(i - 1.6)), s * .50, s * .232, s * .095, 2, "bone").at(-s * .04, -s * (.46 + .03 * (i == 2)), -s * .355 + i * s * .236) for i in range(4))
    thumb = k.box(s * .36, s * .44, s * .62, s * .15, 3, "bone").at(0, 0, s * .22) + k.box(s * .33, s * .40, s * .50, s * .15, 3, "bone", taper=(.90, .88)).rot(x=-13).at(0, s * .02, s * .62)
    cuff = k.lathe([(s * .36, 0), (s * .47, .012), (s * .50, .05), (s * .47, .105), (s * .38, .118)], 22, "orange", sharp=45, edge=(1, 3)).stand("back").at(s * .05, s * .36, 0)
    fist += thumb.rot(x=-7).at(s * .06, -s * .14, s * .40) + cuff + k.slab(k.rect2(s * .40, s * .50, s * .08, 2), .012, .004, mat="orange", back=False).face("left").at(s * .39, .02, 0) + k.print_text("+1", s * .24, "paper").face("left").at(s * .39 + .0125, .02, 0)
    a.add(fist.rot(z=-10).at(1.20, -1.00, 1.62))
    sh, el, wr = (-.70, .04, 1.92), (-1.26, -.04, 1.52), (-1.16, -.70, 1.40)
    b = m.part("arm_R", sh, "body", pose=P)
    b.add(c.arm([sh, el, wr], -1, .085, "grip", .29, "bone", "graphite", cap="brass", aim=(-.05, -.45, 1), joint="lavender"))
    fan = k.Geo()
    for i, (r, col) in enumerate(((26, "oxblood"), (4, "teal"), (-18, "oxblood"))):   # your own cards, back again
        q = k.slab(k.rect2(.36, .52, .03, 3), .020, .006, mat="putty") + k.quad(.29, .22, col, 0, .10, .0205) + k.quad(.29, .16, "paper", 0, -.14, .0205)
        q += k.Geo.join(k.quad(.21, .013, "graphite", 0, -.095 - j * .038, .0215) for j in range(3)) + k.disc(.05, "orange", 12, .0215).at(-.13, 0, .21)
        fan += q.at(0, -i * .024, .30).ry(r)
    b.add(fan.rot(x=-14, z=12).at(-1.16, -.84, 1.52))


def _wheels(m):
    """Scroll wheels. They only go down."""
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        at = (s * .80, -.06, .535)
        tyre = k.cyl(.50, .30, .06, 40, "rubber").at(0, 0, -.15) + k.ring(k.box(.05, .055, .27, .014, 1, "rubber").at(.505, 0, 0), 28)
        hub = k.cyl(.33, .34, .03, 32, "lavender").at(0, 0, -.17) + k.cyl(.12, .39, .02, 6, "brass").at(0, 0, -.195)
        arrow = k.slab([(-.10, .05), (0, -.08), (.10, .05)], .012, .003, mat="paper", back=False).at(0, -.17, .0)
        g = (tyre + hub).stand("left") + k.Geo.join(arrow.at(0, 0, -.22).rot(y=r) for r in (0, 120, 240)).face("left" if s > 0 else "right")
        m.part(name, at).add(g.at(*at))
    m.part("leg_back", (0, .46, .4)).add(k.caster(.40, .16, "dark_steel").at(0, .42, 0))
