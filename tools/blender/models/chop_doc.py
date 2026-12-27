"""Chop Doc: firmware surgeon, struck off from three motherboards. Bedside lamp for a head, soldering irons for fingers."""
import math
import random

import kit as k
from models.fan_wraith import open_lathe
from models.the_fence import cloak, sew

SHOT = dict(az=26, el=5)
#        radius sx    sy   cy    z    opening
COAT = ((.60, 1.00, .84, .10, .34, 17), (.52, 1.00, .84, .10, .72, 19), (.42, 1.02, .82, .10, 1.12, 24), (.38, 1.10, .78, .11, 1.46, 30), (.36, 1.20, .74, .13, 1.72, 34), (.20, 1.30, .84, .15, 1.90, 30))
P = k.Pose(x=5, z=12, about=(0, 0, .8))
HEAD = k.Pose(x=9, y=-7, z=8, move=(.02, -.30, 2.28))


def build():
    m = k.Model("chop_doc", "elite")
    m.part("body", (0, .1, .90), pose=P).add(cloak(COAT, "bone", "teal", .026, 40, 7, .045), _front(), _station(), _pinned(), _neck())
    _head(m)
    _iron_hand(m)
    _tweezer_hand(m)
    _drip(m)
    _legs(m)
    m.marker("fx_cast", P((.7, -.9, 1.6)))
    m.marker("fx_hit", P((0, -.3, 1.5)))
    return m


def lean(g):
    return P(HEAD(g))


# ---------------------------------------------------------------- body
def _front():
    """Scrubs and an apron that has seen reflow."""
    g = k.loft([(k.rect2(w, d, .10, 3), (0, y, z)) for z, w, d, y in ((.80, .46, .36, .10), (1.15, .50, .40, .08), (1.50, .58, .42, .10), (1.78, .56, .38, .12), (1.92, .26, .24, .14))], "teal", sharp=70)
    ap = k.round2([(-.20, .56), (.20, .56), (.25, .30), (.29, -.36), (.23, -.44), (-.23, -.44), (-.29, -.36), (-.25, .30)], .04, 3)
    a = k.slab(ap, .022, .008, mat="card_stock")
    rng = random.Random(5)
    for x, z, r, c in ((.09, -.17, .060, "oxblood"), (.15, -.22, .026, "oxblood"), (-.12, -.30, .045, "steel"), (-.06, -.12, .022, "steel"), (.01, -.33, .020, "oxblood"), (-.15, -.21, .016, "steel")):
        rim = [r * rng.uniform(.80, 1.18) for _ in range(12)]
        a += k.poly([(x + q * math.cos(t), z + q * math.sin(t)) for q, t in zip(rim, (math.tau * i / 12 for i in range(12)))], c, lift=.0012).at(0, -.022, 0)
    a += k.Geo.join(k.quad(.012, l, "oxblood", x, z, .0012).at(0, -.022, 0) for x, z, l in ((.075, -.27, .14), (.108, -.25, .09)))
    g += a.rot(x=-3).at(0, -.150, 1.12)
    return g + k.box(.52, .39, .055, .012, 1, "graphite").at(0, .085, 1.02) + _belt()


def _belt():
    """Kit, clean side out."""
    g = k.tape_reel(.095, .05, .8, "bone", "steel").rot(z=-10).at(-.085, -.185, .985)
    tools = (("graphite", .13, 0), ("orange", .16, 6), ("teal", .12, -5))
    for i, (c, l, t) in enumerate(tools):
        g += (k.box(.034, .026, .10, .008, 1, c).at(0, 0, .05) + k.slab([(-.010, 0), (.010, 0), (.014, l * .6), (-.006, l)], .005, .001, seg=1, mat="steel").at(0, .0025, .095)).rot(y=t).at(.060 + i * .048, -.182, .965)
    return g + k.box(.17, .06, .09, .015, 1, "sepia").at(.108, -.168, .975)


