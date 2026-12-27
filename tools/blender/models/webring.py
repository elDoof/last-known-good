"""WEBRING: six home pages holding hands round a maypole. Click Next. One of them is still updated."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=26, el=12, lens=62)
R, CROWN = 1.02, 1.80
W, D, Z0, EAVE, RIDGE = .60, .38, .27, .84, 1.12               # one house, over its own floor
PAGES = (("lavender", "oxblood", "HOME", "grin"), ("bone", "teal", "MY CATS", "smug"), ("yellowed", "graphite", "SOON", "worried"),
         ("putty", "lavender", "MIDI", "grin"), ("sepia", "oxblood", "ABOUT ME", "eye"), ("teal", "yellowed", "LINKS", "blank"))
RIBBONS = ("orange", "teal", "oxblood", "bone", "lavender", "yellowed")


def build():
    m = k.Model("webring", "elite")
    m.part("body", (0, 0, .2)).add(_pole(), _signs())
    _counter(m)
    _ring(m)
    m.marker("fx_cast", (0, -1.3, 1.2))
    m.marker("fx_hit", (0, -1.0, .9))
    return m


def _pole():
    g = k.lathe([(.36, 0), (.38, .02), (.38, .07), (.30, .11), (.12, .15), (.08, .24)], 30, "graphite", sharp=50, edge=(1, 2)) + c.striped((0, 0, .15), (0, 0, 2.44), .052, .040, 13)
    crown = k.lathe([(.05, -.07), (.13, -.05), (.15, -.02), (.15, .02), (.13, .05), (.05, .07)], 24, "brass", sharp=50, edge=(2, 3))
    return g + crown.at(0, 0, CROWN)


def _sign(text, w, mat, ink, way=1, h=.175):
    """Arrow board pointing along way * X, nailed through the middle, readable from both sides."""
    o = k.round2([(-w * .44, -h / 2), (w * .40, -h / 2), (w * .56, 0), (w * .40, h / 2), (-w * .44, h / 2)], .012, 2)
    g = k.slab(o, .046, .011, mat=mat).at(0, .023, 0)
    g = g if way > 0 else g.mirror()
    face = k.print_text(text, h * .60, ink).at(-way * w * .02, -.023, 0)
    return g + face + face.face("back") + (k.screw(.014, "steel", "slot").at(0, -.023, h * .30) + k.screw(.014, "steel", "slot").at(0, -.023, -h * .30))


def _signs():
    """PREV still points at a page that closed in 2003."""
    g = _sign("NEXT", .82, "orange", "paper").at(.20, -.075, 0).rot(y=4).rz(38).at(0, 0, 2.315)
    g += _sign("RANDOM", .78, "lavender", "graphite", -1).at(-.08, -.070, 0).rot(y=13).rz(30).at(0, 0, 2.120)
    return g + _sign("PREV", .70, "teal", "paper", -1).at(-.20, -.075, 0).rot(y=-7).rz(20).at(0, 0, 1.940)


def _counter(m):
    """Visitor number one. It is you."""
    h = m.part("head", (0, 0, 2.42), "body")
    g = k.box(.66, .24, .235, .035, 3, "putty") + k.box(.72, .30, .035, .012, 2, "oxblood").at(0, 0, .13)
    g += k.sevenseg("000001", .125, "led_red").at(0, -.121, .010) + k.print_text("VISITORS", .036, "graphite").at(0, -.121, -.094)
    g += k.vents(.30, .12, 4, "putty").face("back").at(0, .121, 0) + k.cyl(.052, .025, .006, 14, "graphite").at(.18, 0, .146) + k.dome(.040, .055, 12, 4, "led_amber").at(.18, 0, .170)
    h.add(g.rot(y=-3).rz(34).at(0, 0, 2.550))


# ---------------------------------------------------------------- pages
def _house(i):
    wall, roof, title, _ = PAGES[i]
    fy, ink = -D / 2, "paper" if wall in ("teal", "lavender") else "graphite"
    g = k.slab(k.round2([(-W / 2, Z0), (W / 2, Z0), (W / 2, EAVE), (0, RIDGE), (-W / 2, EAVE)], .02, 2), D, .014, mat=wall).at(0, D / 2, 0)
    slope = math.degrees(math.atan2(RIDGE - EAVE, W / 2))
    for s in (-1, 1):
        tiles = k.box(.485, D + .11, .042, .012, 1, roof) + k.Geo.join(k.box(.016, D + .112, .012, 0, 1, "graphite").at(x, 0, .024) for x in (-.04, .15))
        roof_half = tiles.at(.030, 0, .018).ry(slope)
        g += (roof_half if s > 0 else roof_half.mirror()).at(s * W / 4, 0, (EAVE + RIDGE) / 2)
    g += k.box(.05, D + .115, .05, .012, 1, roof).ry(45).at(0, 0, RIDGE + .030)
    g += k.slab(k.rect2(.50, .40, .045, 3), .035, .011, [k.rect2(.415, .315, .035, 3)], mat="putty_dark" if wall != "putty" else "graphite", back=False).at(0, fy, .595)
    g += k.print_text(title, .066 if len(title) < 6 else .050, ink).at(0, fy, .895)
    g += k.box(W + .04, D + .04, .045, .012, 2, "graphite").at(0, 0, Z0 + .012) + k.led(.011, "led_green" if i == 0 else "led_red").at(.235, fy, .355)
    g += k.Geo.join(k.quad(.10, .014, "teal" if j else "oxblood", -.18 + j * .125, .355).at(0, fy, 0) for j in range(3))
    back = k.vents(.28, .16, 4, wall).at(0, 0, .60) + (k.label(.16, .10, "404", bar="oxblood", lines=1).ry(7).at(.12, 0, .80) if i % 2 else k.print_text("END OF PAGE", .040, ink).at(0, 0, .80))
    return g + back.face("back").at(0, D / 2, 0) + _extra(i, fy)


def _extra(i, fy):
    """Whatever each webmaster was proudest of."""
    if i == 0:
        return k.box(.08, .09, .20, .010, 1, "bone").at(-.17, .05, 1.06) + k.box(.10, .11, .03, .008, 1, "graphite").at(-.17, .05, 1.165)
    if i == 1:
        ear = k.hull([(-.065, -.03, 0), (.065, -.03, 0), (-.065, .03, 0), (.065, .03, 0), (.01, 0, .15)], .012, 1, "bone") + k.poly([(-.030, .02), (.035, .02), (.008, .105)], "oxblood", .034)
        w = k.Geo.join(k.quad(.13, .006, "graphite", .085, 0, .001).ry(a) for a in (-12, 6))
        return ear.ry(24).at(.195, 0, 1.00) + ear.mirror().ry(-24).at(-.195, 0, 1.00) + w.both().at(0, fy - .012, .43)
    if i == 2:
        cone = k.lathe([(.095, 0), (.095, .018), (.062, .022), (.018, .19), (0, .195)], 14, ["graphite", "orange", "orange", "orange"], sharp=40)
        return cone.rot(x=-6, y=5).at(0, .0, RIDGE + .045) + k.hazard(.50, .055, depth=.012).at(0, fy - .004, .325)
    if i == 3:
        note = k.sphere(.040, 10, 7, "graphite", .8).at(-.07, 0, 0) + k.sphere(.040, 10, 7, "graphite", .8).at(.07, 0, .015) + k.box(.014, .014, .20, 0, 1, "graphite").at(-.036, 0, .10) + k.box(.014, .014, .20, 0, 1, "graphite").at(.104, 0, .115) + k.box(.154, .016, .036, 0, 1, "graphite").ry(-6).at(.034, 0, .205)
        return note.rot(y=9).at(.0, 0, RIDGE + .085)
    if i == 4:
        return k.antenna(.24, .006, 2, tip="led_red").rot(y=14).at(.10, .05, 1.06) + k.antenna(.24, .006, 2, tip="led_red").rot(y=-20).at(.08, .05, 1.06)
    burst = k.slab(k.gear2(.085, 12, .22), .018, .004, mat="orange") + k.print_text("NEW", .046, "paper").at(0, -.018, 0)
    return burst.ry(-14).at(.255, fy - .034, .80)


def _limbs(i):
    """Arms to the neighbours; legs in the middle of a step it learned in 1997."""
    wall, roof = PAGES[i][:2]
    up, g = (1 if i % 2 else -1), k.Geo()
    dx, dy = R * .433, R * .25
    for s in (-1, 1):
        g += k.tube([(s * (W / 2 - .01), 0, .56), (s * (W / 2 + .085), -.075, .46), (s * dx, dy - .02, .60)], .026, 8, "graphite", 4) + k.cyl(.042, .03, .006, 10, "graphite").stand("left" if s > 0 else "right").at(s * W / 2, 0, .56)
        hand = c.mitt(.046, "bone", roof).aim((s * .55, .45, .75))
        g += hand.at(s * (dx - .035), dy - .045 + s * .020, .585)
        lift = .11 if s == up else 0
        ank = (s * .13 + s * lift * .5, -.05 - lift * .9, .085 + lift)
        g += k.tube([(s * .13, 0, .30), (s * (.15 + lift * .4), -.02 - lift * .9, .20 + lift * .55), ank], .027, 8, "graphite", 4) + k.foot(.125, .22, .085, roof, "rubber").rot(x=-lift * 230, z=s * 10).at(ank[0], ank[1] - .02, ank[2] - .085)
    return g


def _ring(m):
    """They turn together. Nobody remembers who suggested it."""
    o = m.part("orbit_ring", (0, 0, CROWN))
    houses = [(_house(i) + _limbs(i)).at(0, -R, 0).rz(i * 60) for i in range(6)]
    drop = -min(float(h.bounds()[0][2]) for h in houses) - CROWN
    for i, h in enumerate(houses):
        o.add_local(h.at(0, 0, drop))
        top = drop + RIDGE + .05
        path = k.curve_pts([(0, -.13, 0), (0, -.34, -.09), (0, -.68, top * .80 - .055), (0, -R + .10, top)], 4)
        band = k.sweep(k.rect2(.085, .010, .003, 1), path, RIBBONS[i], up=(0, 0, 1), sharp=40) + k.box(.10, .06, .05, .014, 1, RIBBONS[i]).at(0, -R + .11, top)
        o.add_local(band.rz(i * 60))
        glass = k.screen_glass(.43, .33, .022, "screen_amber" if i % 2 else "screen_green", 8).at(0, -D / 2 - .004, .595).at(0, -R, 0).rz(i * 60).at(0, 0, drop)
        g = o.place(glass)
        m.part(f"screen_face_{i + 1}", tuple(sum(g.bounds()) / 2), "orbit_ring").add(g)
        m.face(f"screen_face_{i + 1}", PAGES[i][3], "screen_amber" if i % 2 else "screen_green")
