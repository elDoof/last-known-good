"""Hardware: cables, chargers, testers and small boxes with leads."""
import math

import kit as k
from items.shapes import flat, item, show, star, waves

np = k.np


def _plug(body="graphite", tip="gold_pin", w=.24, d=.15, l=.30, pins=3):
    """Chunky rectangular connector standing on its mating face, cable end at the top (z=l+.1)."""
    g = k.box(w, d, l, .03, 3, body).at(0, 0, .12 + l / 2) + k.box(w * .82, d * .74, .14, .01, 1, "steel").at(0, 0, .07)
    g += k.Geo.join(k.box(w * .14, d * .30, .05, .004, 1, tip).at((i - (pins - 1) / 2) * w * .25, 0, .0) for i in range(pins))
    return g + k.cyl(d * .34, .12, .01, 12, body, r2=d * .24).at(0, 0, .11 + l)


@item("ribbon_cable")
def ribbon_cable():
    """Eleven wires side by side, red one in front, rolling between two black connectors."""
    pts = [(-.56, 0, .14), (-.50, 0, .40), (-.30, 0, .56), (-.10, 0, .36), (.06, 0, .16), (.24, 0, .30), (.36, 0, .52), (.50, 0, .40), (.56, 0, .14)]
    path, n, pitch = k.curve_pts(pts, 5), 11, .056
    wire = k.sweep(k.circle2(.031, 8), path, "ribbon", up=(0, 1, 0))
    mats = ["oxblood"] + ["ribbon", "putty_dark"] * 5
    g = k.Geo.join(wire.mat(mats[i]).at(0, (i - (n - 1) / 2) * pitch, 0) for i in range(n))
    for x in (-.56, .56):
        g += k.box(.20, .74, .18, .025, 2, "graphite").at(x, 0, .07) + k.row(k.box(.05, .040, .07, 0, 1, "gold_pin"), 8, (0, .080, 0)).at(x, 0, -.04)
        g += k.box(.10, .20, .05, .01, 1, "orange").at(x + (.09 if x > 0 else -.09), 0, .10)
    return flat(g, 22, -12)


@item("zip_ties")
def zip_ties():
    """A fan of ties, held together by one of their own."""
    out = []
    for i, (a, m) in enumerate(zip((-33, -20, -7, 7, 20, 33), ("graphite", "teal", "bone", "orange", "yellowed", "graphite"))):
        strap = [(-.045, .04), (.045, .04), (.045, 1.0), (-.045, 1.0)]
        tie = k.slab(strap, .030, .006, seg=1, mat=m) + k.slab([(-.045, .04), (0, -.10), (.045, .04)], .026, .004, seg=1, mat=m)
        tie += k.Geo.join(k.box(.062, .010, .013, 0, 1, m).at(0, -.032, .34 + j * .036) for j in range(16))
        tie += k.box(.145, .12, .13, .02, 2, m).at(0, -.02, 1.05) + k.quad(.075, .035, "toner", 0, 1.06, .081)
        out.append(tie.ry(a).at(math.sin(math.radians(a)) * -.02, -.02 * (i % 3), 0))
    band = k.box(.40, .22, .075, .03, 3, "oxblood").at(0, -.04, .27) + k.box(.13, .13, .13, .02, 2, "oxblood").at(.05, -.16, .27)
    band += k.slab([(-.035, 0), (.035, 0), (.035, .22), (0, .30), (-.035, .22)], .028, .005, seg=1, mat="oxblood").ry(64).at(.10, -.15, .28)
    return show(k.Geo.join(out) + band, 8, -8)


@item("cable_tester")
def cable_tester():
    """Eight lamps, one of them green."""
    g = k.box(.60, .24, 1.0, .07, 4, "bone") + k.slab(k.rect2(.46, .84, .04, 4), .02, .006, seg=1, mat="graphite", back=False).at(0, -.12, 0)
    for i in range(8):
        z = .34 - i * .097
        lamp = k.sphere(.034, 14, 8, "led_green" if i == 1 else "dark_steel").scale(1, .6, 1)
        g += lamp.scale(1.35 if i == 1 else 1).at(-.12, -.145, z) + k.quad(.15, .024, "putty", .07, z, .1415)
    g += k.box(.26, .20, .10, .02, 2, "graphite").at(0, 0, .53) + k.box(.19, .14, .20, .02, 2, "clear_tint").at(0, 0, .64) + k.box(.15, .10, .12, .01, 1, "teal").at(0, 0, .72)
    g += k.tube([(0, 0, .74), (.02, 0, .88), (.20, 0, .97), (.42, 0, .86), (.50, 0, .60), (.46, -.02, .30)], .045, 11, "teal")
    return show(g, 6, -6)