def _station():
    """Set to 450. The dial goes no higher and has been asked to."""
    g = k.box(.46, .20, .28, .025, 2, "putty_dark", taper=(.96, .90)).at(0, -.02, 0)
    f = -.115
    g += k.slab(k.rect2(.42, .235, .02, 2), .008, 0, mat="graphite", back=False).rot(x=-4).at(0, f, 0) + k.sevenseg("450", .115, "led_red").rot(x=-4).at(-.055, f - .010, .035)
    g += k.knob(.040, .035, "bone", "oxblood").rot(x=-4).at(.150, f - .008, .050) + k.row(k.jack(.018, "orange"), 4, (.062, 0, 0)).rot(x=-4).at(-.075, f - .004, -.076) + k.rocker(.034, .050).rot(x=-4).at(.150, f - .008, -.060)
    g += k.vents(.13, .18, 4, "putty_dark").face("left").at(.225, -.02, 0)
    strap = k.box(.045, .014, .34, .004, 1, "graphite").rot(y=-14).at(.17, .02, .28).both()
    return (g + strap).at(0, -.19, 1.475)


def _pinned():
    """Qualifications, in order of revocation."""
    g = k.Geo()
    for i, (a, z, t) in enumerate(((-24, 1.30, -6), (-10, 1.17, 5), (-26, 1.02, -3))):
        g += sew(k.label(.20, .115, "DR", bar="teal", lines=1, seed=i).rot(y=t), COAT, a, z, .006, 7, .045)
        cross = k.Geo.join(k.quad(.20, .014, "oxblood", lift=.0025).rot(y=q) for q in (28, -28))
        g += sew(cross.rot(y=t), COAT, a, z, .007, 7, .045)
    pocket = k.slab(k.rect2(.19, .19, (.03, .03, .005, .005), 2), .016, .006, seg=1, mat="bone", back=False)
    for a, z, w in ((2, .74, 1.5), (182, .74, 1.5), (150, 1.30, 1)):
        g += sew(pocket.scale(w, 1, w), COAT, a, z, -.004, 7, .045)
    g += sew(k.label(.30, .17, "STRUCK OFF", bar="oxblood", lines=2, seed=12).rot(y=-4), COAT, 90, 1.50, .010, 7, .045)
    g += sew(k.box(.34, .026, .055, .012, 1, "bone").at(0, -.012, 0) + k.Geo.join(k.cyl(.020, .012, .004, 10, "teal").stand("front").at(x, -.025, 0) for x in (-.13, .13)), COAT, 90, 1.12, .004, 7, .045)
    g += sew(k.ram_stick(.20, .10, 4).rot(y=80).at(-.02, -.012, .10) + k.chip_dip(8, .10, .05, .02).stand("front").at(.06, -.01, .13), COAT, 2, .74, -.002, 7, .045)
    return g


def _neck():
    """Balanced-arm lamp, sprung. It leans over you whether you ask or not."""
    a, b = (0, .16, 1.88), (0, .20, 2.20)
    g = k.cyl(.15, .07, .02, 18, "teal").at(0, .14, 1.86) + k.cyl(.095, .09, .015, 16, "dark_steel").at(0, .15, 1.90)
    for s in (-1, 1):
        g += k.segment((s * .055, a[1], a[2] + .02), (s * .055, b[1], b[2]), .018, .018, "steel", "box") + k.segment((s * .055, b[1], b[2]), (s * .055, -.06, 2.36), .018, .018, "steel", "box")
        g += k.spring(.018, .22, 9, .004, "steel", 7).aim((0, .04, .30)).at(s * .055, a[1] + .06, a[2] + .06)
    return g + k.joint(.055, .19, "dark_steel", "orange").at(*b) + k.joint(.05, .17, "dark_steel", "steel").at(0, -.06, 2.36)


