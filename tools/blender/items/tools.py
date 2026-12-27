"""Hardware: hand tools, safety kit and other things without a plug."""
import math

import kit as k
from items.shapes import big_screw, flame, flat, item, scaled, show

np = k.np


@item("leftover_screws")
def leftover_screws():
    """A small heap of very big screws."""
    lay = lambda a, x, y, z, m, up=0: big_screw(.92, .085, m).ry(90 - up).rz(a).at(x, y, z)  # noqa: E731
    g = lay(158, .40, -.20, .10, "steel") + lay(28, -.42, -.12, .10, "brass") + lay(-82, .02, .42, .12, "dark_steel")
    g += lay(200, .40, .10, .27, "steel", -6) + big_screw(.80, .085, "brass").rx(16).ry(-14).at(.06, .02, .24)
    return flat(g, 20, 0)


@item("magnetic_screwdriver")
def magnetic_screwdriver():
    """Screwdriver that has been collecting."""
    grip = k.lathe([(0, 0), (.09, 0), (.125, .04), (.125, .34), (.085, .42), (.105, .48), (.07, .52), (0, .52)], 8, ["oxblood"] * 7, sharp=40)
    grip += k.cyl(.128, .05, .004, 24, "yellowed").at(0, 0, .10) + k.cyl(.040, .66, .004, 14, "steel").at(0, 0, .50)
    tip = k.cyl(.058, .13, .012, 14, "dark_steel", r2=.045).at(0, 0, 1.10)
    small = lambda m: big_screw(.27, .036, m)  # noqa: E731
    stuck = k.Geo.join(small(m).rx(tilt).at(0, -.085, 0).rz(a).at(0, 0, z) for m, tilt, a, z in
                       (("brass", 24, 0, 1.02), ("steel", 38, 75, .98), ("steel", 34, -80, 1.03), ("brass", 40, 150, 1.0), ("steel", 58, 25, 1.08)))
    crown = small("steel").rx(180).ry(20).at(.02, -.02, 1.46) + small("brass").ry(74).at(-.03, -.08, 1.24)
    return show((grip + tip + stuck + crown).at(0, 0, -.7).ry(-40), 10, -8)


@item("guillotine_trimmer")
def guillotine_trimmer():
    """Paper cutter, arm up, sheet waiting underneath."""
    g = k.box(1.10, .80, .10, .025, 2, "teal").at(0, .06, .05) + k.box(1.06, .05, .06, .01, 1, "steel").at(0, -.32, .12)
    g += k.Geo.join(k.quad(.96, .010, "bone").face("top").at(0, y, .101) for y in (-.12, .06, .24)) + k.Geo.join(k.quad(.010, .60, "bone").face("top").at(x, .08, .1012) for x in (-.36, -.12, .12, .36))
    g += k.box(.56, .62, .016, .003, 1, "paper").at(.10, -.06, .115)
    blade = k.slab([(-.04, -.07), (.40, -.10), (.88, -.045), (.96, .03), (.90, .09), (-.04, .09)], .05, .012, mat="steel")
    blade += k.lathe([(0, 0), (.055, 0), (.075, .04), (.060, .17), (.078, .28), (.05, .33), (0, .34)], 18, "orange").ry(90).at(.90, -.025, .025)
    pivot = k.cyl(.095, .10, .014, 22, "graphite").stand("front") + k.screw(.045, "brass", "slot").at(0, -.10, 0)
    return show(g + blade.ry(-34).at(-.46, -.33, .20) + pivot.at(-.46, -.33, .20) + k.box(.14, .10, .20, .02, 2, "graphite").at(-.46, -.28, .14), 2, 14)


@item("bead_counter")
def bead_counter():
    """Abacus: the one spreadsheet here that has never crashed."""
    g = k.slab(k.rect2(1.08, 1.0, .05, 4), .16, .03, [k.rect2(.88, .82, .02, 2)], 2, "sepia")
    rows = ((3, "oxblood", "bone"), (5, "teal", "bone"), (2, "orange", "yellowed"), (4, "graphite", "teal"))
    bead = lambda m: k.sphere(.075, 18, 10, m).scale(.62, 1.05, 1.18)  # noqa: E731
    for j, (n, m, m2) in enumerate(rows):
        z = .29 - j * .193
        g += k.cyl(.014, .90, 0, 8, "steel").ry(90).at(-.45, -.08, z)
        g += k.Geo.join(bead(m).at(-.39 + i * .098, -.08, z) for i in range(n)) + k.Geo.join(bead(m2).at(.39 - i * .098, -.08, z) for i in range(7 - n))
    return show(g, 8, -10)


@item("tuning_fork")
def tuning_fork():
    """Steel fork, still ringing."""
    path = [(-.17, 0, .62), (-.17, 0, .30), (-.17, 0, .06), (-.125, 0, -.07), (0, 0, -.125), (.125, 0, -.07), (.17, 0, .06), (.17, 0, .30), (.17, 0, .62)]
    g = k.sweep(k.rect2(.105, .105, .02, 2), k.curve_pts(path, 5), "steel", up=(0, -1, 0), sharp=40)
    g += k.lathe([(0, -.70), (.05, -.70), (.065, -.66), (.045, -.40), (.045, -.16), (.075, -.10), (0, -.06)], 18, "steel")
    arcs = [k.torus(r, .030, 10, 8, "orange", 56).rz(-28).stand("front").at(.10, 0, .36) for r in (.24, .38)]
    ring = k.Geo.join(arcs)
    return show((g + ring + ring.mirror()).ry(8), 10, -8)


