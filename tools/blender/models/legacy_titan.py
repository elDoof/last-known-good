"""LEGACY TITAN: nobody knows what it does. The last person who asked has a different job now."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=26, el=6)
P = k.Pose(x=4, z=10, about=(0, 0, .3))
W, D, Z0, Z1 = 1.22, .74, .42, 1.60                      # the cabinet


def build():
    m = k.Model("legacy_titan", "enemy")
    m.part("body", (0, .02, .5), pose=P).add(_cabinet(), _brow(), _switch(), _roof(), _rear())
    _eyes(m)
    _jaw(m)
    _arms(m)
    _feet(m)
    m.marker("fx_cast", P((0, -.8, 1.2)))
    m.marker("fx_hit", P((0, -.45, .95)))
    return m


def _cabinet():
    """Commissioned before the building. The building went round it."""
    g = k.box(W, D, Z1 - Z0, .055, 3, "bone").at(0, 0, (Z0 + Z1) / 2) + k.box(W + .05, D + .05, .13, .035, 3, "teal").at(0, 0, Z1 - .01) + k.box(W + .05, D + .05, .12, .035, 3, "teal").at(0, 0, Z0 + .03)
    g += k.box(W - .16, D - .12, .14, .03, 2, "graphite").at(0, 0, Z0 - .07)
    y = -D / 2
    g += k.slab(k.rect2(1.04, .50, .05, 3), .025, .008, mat="graphite", back=False).at(0, y + .004, 1.265)
    for s, side in ((1, "left"), (-1, "right")):
        g += (k.vents(.44, .34, 7, "bone").at(0, 0, 1.24) + k.screws(.58, .84, .020, "steel", "slot", skip=(1,) if s > 0 else ()).at(0, 0, 1.0)).face(side).at(s * W / 2, 0, 0)
    g += k.label(.26, .19, "ASSET 000003", bar="teal", lines=3, seed=5).face("left").rot(x=-3).at(W / 2 + .001, -.02, .70)
    return g + (k.box(.05, .02, .05, .006, 1, "brass").at(W / 2 - .10, y - .012, Z1 - .01)).both()


def _brow():
    """Status, as far as anybody can tell."""
    y = -D / 2 - .024
    g = c.lamps(11, 2, .050, .042, .0125, ("led_red", "oxblood", "graphite", "led_amber", "oxblood"), 9).at(0, y, 1.465)
    for x in (-.13, .13):
        g += k.knob(.036, .034, "bone", "oxblood").ry(-40 if x < 0 else 70).at(x, y, 1.045)
    return g + k.slab(k.rect2(.10, .20, .02, 2), .012, .003, mat="black_glass", back=False).at(0, y, 1.255) + k.Geo.join(k.quad(.066, .010, "led_amber" if i < 5 else "oxblood", 0, 1.180 + i * .022, .0128).at(0, y, 0) for i in range(8))


def _eyes(m):
    """Both needles have been in the red since handover."""
    for name, s, r, v in (("eye_L", 1, .148, .93), ("eye_R", -1, .148, .82)):
        at = (s * .285, -D / 2 - .020, 1.270)
        g = k.gauge(r, -125, 125, .68, "", "brass", "paper", 11, v) + k.dome(r * .22, .022, 14, 3, "led_red", base=False).stand("front").at(0, -.030, 0)
        lid = c.shade(r * 1.00, .070, s * -15, "teal", 20).at(0, -.012, r * .30)
        m.part(name, at, "body", pose=P).add((g + lid).at(*at))


def _jaw(m):
    """Operator's console. Nobody remembers being the operator."""
    y = -D / 2
    b = m.parts["body"]
    b.add(k.box(.98, .10, .10, .02, 2, "teal").at(0, y - .045, 1.020), k.box(.84, .06, .10, .008, 1, "black_glass").at(0, y - .02, .955))
    for i in range(8):                                   # toggles for teeth, all up
        b.add(k.box(.066, .050, .078, .012, 2, "bone" if i != 2 else "yellowed").at(-.371 + i * .106, y - .066, .940))
    j = m.part("jaw", (0, y + .02, .905), "body", pose=P)
    g = k.hull([(x * w, yy, zz) for x in (-1, 1) for w, yy, zz in ((.50, .02, .915), (.50, -.115, .905), (.47, -.250, .850), (.46, -.245, .780), (.49, .02, .740))], .022, 2, "teal")
    top = k.Geo.join(k.box(.052, .030, .038, .009, 1, ("bone", "bone", "oxblood", "bone", "yellowed", "bone", "bone")[i]).at(-.300 + i * .100, 0, 0) for i in range(7))
    g += top.rot(x=22).at(0, -.178, .900) + k.Geo.join(k.box(.060, .042, .070, .012, 2, "bone").at(-.318 + i * .106, -.062, .935) for i in range(7))
    g += k.print_text("CONSOLE", .042, "paper").rot(x=4).at(0, -.2495, .815)
    j.add(g.at(0, y, 0))