# ---------------------------------------------------------------- head
def _head(m):
    """Cap, mask, and one eye that has been magnified for the operation."""
    h = m.part("head", lean((0, .20, .05)), "body")
    skull = k.loft([(k.rect2(w, d, min(w, d) * .4, 5), (0, y, z)) for z, w, d, y in ((-.30, .20, .20, .04), (-.20, .34, .34, .02), (.0, .43, .42, .03), (.17, .45, .45, .04), (.27, .36, .37, .05), (.31, .18, .19, .05))], "putty", sharp=70)
    g = skull + k.lathe([(.235, .0), (.245, .03), (.235, .12), (.17, .20), (.0, .235)], 22, "teal", sharp=80).scale(1, 1.0, 1).rot(x=-7).at(0, .04, .15) + k.torus(.236, .018, 22, 6, "teal").rot(x=-7).at(0, .04, .165)
    g += k.lumpy(k.sphere(.07, 10, 7, "teal"), .02, 14, 3).at(0, .28, .20)
    # mask with pleats and loops
    mask = k.loft([(k.rect2(w, d, .06, 3), (0, y, z)) for z, w, d, y in ((-.315, .20, .15, -.05), (-.24, .36, .26, -.06), (-.13, .43, .30, -.075), (-.05, .41, .24, -.075))], "teal", sharp=60)
    g += mask + k.Geo.join(k.tube([(-.20, -.10, z + .03), (-.13, -.212, z), (0, -.236, z - .012), (.13, -.212, z), (.20, -.10, z + .03)], .008, 5, "bone", 3) for z in (-.09, -.145, -.20))
    for s in (-1, 1):
        g += k.tube([(s * .19, -.08, -.06), (s * .235, .06, .0), (s * .205, .12, -.12), (s * .17, -.02, -.22)], .008, 5, "bone", 3) + k.cyl(.05, .035, .01, 12, "putty_dark").stand("left" if s > 0 else "right").at(s * .205, .05, .02)
    # the arm the magnifier rides on
    g += k.segment((.225, .06, .08), (.30, -.18, .14), .014, .012, "steel", "box") + k.joint(.028, .06, "dark_steel", "orange", axis="z").at(.225, .06, .08) + k.joint(.024, .05, "dark_steel", "orange", axis="z").at(.30, -.18, .14)
    h.add(lean(g))
    _magnifier(m)
    # the other eye, unassisted
    at = (-.125, -.188, .075)
    eye = k.disc(.055, "black_glass", 16, .004) + k.slab([(-.036, -.012), (.036, -.018), (.036, .012), (-.036, .004)], .008, .002, mat="led_white", back=False).at(0, -.004, 0) + k.box(.14, .05, .030, .010, 1, "putty").rot(y=14).at(0, -.012, .046)
    eye += k.box(.12, .04, .022, .008, 1, "putty").rot(y=-6).at(0, -.010, -.040)
    m.part("eye_R", lean(at), "head").add(lean(eye.rz(-10).at(*at)))


def _magnifier(m):
    """Five dioptres. It can see your warranty."""
    at = (.125, -.300, .105)
    g = open_lathe([(.180, 0), (.225, .0), (.240, .02), (.240, .075), (.215, .095), (.185, .095), (.175, .02)], 30, "bone", edge=(1, 2, 3), sharp=45).stand("front")
    g += k.torus(.200, .014, 30, 6, "led_white").stand("front").at(0, -.094, 0)
    g += k.slab(k.circle2(.180, 26), .010, 0, mat="black_glass", back=False).at(0, -.022, 0)
    iris = k.slab(k.circle2(.128, 24), .012, .004, mat="teal", back=False).at(0, -.032, 0) + k.ring(k.quad(.008, .042, "frost", 0, .094, .0128), 14, "y").at(0, -.032, 0)
    g += iris + k.slab(k.circle2(.066, 20), .010, .003, mat="black_glass", back=False).at(0, -.043, 0) + k.disc(.022, "led_white", 10, .0535).at(.036, 0, .042)
    lid = k.slab([(-.170, .055), (.170, .085), (.135, .130), (.05, .176), (-.05, .176), (-.135, .130)], .014, .004, mat="putty", back=False).at(0, -.050, 0)
    m.part("eye_L", lean(at), "head").add(lean((g + lid).rz(10).at(*at)))


