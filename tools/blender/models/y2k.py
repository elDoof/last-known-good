"""Y2K: two digits, dressed for the occasion. It is 11:58. It has been 11:58 for some time."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=24, el=5, lens=58)
DX, ZL = .76, 2.62                                       # half the spacing of the nines, height of their loops
RX, RZ, SW, SD = .53, .60, .40, .52                      # loop radii, stroke width and depth
P = k.Pose(x=3, about=(0, 0, 0))


def build():
    m = k.Model("y2k", "boss")
    m.part("body", (0, .1, 1.2), pose=P).add(_nine(-1), _nine(1), _bridge(), _mast())
    _eyes(m)
    _mouth(m)
    _hats(m)
    _halo(m)
    _arms(m)
    _shoes(m)
    m.marker("fx_cast", P((0, -1.2, 2.6)))
    m.marker("fx_hit", P((0, -.5, 2.3)))
    return m


# ---------------------------------------------------------------- numerals
def _loop(n=28, r=0.0):
    return [((RX + r) * math.cos(math.tau * i / n), 0, ZL + (RZ + r) * math.sin(math.tau * i / n)) for i in range(n)]


def _tail(r=0.0):
    return [(float(x) + r, 0, float(z)) for x, _, z in k.curve_pts([(RX, 0, ZL + .02), (RX + .005, 0, 2.05), (RX - .06, 0, 1.40), (RX - .22, 0, .80), (RX - .40, 0, .30)], 5)]


def _nine(s):
    """Sheet-metal numeral with a lamp channel down the front. Two digits were considered plenty."""
    up, f = (0, -1, 0), -SD / 2
    shell = k.sweep(k.rect2(SW, SD, .055, 2), _loop(), "oxblood", closed=True, up=up, sharp=40) + k.sweep(k.rect2(SW * .96, SD * .98, .055, 2), _tail(), "oxblood", up=up, sharp=40)
    shell = c.paint(shell, "bone", lambda x, y, z: y < f + .035)
    ch = k.sweep(k.rect2(SW * .60, .020), _loop(), "graphite", closed=True, up=up, sharp=40).at(0, f - .006, 0) + k.sweep(k.rect2(SW * .60, .018), _tail(), "graphite", up=up, sharp=40).at(0, f - .003, 0)
    bulbs, rng, pts = k.Geo(), random.Random(3 + s), []
    for i in range(16):
        a = math.tau * (i + .5) / 16
        pts.append((RX * math.cos(a), ZL + RZ * math.sin(a)))
    t = _tail()
    pts += [(t[j][0], t[j][2]) for j in range(6, len(t), 2)]
    for i, (x, z) in enumerate(pts):
        mat = "led_amber" if i % 2 else ("led_white" if rng.random() < .55 else "bone")
        bulbs += k.dome(.040, .042, 10, 3, mat, base=False).stand("front").at(x, f - .016, z) + k.cyl(.052, .014, .003, 10, "brass").stand("front").at(x, f - .010, z)
    seams = k.Geo.join(k.box(SW + .012, .03, .03, .006, 1, "brass").at(x, SD / 2 - .02, z) for x, z in ((RX - .02, 1.70), (RX - .16, .98)))
    return (shell + ch + bulbs + seams).at(s * DX, 0, 0)


def _bridge():
    """The bar that keeps the two of them from being anything else."""
    g = k.box(1.70, .20, .16, .03, 2, "graphite").at(.05, .10, 1.62) + k.box(1.60, .16, .12, .03, 2, "graphite").at(.10, .10, 1.10)
    for x in (-.24, 1.26):
        g += k.bolt(.045, .03, "brass").stand("front").at(x - .02, -.27, 1.62)
    back = k.slab(k.rect2(.80, .54, .04, 3), .06, .014, mat="putty").face("back").at(.05, .19, 1.38) + k.vents(.44, .20, 5, "putty").face("back").at(.05, .25, 1.46) + k.label(.46, .16, "YEAR: 2 DIGITS MAX", bar="oxblood", lines=1).face("back").at(.05, .251, 1.24)
    return g + back + k.cable((.05, .28, 1.14), (-.55, 1.00, .045), .034, a_dir=(0, .3, -.1), b_dir=(.3, -.05, .2), mat="graphite", seg=7, n=11)


def _mast():
    g = k.tube([(0, .22, 1.70), (0, .40, 2.40), (0, .30, 3.30), (0, .08, 4.06)], .030, 8, "dark_steel", 5)
    return g + k.box(.18, .10, .10, .02, 1, "graphite").at(0, .24, 1.72)


# ---------------------------------------------------------------- face
def _eyes(m):
    """Wide open since the late nineties."""
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * DX, .02, ZL)
        e = k.sphere(.375, 28, 18, "bone").scale(.95, .72, 1.08)
        look = k.lathe([(.205, 0), (.200, .022), (.150, .040), (0, .052)], 26, ["oxblood", "oxblood", "black_glass"], sharp=70).stand("front").at(0, -.235, 0) + k.ring(k.quad(.010, .055, "orange", 0, .176, .040), 14, "y").at(0, -.232, 0)
        look += k.disc(.030, "led_white", 10, .056).at(.060, -.232, .070) + k.dome(.055, .02, 14, 3, "led_amber", base=False).stand("front").at(0, -.283, 0)
        aim = look.rot(x=-6 if s > 0 else 4, z=9 if s > 0 else 15)
        lid = c.shade(.335, .13, s * 7, "oxblood", 22).at(0, -.150, .07) if s < 0 else c.shade(.335, .10, -10, "oxblood", 22).at(0, -.150, .13)
        m.part(name, at, "body", pose=P).add((e + aim).at(*at))
        m.parts["body"].add(lid.at(*at))


def _mouth(m):
    """Counting under its breath."""
    x0, z0, y = .02, 1.60, -.30
    m.parts["body"].add(k.slab(k.round2([(-.66, -.02), (.66, -.02), (.74, .20), (-.74, .20)], .05, 3), .16, .035, mat="oxblood").at(x0, y + .10, z0), k.box(1.18, .05, .11, .012, 2, "black_glass").at(x0, y - .02, z0 - .03))
    for i in range(9):
        m.parts["body"].add(k.box(.120, .06, .135, .020, 2, "keycap" if i != 6 else "gold_pin").at(x0 - .516 + i * .129, y - .035, z0 - .052))
    m.parts["body"].add(k.slab([(-.50, -.16), (-.36, -.24), (0, -.285), (.36, -.24), (.50, -.16), (.52, -.04), (-.52, -.04)], .03, 0, mat="black_glass").at(x0, y + .14, z0))
    j = m.part("jaw", (x0, y + .25, z0 - .42), "body", pose=P)
    o = [(-.66, -.16), (-.46, -.32), (0, -.385), (.46, -.32), (.66, -.16), (.57, -.12), (0, -.235), (-.57, -.12)]
    j.add(k.slab(k.round2(o, .035, 3), .17, .035, mat="oxblood").at(x0, y + .10, z0 + .01), k.slab([(-.58, -.13), (-.40, -.25), (0, -.30), (.40, -.25), (.58, -.13), (.58, -.05), (-.58, -.05)], .08, 0, mat="black_glass").at(x0, y + .09, z0 + .01))
    for i in range(7):
        u = -1 + i / 3
        j.add(k.box(.125, .055, .110, .018, 2, "keycap").ry(-16 * u).at(x0 + u * .400, y - .030, z0 - .185 + .070 * u * u))


def _hats(m):
    """One of them took the invitation seriously."""
    top = ZL + RZ + SW / 2
    a = m.part("antenna_hat", (DX, 0, top - .02), "body", pose=P)
    hat = k.lathe([(.40, 0), (.43, .015), (.43, .035), (.27, .045), (.255, .06), (.262, .18), (.285, .50), (.285, .53), (0, .535)], 32, ["black_glass"] * 4 + ["oxblood"] + ["black_glass"] * 4, sharp=40, edge=(7,))
    card = k.slab(k.rect2(.17, .11, .008, 1), .006, 0, mat="paper") + k.print_text("00?", .062, "oxblood").at(0, -.006, 0)
    a.add((hat + card.rot(x=-4, y=-10, z=14).at(.07, -.272, .14)).rot(x=-3, y=9).at(DX + .02, .0, top - .03))
    b = m.part("antenna_cone", (-DX, 0, top - .02), "body", pose=P)
    cone = k.lathe([(.20, 0), (.205, .014), (.012, .50), (0, .505)], 24, ["yellowed", "yellowed", "yellowed"], sharp=60) + k.lumpy(k.sphere(.060, 10, 7, "orange"), .03, 26, 5).at(0, 0, .52)
    dots = k.Geo.join(k.disc(.032, "oxblood", 8, .003).rot(x=-21).at(0, -.203 + z * .40, z).rz(t) for t, z in ((14, .10), (64, .22), (-34, .20), (112, .11), (-78, .10), (20, .32)))
    b.add((cone + dots).rot(x=4, y=-13).at(-DX - .04, 0, top - .02))


def _halo(m):
    """Every page torn off since. They have not finished landing."""
    r = 1.62
    o = m.part("orbit_calendars", P((0, .06, 4.10)), "body")  # level, so that it turns about the true vertical
    g = k.torus(r, .022, 54, 7, "brass") + k.torus(r - .09, .012, 54, 6, "brass") + k.lathe([(.05, -.06), (.10, -.03), (.10, .03), (.04, .07), (0, .08)], 16, "brass", sharp=45)
    g += k.ring(k.segment((.08, 0, 0), (r, 0, 0), .014, .012, "brass", "tube"), 4, "z", 20)
    rng, months = random.Random(11), ("DEC", "JAN", "DEC", "NOV", "DEC", "DEC", "JAN", "OCT", "DEC", "FEB", "DEC", "SEP")
    for i in range(12):
        drop = (.02, .26, .10, .38, .04, .20)[i % 6]
        page = c.day_page(.40, .46, ("31", "01", "30", "28", "31", "29")[i % 6], months[i], ("oxblood", "teal", "graphite")[i % 3], .008)
        page += k.quad(.40, .46, "paper", lift=.001).face("back") + k.print_text("99", .20, "putty_dark").face("back").at(0, .002, -.04)
        p = page.at(0, 0, -.21).rot(x=rng.uniform(-22, 6), y=rng.uniform(-16, 16), z=rng.uniform(-24, 24)).at(0, -r, -.05 - drop)
        thread = k.cyl(.005, drop + .06, 0, 5, "steel").at(0, -r, -drop - .055) + k.box(.07, .035, .05, .008, 1, "graphite").at(0, -r, -.055 - drop)
        g += (p + thread).rz(i * 30 + 8)
    o.add_local(g.rot(x=-6))


# ---------------------------------------------------------------- limbs
def _sleeve(pts):
    d = [b - a for a, b in zip(pts[1], pts[2])]
    g = k.joint(.105, .17, "graphite", "brass", "y").at(*pts[0]) + k.limb(pts, .078, .92, "black_glass", "graphite", "brass", first=False)
    return g + k.lathe([(.082, 0), (.098, .01), (.098, .085), (.080, .095)], 16, "paper", sharp=50).aim(tuple(d)).at(*[a + v * .80 for a, v in zip(pts[1], d)])


def _arms(m):
    pts = ((1.34, .02, 2.05), (1.82, -.08, 1.72), (1.72, -.66, 1.98))
    a = m.part("arm_L", pts[0], "body", pose=P)
    a.add(_sleeve(pts), k.hand(.28, "grip", "paper", "bone").mirror().aim((-.05, -.5, 1)).at(*pts[2]))
    top = (1.70, -.86, 2.10)
    w = m.part("antenna_watch", top, "arm_L", pose=P)
    r = .27
    case = k.cyl(r * 1.13, .09, .03, 30, "brass").stand("front").at(0, .055, 0) + c.dial(r, "paper", "graphite", True, "brass").at(0, -.034, 0)
    case += c.clock_hand(.145, .038, "graphite", .12, .008).ry(-1).at(0, -.048, 0) + c.clock_hand(.215, .028, "graphite", .12, .007).ry(-12).at(0, -.058, 0)
    case += k.cyl(.034, .055, .010, 12, "brass").at(0, 0, r * 1.10) + k.torus(.055, .012, 16, 6, "brass").stand("front").at(0, 0, r * 1.10 + .095)
    links = c.chain([(top[0], top[1], top[2] + .02), (top[0], top[1], top[2] - .34)], .080, .050, .010, ("brass",), 0, 4, 6)
    w.add(links, case.rz(32).at(top[0], top[1], top[2] - .74))
    pts = ((-1.34, .02, 2.05), (-1.78, -.06, 1.62), (-1.52, -.62, 1.58))
    b = m.part("arm_R", pts[0], "body", pose=P)
    b.add(_sleeve(pts), k.hand(.28, "grip", "paper", "bone").aim((.05, -.5, 1)).at(*pts[2]))
    form = k.slab(k.rect2(.70, .50, .02, 2), .022, .005, mat="paper") + k.quad(.70, .10, "teal", 0, .20, .0228) + k.print_text("DATE FIELD", .058, "paper").at(0, -.0225, .20)
    form += k.print_text("19", .24, "graphite").at(-.165, -.022, .0) + k.Geo.join(k.slab(k.rect2(.135, .22, .01, 1), .006, .001, [k.rect2(.115, .20, .006, 1)], 1, "graphite", False).at(x, -.022, .0) for x in (.085, .235))
    form += k.quad(.56, .010, "graphite", 0, -.165, .023) + k.print_text("TWO WILL DO", .038, "oxblood").at(0, -.022, -.205) + k.tape_strip(.20, .06, "yellowed", 4).ry(38).at(.30, -.022, .22)
    b.add(form.rot(x=-10, y=-6, z=18).at(-1.46, -.84, 1.80))


def _shoes(m):
    """Patent leather. It was that sort of party."""
    x, _, z = _tail()[-1]
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        px = s * DX + x
        spat = k.lathe([(.235, .12), (.250, .15), (.215, .34), (.225, .37)], 20, "bone", sharp=50, edge=(1, 2)).scale(1, 1.12, 1) + k.Geo.join(k.dome(.018, .014, 8, 2, "graphite", base=False).stand("left").at(.235 - i * .010, -.05, .19 + i * .065) for i in range(3))
        shoe = k.hull([(xx * w, y, zz) for xx in (-1, 1) for w, y, zz in ((.19, .26, .03), (.19, .26, .14), (.22, .0, .03), (.20, .0, .17), (.21, -.38, .03), (.16, -.40, .12), (.11, -.56, .03), (.09, -.55, .09))], .045, 3, "black_glass") + k.box(.44, .28, .05, .012, 1, "rubber").at(0, .14, .025) + k.box(.40, .54, .03, .012, 1, "rubber").at(0, -.26, .015)
        m.part(name, (px, 0, .36)).add((spat + shoe).rz(s * 9).at(px, .02, 0))
