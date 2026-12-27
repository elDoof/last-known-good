"""Loan Shark: every laptop it ever repossessed, closed round one appetite. It has already approved you."""
import math

import kit as k
from models.ransomware_esq import shoe

SHOT = dict(az=28, el=5)
P = k.Pose(x=8, z=14, about=(0, 0, .60))
HEAD = k.Pose(x=-3, z=8, move=(0, .02, 1.93))
LID = k.Pose(x=-21)      # upper jaw, open about the hinge
DECK = k.Pose(x=13)      # lower jaw


def build():
    m = k.Model("loan_shark", "elite")
    m.part("body", (0, .05, .62), pose=P).add(_belly(), _shells(), _suit(), _dorsal())
    _head(m)
    _jaw(m)
    _tail(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -1.0, 1.9)))
    m.marker("fx_hit", P((0, -.4, 1.4)))
    return m


def lean(g):
    return P(HEAD(g))


# ---------------------------------------------------------------- laptop parts
def plan(l, w, back=.16):
    """Snout seen from above: hinge end at z=-back, nose at z=l."""
    half = [(w * .50, -back), (w * .54, l * .30), (w * .41, l * .66), (w * .15, l * .97)]
    return k.round2(half + [(-x, z) for x, z in reversed(half)], .045, 3)


def shell(w, h, mat, d=.065, seed=0):
    """A closed laptop hung up by its hinge: lid, base, rubber gap, a row of ports down the left edge."""
    g = k.slab(k.rect2(w, h, .055, 3), d * .46, .012, mat=mat).at(0, -d * .54, 0) + k.slab(k.rect2(w * .985, h * .985, .05, 3), d * .5, .010, seg=1, mat="graphite")
    g += k.cyl(.020, w * .62, .004, 8, "dark_steel").stand("left").at(-w * .31, -d * .5, h / 2)
    for i in range(3):
        g += k.quad(.022, (.040, .058, .032)[(i + seed) % 3], "black_glass").face("left").at(w / 2 - .0025, -d * .24, -h * .22 + i * .095)
    return g


def fangs(lip, n, h, down):
    """Shark teeth along a lip path, every third one longer, two of them gold."""
    seg = [math.dist(a, b) for a, b in zip(lip, lip[1:])]
    total, out = sum(seg), k.Geo()
    for i in range(n):
        s = total * (i + .5) / n
        for a, b, l in zip(lip, lip[1:], seg):
            if s <= l:
                break
            s -= l
        p = [a[j] + (b[j] - a[j]) * s / l for j in range(3)]
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        hh = h * (1.35 if i % 3 == 1 else 1.0)
        t = k.slab([(-.043, 0), (.043, 0), (.010, hh)], .026, 0, seg=1, mat="brass" if i in (3, 10) else "bone").at(0, .013, 0)
        out += (t.rx(180) if down else t).rz(yaw).at(*p)
    return out


# ---------------------------------------------------------------- body
def _belly():
    """The pale side. Shirt front, always ironed."""
    secs = ((.62, .50, .44, .08), (.80, .66, .54, .06), (1.10, .76, .60, .03), (1.42, .84, .62, .02), (1.70, .74, .56, .02), (1.90, .46, .42, .02))
    g = k.loft([(k.rect2(w, d, min(w, d) * .36, 4), (0, y, z)) for z, w, d, y in secs], "bone", sharp=70)
    return g + k.box(.56, .48, .10, .03, 2, "cloth_dark").at(0, .08, .62)


def _shells():
    """Overlapped like scales, oldest at the bottom."""
    g = k.Geo()
    for i, (z, w, mat, y) in enumerate(((.86, .66, "steel", .345), (1.12, .76, "graphite", .345), (1.38, .84, "teal", .335), (1.64, .80, "graphite", .300))):
        g += shell(w, .40, mat, seed=i).face("back").rot(x=8).at(0, y, z)
    for s in (-1, 1):
        for i, (z, w, mat, x) in enumerate(((.82, .42, "teal", .325), (1.08, .46, "putty_dark", .372), (1.34, .50, "graphite", .412), (1.60, .52, "teal", .410))):
            side = shell(w, .38, mat, .055, i).face("left").rot(y=9).at(x, .07, z)
            g += side if s > 0 else side.mirror()
    g += k.vents(.26, .13, 4, "graphite").face("left").rot(y=9).at(.468, .09, 1.35) + k.label(.26, .16, "REPOSSESSED", bar="oxblood", lines=2, seed=4).face("left").rot(x=4, y=9).at(.474, .06, 1.62)
    g += k.label(.20, .13, "NOT YOURS", lines=1, seed=6).face("left").rot(x=-5, y=9).at(.430, .10, 1.09) + k.barcode(.20, .07, 3).face("left").rot(y=9).at(.383, .10, .84)
    return g