# ---------------------------------------------------------------- hands
def _sleeve(sh, el, wr, r=.105, mat="bone"):
    g = k.segment(sh, el, r, r * .88, mat, "tube") + k.sphere(r * .98, 12, 8, mat).at(*sh) + k.sphere(r * .90, 12, 8, mat).at(*el)
    d = tuple(wr[j] - el[j] for j in range(3))
    l = math.dist(el, wr)
    return g + k.lathe([(r * .86, 0), (r * .92, l * .45), (r * 1.08, l * .74), (r * .86, l * .76)], 16, mat, sharp=70).aim(d).at(*el) + k.cyl(r * .55, l * .30, .006, 12, "steel").aim(d).at(*[el[j] + d[j] * .70 for j in range(3)])


def _iron(grip, l=.62):
    """One finger. Root at z=0, tip hot."""
    g = k.lathe([(.024, 0), (.032, .02), (.030, .10), (.036, .18), (.030, .22), (.044, .235), (.044, .25), (.020, .262)], 12, [grip] * 4 + ["graphite"] * 3, edge=(4, 5), sharp=50)
    g += k.cyl(.015, l * .34, .002, 8, "steel").at(0, 0, .25) + k.cyl(.020, .03, .004, 8, "brass").at(0, 0, .25 + l * .30)
    return g + k.lathe([(.013, 0), (.015, .03), (.006, .115), (0, .13)], 8, ["copper", "led_amber", "led_amber"], sharp=60).at(0, 0, .25 + l * .34)


def _iron_hand(m):
    """Near hand, spread. All four are plugged in."""
    sh, el, wr = (.42, .10, 1.72), (.80, .10, 1.38), (.72, -.34, 1.44)
    a = m.part("arm_L", sh, "body", pose=P)
    g = _sleeve(sh, el, wr)
    palm = k.box(.24, .11, .17, .04, 2, "teal").at(0, 0, .09) + k.cyl(.062, .05, .012, 14, "graphite")
    roots, ends = [], []
    for i, (x, a_, tilt, c) in enumerate(((-.095, -30, 12, "orange"), (-.034, -9, 3, "oxblood"), (.030, 11, 3, "yellowed"), (.090, 32, 12, "orange"))):
        palm += _iron(c, (.52, .62, .60, .50)[i]).rot(x=tilt, y=a_).at(x, -.02, .155)
        roots.append((x, .055, .14))
    palm += (k.segment((0, 0, 0), (.10, -.05, .10), .036, .030, "teal", "tube") + k.sphere(.034, 10, 7, "teal").at(.10, -.05, .10)).rot(z=-8).at(.10, -.04, .03).mirror()
    pose = k.Pose(x=30, z=-10, move=wr)
    g += pose(palm)
    for i, q in enumerate(roots):
        s = pose(q)
        g += k.cable(s, (.10 - i * .062, -.325, 1.40), .0095, a_dir=(-.02 + .03 * i, .16, .10), b_dir=(.06, -.20 - .03 * i, -.14 - .03 * i), mat=("oxblood", "graphite", "graphite", "oxblood")[i], seg=5, n=12)
    a.add(g)