@item("unpowered_hub")
def unpowered_hub():
    """Four ports, no lamp, and the power lead lying next to it."""
    g = k.box(1.06, .52, .34, .05, 3, "teal").at(0, 0, .17) + k.slab(k.rect2(.96, .24, .03, 3), .02, .006, seg=1, mat="graphite", back=False).at(0, -.26, .17)
    for x in (-.345, -.115, .115, .345):
        g += k.box(.17, .03, .105, .008, 1, "steel").at(x, -.275, .175) + k.quad(.14, .075, "toner", x, .175, .2912) + k.quad(.11, .028, "bone", x, .158, .2925)
    g += k.cyl(.035, .02, .005, 14, "dark_steel").at(.40, -.10, .335)
    lead = [(-.48, .20, .16), (-.68, .12, .10), (-.66, -.26, .05), (-.40, -.50, .05), (-.12, -.56, .06)]
    plug = k.cyl(.058, .20, .014, 16, "graphite") + k.cyl(.032, .13, .004, 12, "steel").at(0, 0, .19)
    return show(g + k.tube(lead, .034, 10, "graphite") + plug.ry(90).at(-.10, -.56, .06), 6, 10)


@item("warm_power_brick")
def warm_power_brick():
    """Black brick, slightly melted, giving off heat."""
    sag = lambda c: np.stack([c[:, 0], c[:, 1] * (1 + .10 * np.cos(c[:, 0] * 2.6) * (c[:, 2] < .1)), c[:, 2] - .10 * np.cos(np.clip(c[:, 0] * 2.7, -1.57, 1.57)) * (c[:, 2] > .15)], 1)  # noqa: E731
    g = k.box(1.0, .56, .36, .07, 4, "graphite").subdivide(5).at(0, 0, .18).warp(sag)
    g += k.box(.44, .02, .16, .004, 1, "label").at(.10, -.292, .15) + k.Geo.join(k.quad(q, .018, "graphite", .10 - .19 + q / 2, z, .3032) for q, z in ((.34, .19), (.28, .15), (.36, .11)))
    g += k.sphere(.036, 14, 8, "led_amber").at(-.32, -.285, .16)
    for s, z in ((1, .16), (-1, .16)):
        g += k.cyl(.055, .12, .01, 14, "graphite", r2=.040).ry(s * 90).at(s * .49, 0, z)
        g += k.tube([(s * .58, 0, z), (s * .72, -.02, .10), (s * .74, -.20, .04), (s * .60, -.42, .04)], .036, 10, "graphite")
    return show(g + waves(3, .46, .25, .036, "orange", .06).at(0, 0, .42), 4, 8)


@item("line_filter")
def line_filter():
    """Noise goes in one side, a flat line comes out of the other."""
    g = k.box(.84, .34, .56, .07, 4, "bone") + k.slab(k.rect2(.70, .40, .05, 4), .02, .006, seg=1, mat="graphite", back=False).at(0, -.17, 0)
    zig = [(-.31, 0), (-.27, .13), (-.22, -.13), (-.17, .14), (-.12, -.12), (-.07, .09), (-.02, -.05), (.03, .02), (.08, 0), (.31, 0)]
    g += k.tube([(x, -.20, z) for x, z in zig], .020, 8, "led_amber", 0)
    for s, m in ((-1, "oxblood"), (1, "teal")):
        g += k.box(.10, .20, .20, .02, 2, "graphite").at(s * .45, 0, 0)
        g += k.tube([(s * .48, 0, 0), (s * .62, 0, .02), (s * .70, -.02, s * .16), (s * .62, -.04, s * .34)], .040, 11, m)
        g += k.box(.12, .09, .16, .012, 1, "clear_tint").at(s * .61, -.04, s * .42)
    return show(g.ry(-8), 8, -10)


@item("loose_connection")
def loose_connection():
    """Two halves of a connector that were touching a moment ago."""
    a = _plug("graphite", w=.34, d=.24, l=.34).ry(-90).at(.10, 0, 0)
    b = k.box(.34, .24, .40, .04, 3, "teal").at(0, 0, .20) + k.box(.27, .17, .02, 0, 1, "toner").at(0, 0, -.004) + k.cyl(.08, .12, .01, 12, "teal", r2=.055).at(0, 0, .39)
    g = a.at(-.08, 0, 0) + b.ry(90).at(.22, 0, 0)
    g += k.tube([(-.42, 0, 0), (-.58, 0, .02), (-.66, 0, .16), (-.60, 0, .34)], .050, 11, "graphite") + k.tube([(.66, 0, 0), (.80, 0, -.02), (.88, 0, -.16), (.82, 0, -.34)], .050, 11, "teal")
    bolt = k.slab(star(8, .26, .38), .05, .012, seg=1, mat="led_amber") + k.slab(star(8, .13, .42), .03, .006, seg=1, mat="led_white").at(0, -.05, 0)
    return show((g.at(-.02, 0, 0) + bolt.at(.12, -.19, .02)).ry(-34), 10, -10)