@item("price_gun")
def price_gun():
    """Label gun, one orange opinion coming out."""
    body = [(-.42, .02), (-.46, .20), (-.34, .36), (.20, .40), (.42, .26), (.42, .10), (.30, .0), (.34, -.50), (.12, -.54), (.06, -.02)]
    g = k.slab(k.round2(body, .06, 4), .26, .05, seg=3, mat="teal").at(0, .13, 0)
    g += k.cyl(.21, .30, .02, 30, "bone").stand("front").at(-.04, .15, .42) + k.cyl(.10, .33, .01, 24, "oxblood").stand("front").at(-.04, .165, .42)
    trig = [(.0, .0), (-.10, -.06), (-.12, -.26), (-.05, -.34), (-.02, -.18), (.05, -.06)]
    g += k.slab(k.round2(trig, .02, 2), .14, .02, seg=2, mat="graphite").at(.07, .07, .06)
    g += k.box(.12, .30, .16, .02, 2, "graphite").at(-.43, 0, .10)
    tag = k.slab(k.rect2(.44, .30, .03, 3), .025, .005, mat="orange") + k.print_text("9.99", .17, "bone").at(0, -.025, 0)
    return show(g + tag.ry(12).at(-.56, -.13, -.18), 8, -6)


@item("crank_handle")
def crank_handle():
    """Starting handle, as for a vintage car."""
    rod = k.tube([(-.62, 0, .34), (-.10, 0, .34), (-.02, 0, .30), (.0, 0, .22), (.0, 0, -.20), (.02, 0, -.28), (.10, 0, -.32), (.20, 0, -.32)], .058, 14, "steel", 4)
    grip = k.lathe([(0, 0), (.075, 0), (.098, .03), (.085, .14), (.105, .28), (.085, .40), (.06, .43), (0, .43)], 22, "oxblood").ry(90).at(.18, 0, -.32)
    claw = k.cyl(.105, .15, .014, 18, "dark_steel").ry(90).at(-.70, 0, .34) + k.Geo.join(k.box(.10, .05, .07, .008, 1, "dark_steel").at(-.74, 0, .34 + s * .07) for s in (1, -1))
    turn = k.tube([(.34 * math.cos(a), 0, .34 * math.sin(a)) for a in (math.radians(20 + i * 9) for i in range(9))], .026, 9, "orange", 2)
    head = k.slab([(-.10, -.07), (.10, -.07), (0, .10)], .05, .01, seg=1, mat="orange").ry(-104).at(.34 * math.cos(math.radians(101)), .02, .34 * math.sin(math.radians(101)))
    return show((rod + grip + claw).ry(6) + (turn + head).at(.14, 0, .20), 4, -10)


@item("fire_blanket")
def fire_blanket():
    """Wall pouch with two pull tabs."""
    g = k.slab(k.rect2(.80, .92, .07, 5), .20, .05, seg=3, mat="oxblood").at(0, 0, .08) + k.slab(k.rect2(.16, .12, .05, 4), .05, .01, [k.circle2(.03, 14)], 1, "oxblood").at(0, 0, .58)
    g += k.slab(k.circle2(.27, 34), .012, .003, seg=1, mat="bone", back=False).at(0, -.20, .14) + flame(.40, .05, "orange", "yellowed").at(0, -.225, -.05)
    g += k.box(.58, .02, .07, .004, 1, "bone").at(0, -.20, -.24)
    tab = k.box(.13, .035, .34, .014, 2, "graphite") + k.box(.15, .045, .10, .016, 2, "bone").at(0, 0, -.13)
    return show(g + tab.ry(5).at(-.19, -.10, -.50) + tab.ry(-5).at(.19, -.10, -.50), 10, -8)


SOLE = [(.0, .50), (.13, .47), (.185, .34), (.18, .18), (.12, .02), (.10, -.10), (.13, -.18), (-.10, -.18), (-.10, -.08), (-.15, .06), (-.175, .22), (-.15, .40)]
HEEL = [(-.105, -.24), (.13, -.24), (.13, -.40), (.07, -.49), (-.05, -.49), (-.105, -.40)]


@item("pressure_mat")
def pressure_mat():
    """Rubber mat, hazard border, one shoe print, one wire."""
    g = k.slab(k.rect2(1.16, 1.02, .08, 5), .05, .016, seg=2, mat="graphite").face("top")
    stripes = []
    for side, length, off in (("x", 1.08, .445), ("y", .94, .515)):
        n = 11 if side == "x" else 9
        for i in range(n):
            for s in (1, -1):
                q = k.poly([(-.030, -.045), (.030, -.045), (.060, .045), (.0, .045)], "orange").face("top")
                t = (i - (n - 1) / 2) * length / n
                stripes.append(q.at(t, s * off, .052) if side == "x" else q.rz(90).at(s * off, t, .052))
    print_ = k.slab(k.round2(scaled(SOLE, .74), .03, 3), .012, .003, seg=1, mat="bone", back=False) + k.slab(k.round2(scaled(HEEL, .74), .03, 3), .012, .003, seg=1, mat="bone", back=False)
    grooves = k.Geo.join(k.quad(.20, .022, "graphite", .0, z, .0135) for z in (.29, .23, .17, .11, -.235, -.29))
    g += (print_ + grooves).face("top").rz(-16).at(0, .0, .050)
    return flat(g + k.Geo.join(stripes) + k.tube([(.46, .50, .03), (.52, .62, .04), (.68, .64, .03), (.76, .50, .03)], .028, 9, "teal"), 36, 6)