def _switch():
    """The switch."""
    y, z = -D / 2 - .002, .600
    g = k.slab(k.rect2(.25, .20, .03, 3), .030, .010, mat="graphite", back=False).at(.28, y, z) + k.rocker(.11, .15, True, "oxblood").at(.28, y - .028, z) + k.hazard(.33, .040, depth=.008).at(.28, y, z + .130)
    sign = k.slab(k.rect2(.50, .24, .008, 1), .006, 0, mat="paper") + k.print_text("DO NOT", .070, "oxblood").at(0, -.0062, .060) + k.print_text("TURN OFF", .070, "oxblood").at(0, -.0062, -.018) + k.print_text("(ASK DAVE)", .036, "graphite").at(0, -.0062, -.083)
    sign += k.tape_strip(.11, .045, "yellowed", 1).ry(-38).at(-.235, -.004, .110) + k.tape_strip(.11, .045, "yellowed", 2).ry(40).at(.235, -.004, .110)
    return g + sign.rot(x=-3, y=-4).at(-.185, y - .006, .610)


def _roof():
    """Things people put down in 1984 and were then afraid to pick up."""
    zt = Z1 + .055
    g = k.lumpy(k.slab(k.round2([(-.52, -.28), (.30, -.31), (.55, -.10), (.50, .28), (-.20, .31), (-.55, .20)], .06, 2), .010, .003, mat="dust"), .008, 9, 3).face("top").at(0, 0, zt)
    mug = k.lathe([(.048, 0), (.054, .008), (.054, .115), (.046, .115), (.044, .02)], 16, "oxblood", sharp=45) + k.torus(.032, .009, 12, 6, "oxblood", 200).rz(-100).rx(90).at(.060, 0, .058) + k.disc(.045, "toner", 14).face("top").at(0, 0, .092)
    g += mug.rz(25).at(-.40, -.16, zt)
    pot = k.lathe([(.070, 0), (.075, .01), (.095, .13), (.105, .135), (.105, .165), (.090, .165), (.086, .14)], 18, "orange", sharp=45) + k.disc(.088, "toner", 16).face("top").at(0, 0, .145)
    rng = random.Random(8)
    for i in range(11):                                  # doing extremely well, by the exhaust
        a, l = math.tau * i / 11 + rng.uniform(-.2, .2), rng.uniform(.12, .20)
        d = (math.cos(a), math.sin(a))
        pts = [(0, 0, .14), (d[0] * l * .4, d[1] * l * .4, .14 + l * .72), (d[0] * l, d[1] * l, .14 + l * .60), (d[0] * l * 1.35, d[1] * l * 1.35, .14 + l * .12)]
        pot += k.sweep([(-1, 0), (0, -.14), (1, 0), (0, .14)], k.curve_pts(pts, 3), "pcb_green", up=(0, 0, 1), size=lambda f: (.022 * math.sin(math.pi * min(.97, .12 + f * .86)) + .003,) * 2, sharp=80)
    g += pot.at(.38, .05, zt)
    note = k.slab(k.rect2(.30, .22, .01, 1), .006, 0, mat="yellowed") + k.print_text("HANDOVER", .040, "graphite").at(0, -.0062, .060) + k.Geo.join(k.quad(.22 - i * .03, .009, "graphite", 0, .015 - i * .035, .0072) for i in range(3))
    return g + note.face("top").rz(-18).at(-.06, -.12, zt + .006)


def _rear():
    y = D / 2
    g = k.vents(.70, .40, 8, "bone").face("back").at(0, y, 1.25) + k.heatsink(.60, .16, .10, 11, "steel").stand("back").at(0, y, .80)
    for i, x in enumerate((-.38, -.16, .16, .40)):
        g += k.cable((x, y - .01, .60), (x * 1.5, y + .42, .035), .030, a_dir=(0, .26, 0), b_dir=(-x * .3, -.10, .18), mat=("graphite", "yellowed", "graphite", "oxblood")[i], seg=7, n=9)
    return g


def _arms(m):
    """Folded for thirty years. It put them down specially."""
    for name, s, el, wr, aim in (("arm_L", 1, (.96, -.08, .93), (.88, -.52, .66), (-.12, -.45, -1)), ("arm_R", -1, (-.96, -.04, .90), (-.92, -.44, .58), (.10, -.35, -1))):
        sh, side = (s * .70, 0, 1.33), "left" if s > 0 else "right"
        a = m.part(name, sh, "body", pose=P)
        a.add(k.cyl(.165, .19, .03, 26, "teal").stand(side).at(s * .595, 0, 1.33), k.ring(k.bolt(.020, .014, "brass").at(.115, 0, 0), 6).stand(side).at(s * .785, 0, 1.33))
        a.add(k.segment(sh, el, .115, .100, "bone", "box"), k.joint(.120, .26, "graphite", "brass").at(*el), k.segment(el, wr, .105, .095, "bone", "piston"), k.lathe([(.115, 0), (.130, .02), (.130, .09), (.112, .11)], 18, "teal", sharp=45).aim(tuple(b - q for q, b in zip(el, wr))).at(*[q + (b - q) * .74 for q, b in zip(el, wr)]))
        h = k.hand(.30, "fist", "graphite", "rubber")
        a.add((h.mirror() if s > 0 else h).rz(s * -25).aim(aim).at(*wr))


def _feet(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        x = s * .36
        g = k.box(.30, .36, .34, .035, 2, "graphite", taper=(.86, .84)).at(x, .01, .24) + k.box(.42, .58, .12, .030, 2, "teal").at(x, -.05, .065) + k.box(.44, .60, .03, .008, 1, "rubber").at(x, -.05, .015)
        g += k.Geo.join(k.bolt(.030, .020, "brass").at(x + dx, -.05 + dy, .124) for dx in (-.155, .155) for dy in (-.215, .215))
        m.part(name, (x, 0, .38)).add(g)