def _suit():
    """Lapels, tie, and a buckle that shows what you owe."""
    lap = k.slab([(.09, -.54), (.33, -.50), (.36, .20), (.24, .32), (.12, .20), (.17, .12), (.07, .02)], .055, .014, mat="cloth_dark").both()
    g = lap.rot(x=-4).at(0, -.262, 1.42)
    col = k.slab([(.02, .0), (.19, .05), (.17, .16), (.03, .10)], .03, .008, mat="paper").both()
    g += col.rot(x=-10).at(0, -.262, 1.70)
    tie = k.slab([(-.052, .02), (.052, .02), (.036, -.07), (-.036, -.07)], .040, .010, mat="oxblood") + k.slab([(-.034, -.07), (.034, -.07), (.082, -.52), (0, -.62), (-.082, -.52)], .026, .008, mat="oxblood")
    g += (tie + k.cyl(.036, .012, .003, 16, "brass").stand("front").at(0, -.026, -.24) + k.print_text("%", .052, "graphite").at(0, -.0385, -.24)).rot(x=-3).at(0, -.300, 1.74)
    return g + k.box(.62, .035, .075, .01, 1, "graphite").at(0, -.212, .745) + k.sevenseg("25", .115, "led_red").at(0, -.232, .745) + k.slab(k.rect2(.27, .19, .02, 2), .012, .004, [k.rect2(.21, .145, .01, 1)], 1, "brass", False).at(0, -.236, .745)


def _dorsal():
    """Lid, standing open. Cracked in the 2004 season."""
    fin = k.round2([(-.02, -.02), (.40, -.52), (.52, -.48), (.80, .44), (.68, .52), (.40, .38)], .040, 3)
    g = k.slab(fin, .055, .014, mat="teal").face("left").at(-.027, 0, 0)
    inner = k.inset2(fin, .045)
    g += k.slab(inner, .004, 0, mat="black_glass", back=False).face("left").at(.0285, 0, 0) + k.slab(inner, .004, 0, mat="black_glass", back=False).face("right").scale(1, -1, 1).at(-.0285, 0, 0)
    crack = ((.24, -.12), (.40, .02), (.37, .14), (.56, .30))
    g += k.Geo.join(k.segment((.033, a[0], a[1]), (.033, b[0], b[1]), .004, .003, "frost", "box") for a, b in zip(crack, crack[1:]))
    g += k.cyl(.040, .16, .008, 10, "dark_steel").aim((0, .36, -.38)).at(0, .12, -.13)
    g += k.label(.17, .10, "REPO", bar="orange", lines=1, seed=7).face("left").rot(x=-24).at(.033, .40, -.20)
    return g.at(0, .24, 1.86)