def _tweezer_hand(m):
    """Far hand: the patient, or part of it."""
    sh, el, wr = (-.42, .10, 1.72), (-.76, .04, 1.44), (-.66, -.38, 1.62)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(_sleeve(sh, el, wr), k.hand(.17, "grip", "teal", "graphite").mirror().rot(x=36, z=-10).at(*wr))
    tip = (wr[0] + .02, wr[1] - .30, wr[2] + .34)
    leg = k.slab([(-.013, 0), (.013, 0), (.010, .30), (.002, .46), (-.004, .46), (-.010, .30)], .010, .003, mat="steel")
    tw = leg.rot(y=6).at(-.045, 0, 0) + leg.mirror().rot(y=-6).at(.045, 0, 0) + k.box(.10, .014, .05, .006, 1, "steel").at(0, -.005, .0)
    a.add(tw.rot(x=42, z=-10).at(wr[0] + .01, wr[1] - .06, wr[2] + .04))
    organ = k.chip_qfp(.17, 7, .04, text="0").stand("front") + k.disc(.026, "led_red", 12, .044).at(0, 0, .0)
    organ += k.Geo.join(k.tube([(x, .0, -.08), (x + .01, .01, -.15), (x - .012, .0, -.15 - l)], .007, 5, c, 2) for x, l, c in ((-.05, .09, "oxblood"), (0, .15, "copper"), (.045, .06, "oxblood")))
    a.add(organ.rot(y=10, z=-8).at(tip[0], tip[1] - .02, tip[2] + .02))


# ---------------------------------------------------------------- drip stand and legs
def _drip(m):
    """Local anaesthetic. It is coolant. You may feel nothing."""
    x, y = -.30, .52
    top = (x, y, 2.62)
    g = k.cyl(.017, 1.66, .003, 8, "steel").at(x, y, .96) + k.box(.10, .16, .05, .012, 1, "dark_steel").at(x, y - .08, 1.20) + k.box(.10, .16, .05, .012, 1, "dark_steel").at(x, y - .10, 1.62)
    g += k.tube([(x - .19, y, 2.56), (x - .20, y, 2.64), (x - .12, y, 2.62), (x, y, 2.61), (x + .12, y, 2.62), (x + .20, y, 2.64), (x + .19, y, 2.56)], .011, 6, "steel", 3)
    m.parts["body"].add(g)
    b = m.part("cable_drip", (x + .19, y, 2.57), "body", pose=P)
    bag = k.loft([(k.rect2(w, d, min(w, d) * .45, 3), (0, 0, z)) for z, w, d in ((-.40, .06, .04), (-.36, .20, .09), (-.18, .23, .11), (-.05, .19, .06), (-.02, .16, .02))], "teal", sharp=70)
    bag += k.label(.13, .10, "NUMB", bar="oxblood", lines=1, seed=9).at(0, -.056, -.19) + k.cyl(.016, .05, .003, 8, "bone").at(0, 0, -.445) + k.torus(.016, .004, 10, 4, "steel").stand("front").at(0, 0, .0)
    b.add(bag.rot(z=18).at(x + .19, y, 2.55), k.cable((x + .19, y, 2.10), (.02, .26, 1.86), .009, a_dir=(0, 0, -.45), b_dir=(.10, .22, .02), mat="teal", seg=5, n=12))


def _legs(m):
    """Lamp stands in clogs. He is told they are very comfortable."""
    for name, s, yk, yf in (("leg_L", 1, -.10, -.06), ("leg_R", -1, .06, .16)):
        hip, knee, ank = (s * .15, .10, .84), (s * .20, yk, .48), (s * .19, yf, .13)
        g = k.limb([hip, knee, ank], .040, .9, "steel", "dark_steel", "orange", style="piston", last=True)
        clog = k.loft([(k.rect2(.18, .37, .08, 4), (0, -.06, .03)), (k.rect2(.165, .33, .075, 4), (0, -.055, .10)), (k.rect2(.12, .20, .055, 4), (0, -.03, .145))], "orange", sharp=60)
        clog += k.loft([(k.rect2(.17, .36, .075, 4), (0, -.06, .0)), (k.rect2(.185, .375, .08, 4), (0, -.06, .032))], "rubber", sharp=60)
        clog += k.Geo.join(k.disc(.012, "graphite", 8, .001).face("top").rot(x=14).at(x, y, .137) for x, y in ((-.035, -.14), (0, -.155), (.035, -.14), (-.018, -.115), (.018, -.115)))
        m.part(name, hip).add(g + clog.rz(16 if s > 0 else -8).at(ank[0], ank[1], 0))