@item("trickle_charger")
def trickle_charger():
    """Small charger, needle near the bottom, two clamps waiting."""
    g = k.box(.80, .44, .62, .06, 4, "oxblood").at(0, 0, .31) + k.tube([(-.22, 0, .60), (-.20, 0, .76), (.20, 0, .76), (.22, 0, .60)], .036, 10, "graphite", 3)
    g += k.gauge(.21, -70, 70, .75, "", "steel", "paper", 7, .12).at(-.12, -.22, .34) + k.sphere(.034, 12, 8, "led_amber").at(.25, -.225, .46) + k.knob(.07, .06).at(.25, -.22, .22)
    for s, m in ((-1, "graphite"), (1, "orange")):
        g += k.tube([(s * .24, -.22, .08), (s * .30, -.34, .06), (s * .44, -.42, .05), (s * .50, -.46, .10)], .032, 9, m)
        g += k.clamp(.44, m, "copper", 22).scale(1, 1.5, 1).ry(s * 10).at(s * .52, -.44, .06)
    return show(g, 4, 0)


@item("splitter_cable")
def splitter_cable():
    """One in, two out."""
    head = _plug("bone", w=.30, d=.20, l=.30)
    g = head.ry(180).at(0, 0, .74) + k.tube([(0, 0, .24), (0, 0, .08)], .055, 12, "graphite", 0)
    g += k.hull([(x, y, z) for x, z in ((-.07, .13), (.07, .13), (.16, -.07), (-.16, -.07)) for y in (-.07, .07)], .025, 2, "graphite")
    for s, m in ((-1, "teal"), (1, "orange")):
        g += k.tube([(s * .09, 0, -.05), (s * .16, 0, -.18), (s * .33, 0, -.24), (s * .36, 0, -.36)], .050, 12, "graphite")
        g += _plug(m, w=.28, d=.19, l=.26).at(s * .36, 0, -.86)
    return show(g, 8, -8)


@item("fingerprint_reader")
def fingerprint_reader():
    """Desk pod with one very clear print glowing in it."""
    g = k.slab(k.rect2(.86, 1.04, .24, 8), .24, .06, seg=4, mat="graphite") + k.slab(k.rect2(.64, .78, .27, 10, 0, .03), .02, .006, seg=1, mat="black_glass", back=False).at(0, -.24, 0)
    g += k.slab(k.rect2(.70, .84, .29, 10, 0, .03), .012, .004, [k.rect2(.64, .78, .27, 10, 0, .03)], 1, "steel", False).at(0, -.24, 0)
    arcs = ((.045, -30, 210), (.095, -42, 225), (.145, -60, 200), (.195, -35, 235), (.245, -62, 212))
    for i, (r, lo, hi) in enumerate(arcs):
        pts = []
        for j in range(15):
            a = math.radians(lo + (hi - lo) * j / 14)
            pts.append((r * math.cos(a), 0, r * 1.18 * math.sin(a) + .05))
        tail = [(pts[0][0] * .96, 0, pts[0][2] - .06 - .02 * i)] if i % 2 == 0 else []
        g += k.tube(tail + pts + ([(pts[-1][0] * .95, 0, pts[-1][2] - .07)] if i % 2 else []), .0165, 7, "led_amber", 2).at(0, -.266, 0)
    return show(g, 12, -16)


@item("multimeter")
def multimeter():
    """Yellow meter, big dial, two probes."""
    g = k.box(.66, .22, 1.04, .08, 4, "yellowed") + k.slab(k.rect2(.54, .90, .05, 4), .02, .006, seg=1, mat="graphite", back=False).at(0, -.11, 0)
    g += k.slab(k.rect2(.44, .24, .03, 3, 0, .27), .02, .006, seg=1, mat="frost", back=False).at(0, -.125, 0) + k.print_text("0.00", .17, "graphite", "mono").at(0, -.146, .27)
    ticks = k.Geo.join(k.quad(.022, .055, "bone", 0, .205, .1315).ry(a) for a in range(-120, 121, 40))
    g += ticks.at(0, 0, -.08) + k.cyl(.155, .07, .02, 28, "putty").stand("front").at(0, -.125, -.08) + k.box(.055, .06, .27, .014, 2, "orange").ry(40).at(0, -.20, -.08)
    for s, m in ((-1, "graphite"), (1, "oxblood")):
        g += k.tube([(s * .14, -.12, -.40), (s * .16, -.24, -.46), (s * .40, -.22, -.52), (s * .52, -.10, -.22), (s * .49, -.08, .02)], .030, 9, m)
        g += k.lathe([(0, 0), (.036, 0), (.046, .05), (.046, .28), (.028, .34), (.016, .36), (.012, .50), (0, .54)], 14, [m] * 4 + ["steel"] * 3).at(s * .49, -.08, 0)
    return show(g, 6, -8)