# ---------------------------------------------------------------- head
def _head(m):
    """Three lids deep. The nose is the oldest part."""
    h = m.part("head", lean((0, .10, -.10)), "body")
    g = k.slab(plan(1.20, .92), .085, .020, mat="teal").face("bottom").at(0, 0, .085)
    g += k.slab(plan(.98, .76), .080, .022, mat="graphite").face("bottom").at(0, 0, .160) + k.slab(plan(.66, .56), .070, .022, mat="teal").face("bottom").at(0, .01, .225)
    g += k.Geo.join(k.disc(.022, "black_glass", 9, .001).face("top").rot(x=0).at(s * .075, -1.06, .0855) for s in (-1, 1)) + k.quad(.10, .10, "steel").face("top").at(0, -.34, .2255)
    # panel, still warm
    lcd = [(x * .88, z * .90 + .01) for x, z in plan(1.20, .92, .02)]
    g += k.slab(lcd, .010, 0, mat="black_glass", back=False).face("bottom") + k.slab([(-.32, .10), (.32, .10), (.36, .34), (.27, .70), (-.27, .70), (-.36, .34)], .006, 0, mat="led_amber", back=False).face("bottom").at(0, 0, -.010)
    g += k.print_text("APPROVED", .118, "graphite").face("bottom").at(0, -.47, -.0165) + k.print_text("subject to teeth", .044, "graphite").face("bottom").at(0, -.345, -.0165)
    lip = [(.47, -.10, .0), (.485, -.37, 0), (.365, -.79, 0), (.135, -1.150, 0), (-.135, -1.150, 0), (-.365, -.79, 0), (-.485, -.37, 0), (-.47, -.10, 0)]
    g += fangs(lip, 17, .125, True)
    h.add(lean(LID(g)))
    h.add(lean(k.cyl(.070, .96, .012, 16, "dark_steel").stand("left").at(-.48, 0, .0) + k.Geo.join(k.cyl(.082, .10, .010, 16, "steel").stand("left").at(x, 0, 0) for x in (-.40, -.05, .30))))
    h.add(lean(k.box(.56, .42, .30, .06, 2, "bone").at(0, .06, -.12) + k.slab(k.rect2(.60, .30, .05, 3), .03, 0, mat="black_glass", back=False).at(0, -.10, -.03)))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .375, -.60, .150)
        eye = k.sphere(.092, 16, 10, "black_glass") + k.slab([(-.060, -.016), (.066, -.012), (.060, .024), (-.054, .010)], .008, .002, mat="led_amber", back=False).at(0, -.087, .004)
        brow = k.box(.23, .13, .045, .014, 2, "graphite").rot(x=8, y=20).at(-.004, -.012, .078)
        g = (eye + brow).rz(44).at(0, 0, 0) + k.ringcyl(.106, .080, .05, .010, 18, "dark_steel").stand("front").rz(44).at(.012, .012, 0)
        g = g if s > 0 else g.mirror()
        m.part(name, lean(LID(at)), "head").add(lean(LID(g.at(*at))))


def _jaw(m):
    """Keyboard, palm rest, tongue. The keys that spell NO have been removed."""
    j = m.part("jaw", lean((0, 0, 0)), "head")
    g = k.slab(plan(1.02, .88), .075, .020, mat="putty").face("bottom").at(0, 0, -.045) + k.slab(plan(.84, .70), .070, .022, mat="bone").face("bottom").at(0, .01, -.112)
    well = [(x * .84, z) for x, z in ((-.40, .14), (.40, .14), (.42, .30), (.37, .52), (-.37, .52), (-.42, .30))]
    g += k.slab(well, .008, 0, mat="graphite", back=False).face("top").scale(1, -1, 1).at(0, 0, -.045)
    key = k.box(.070, .070, .036, .010, 1, "keycap", taper=(.80, .80))
    for r, (y, n) in enumerate(((-.20, 8), (-.29, 8), (-.38, 8), (-.47, 7))):
        for i in range(n):
            if (r, i) in ((1, 5), (2, 2)):
                continue
            c = "orange" if (r, i) == (3, 6) else "keycap_dark" if i in (0, n - 1) else "keycap"
            g += key.mat(c).at((i - (n - 1) / 2) * .080, y, -.024)
    g += k.slab(k.rect2(.24, .34, .09, 4), .040, .016, mat="oxblood", back=False).face("top").rot(x=-5).at(0, -.76, -.052) + k.quad(.008, .20, "graphite").face("top").rot(x=-5).at(0, -.74, -.0105)
    lip = [(.445, -.10, -.045), (.455, -.32, -.045), (.345, -.67, -.045), (.125, -.975, -.045), (-.125, -.975, -.045), (-.345, -.67, -.045), (-.455, -.32, -.045), (-.445, -.10, -.045)]
    j.add(lean(DECK(g + fangs(lip, 14, .115, False))))


# ---------------------------------------------------------------- the rest of the shark
def _tail(m):
    """Ends in a laptop somebody opened too far."""
    t = m.part("tail_1", P((0, .30, .86)), "body")
    pts = [(0, .20, .92), (-.02, .56, .80), (-.06, .92, .82), (-.06, 1.12, .92)]
    g = k.tube(pts, .20, 12, "teal", 4, size=lambda t: 1.15 - .72 * t)
    for i, (y, z, w, c) in enumerate(((.46, .905, .36, "graphite"), (.66, .885, .30, "steel"), (.86, .885, .23, "graphite"))):
        g += shell(w, .30, c, .045, i).face("top").rot(x=(-14, 0, 14)[i]).at((-.01, -.03, -.05)[i], y, z + .075)
    up = k.round2([(-.05, -.02), (.12, .0), (.40, .60), (.30, .64), (.02, .28)], .025, 2)
    lo = k.round2([(-.05, .02), (.02, -.20), (.24, -.42), (.32, -.36), (.12, .02)], .025, 2)
    fl = k.slab(up, .045, .012, mat="teal") + k.slab(k.inset2(up, .035), .004, 0, mat="black_glass", back=False).at(0, -.045, 0) + k.slab(lo, .045, .012, mat="teal")
    fl += k.row(k.quad(.030, .030, "keycap", lift=.001), 3, (.052, 0, -.052)).at(.12, -.045, -.17) + k.row(k.quad(.030, .030, "keycap", lift=.001), 3, (.052, 0, -.052)).at(.075, -.045, -.215)
    fl += k.joint(.045, .09, "dark_steel", "steel", axis="y").at(.03, -.022, 0)
    t.add(P(g + fl.face("left").at(-.085, 1.10, .94)))


def _fin(s=1.0, mat="teal"):
    """Forearm fin: blade behind the elbow, in the y-z plane."""
    o = k.round2([(0, -.14), (.05, .16), (.36, .26), (.40, .20)], .02, 2)
    return k.slab([(x * s, z * s) for x, z in o], .035, .010, mat=mat).face("left").at(-.0175, 0, 0)


def _arms(m):
    # near hand: the agreement
    sh, el, wr = (.47, .02, 1.62), (.78, .14, 1.30), (.74, -.34, 1.26)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .082, .84, "cloth_dark", "graphite", "steel"), _fin().at(el[0] + .02, el[1] + .02, el[2]), k.ringcyl(.082, .05, .07, .012, 16, "paper").aim((-.04, -.48, -.04)).at(wr[0], wr[1] + .07, wr[2]))
    a.add(k.hand(.19, "grip", "teal", "bone").rot(x=58, z=6).at(*wr))
    x, y, z = wr[0], wr[1] - .16, wr[2] + .08
    c = m.part("cable_terms", P((x, y, z)), "arm_L")
    pts = [P(q) for q in ((x, y + .06, z + .10), (x, y, z), (x + .01, y - .02, z - .35), (x - .02, y - .07, z - .75))]
    x1, y1, z1 = pts[-1]
    pts += [(x1 + .02, y1 + .03, .20), (x1 + .04, y1 - .16, .035), (x1 + .08, y1 - .42, .030), (x1 + .10, y1 - .52, .10), (x1 + .09, y1 - .44, .15)]
    c.add(k.paper_strip(pts, .34, rows=2, holes=False, up=(0, -1, .4), sub=4, seed=8), P(k.label(.27, .09, "TERMS", bar="oxblood", lines=0).at(x, y - .026, z - .10)))
    # far hand: the money, before
    sh, el, wr = (-.47, .02, 1.62), (-.84, -.02, 1.46), (-.86, -.46, 1.62)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .082, .84, "cloth_dark", "graphite", "steel"), _fin().at(el[0] - .02, el[1] + .02, el[2]), k.ringcyl(.082, .05, .07, .012, 16, "paper").aim((-.02, -.44, .16)).at(wr[0], wr[1] + .07, wr[2] - .03))
    a.add(k.hand(.20, "open", "teal", "bone").mirror().rx(-58).rot(x=140, z=-6).at(*wr))
    coins = k.Geo.join(k.cyl(.066, .020, .004, 14, "gold_pin" if i % 4 else "copper").rot(x=5 * math.sin(i * 2), y=6 * math.cos(i * 3)).at(.02 * math.sin(i * 1.7), .02 * math.cos(i * 2.3), i * .0215) for i in range(7))
    coins += k.Geo.join(k.cyl(.062, .020, .004, 14, "gold_pin").rot(x=8 * i, y=-6).at(-.10 + .03 * i, .06, i * .022) for i in range(3))
    a.add(coins.at(wr[0] + .02, wr[1] - .17, wr[2] + .085))


def _legs(m):
    """Short. It does not chase. It sends letters."""
    for name, s, y, yaw in (("leg_L", 1, -.10, 22), ("leg_R", -1, .10, -6)):
        hip, knee = (s * .17, .08, .62), (s * .23, y - .04, .36)
        g = k.segment(hip, knee, .150, .125, "cloth_dark", "tube") + k.sphere(.125, 12, 8, "cloth_dark").at(*knee) + k.segment(knee, (s * .24, y, .10), .125, .110, "cloth_dark", "tube")
        m.part(name, hip).add(g + shoe(.72, "graphite", None).rz(yaw).at(s * .24, y + .01, 0))
