"""Third-Party Cookie: came to the party, was not invited, has been watching everybody since."""
import math

import kit as k

SHOT = dict(az=22, el=7)
R, CZ, T = .56, 1.00, .27
P = k.Pose(x=6, y=5, z=14, about=(0, 0, .5))


def build():
    m = k.Model("third_party_cookie", "enemy")
    upper, lower = _dough()
    body = m.part("body", (0, 0, .5), pose=P)
    body.add(upper, _chips(), _hat(), _back(), _badge())
    jaw = m.part("jaw", (0, .06, CZ - .20), "body", pose=P)
    jaw.add(lower, _blower())
    _eyes(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.5, 1.0)))
    m.marker("fx_hit", P((0, -.2, 1.05)))
    return m


def _disc():
    prof = [(0, 0), (R * .55, 0), (R * .86, .01), (R * .96, .05), (R, .12), (R * .985, T - .10), (R * .93, T - .035), (R * .80, T + .005), (R * .58, T + .03), (R * .30, T + .04), (0, T + .035)]
    g = k.lathe(prof, 40, "sepia", sharp=80, edge=(3, 6))
    return k.lumpy(k.lumpy(g, .026, 5, 2), .010, 17, 5).stand("front").at(0, T / 2, 0)


def _zig(z, amp, n=9, x=.62, seed=0):
    return [(-x + 2 * x * i / n, z + amp * (1 if i % 2 else -1) * (.7 + .3 * math.sin(i * 2.3 + seed)) - .10 * (1 - abs(-x + 2 * x * i / n) / x)) for i in range(n + 1)]


def _dough():
    """Baked disc, bitten twice, then split across to make a mouth full of crumb teeth."""
    whole = _disc()
    up, dn = _zig(-.105, .042), _zig(-.235, .040, seed=2)
    below = [(-.8, -.9), (.8, -.9), (.8, up[-1][1])] + list(reversed(up)) + [(-.8, up[0][1])]
    above = [(-.8, .9), (-.8, dn[0][1])] + dn + [(.8, dn[-1][1]), (.8, .9)]
    bites = [k.sphere(r, 14, 9, "card_stock").at(x, y, z) for x, y, z, r in ((.545, 0, .20, .125), (.44, 0, .37, .135), (.27, 0, .50, .125), (.60, 0, .52, .20))]
    upper = k.cut(whole, _knife(below), *bites)
    lower = k.cut(whole, _knife(above))
    dark = k.slab(k.rect2(.86, .26, .05, 3), .05, 0, mat="black_glass").at(0, .06, -.21)
    return (upper + dark).at(0, 0, CZ), lower.at(0, 0, CZ)


def _knife(outline):
    return k.slab(outline, 1.2, 0, mat="card_stock").at(0, .6, 0)


def _chips():
    """Chocolate chips. The ones that are not chips are looking at you."""
    g = k.Geo()
    for i, (x, z, r) in enumerate(((-.34, .34, .060), (.04, .38, .050), (-.46, .04, .045), (.40, -.02, .045), (-.02, .17, .034), (.02, -.06, .034))):
        chip = k.lumpy(k.dome(r, r * .85, 9, 3, "toner"), r * .35, 14, i).stand("front")
        g += chip.at(x, -T / 2 - .015, CZ + z)
    for x, z, r in ((-.16, .42, .036), (-.03, .04, .026), (-.44, .20, .036)):
        g += k.lens(r, pupil="led_red").at(x, -T / 2 - .015, CZ + z)
    for a, r in ((2, .050), (-16, .036), (118, .040)):  # more on the rim, for people who walk round it
        x, z = math.cos(math.radians(a)) * R * .97, math.sin(math.radians(a)) * R * .97
        g += k.lens(r, pupil="led_red").face("left").ry(-a).at(x, .02, CZ + z)
    return g


def _hat():
    h = .42
    cone = k.lathe([(.165, 0), (.158, .012), (.012, h)], 24, "lavender", sharp=60, edge=(0,))
    band = k.Geo.join(k.lathe([(.166 * (1 - z / h) + .004, z), (.166 * (1 - (z + .045) / h) + .004, z + .045)], 24, mat, sharp=60)
                      for z, mat in ((.07, "orange"), (.19, "bone"), (.30, "orange")))
    pom = k.lumpy(k.sphere(.055, 10, 7, "bone"), .03, 22, 3).at(0, 0, h + .02)
    return (cone + band + pom + k.torus(.166, .010, 24, 6, "bone")).rot(x=8, y=-15).at(-.12, -.02, CZ + R - .055)


def _badge():
    g = k.label(.25, .16, "GUEST", bar="teal", lines=1, seed=4, ink="graphite")
    g += k.print_text("HELLO MY NAME IS", .019, "paper").at(0, -.0022, .056)
    return g.rot(y=-9, x=4).at(-.27, -T / 2 - .062, CZ - .035)


def _back():
    """What it has collected so far, taped on, and the aerial it reports home with."""
    y = T / 2 + .012
    g = k.pcb(.42, .30, .014, "pcb_green", seed=8, traces=10, parts=5).face("back").at(.06, y, CZ + .10)
    g += k.label(.24, .16, "847 PARTNERS", lines=4, seed=3, bar="oxblood").face("back").rot(y=6).at(-.22, y, CZ - .02)
    g += k.tape_strip(.18, .05, "cloth_dark", 3).face("back").ry(40).at(.26, y + .014, CZ + .26)
    return g + k.antenna(.42, .008).rot(x=-14, y=10).at(.22, y - .02, CZ + .24)


def _blower():
    """Party blower, mid-unroll."""
    tube = k.cyl(.022, .10, .003, 12, "orange", .016).stand("front").at(.15, -.14, 0)
    pts = [(.15, -.23, 0), (.155, -.40, .012), (.16, -.56, .0), (.16, -.635, .045), (.16, -.60, .10), (.16, -.545, .075), (.16, -.57, .04)]
    strip = k.sweep(k.rect2(.05, .012, .004, 1), k.curve_pts(pts, 4), "lavender", up=(0, 0, 1))
    return (tube + strip).rot(z=-34, about=(.15, -.10, 0)).at(-.02, 0, CZ - .245)


def _eyes(m):
    y = -T / 2 - .02
    for name, x, z, r in (("eye_L", .185, .085, .140), ("eye_R", -.225, .15, .105)):
        lid = k.lathe([(r * 1.20, 0), (r * 1.22, r * .42), (r * .98, r * .88)], 16, "graphite", arc=180, sharp=80).stand("front").ry(-8 if x > 0 else 14)
        m.part(name, (x, 0, CZ + z), "body", pose=P).add((k.lens(r, r * .85, pupil="led_amber") + lid).at(x, y, CZ + z))


def _arms(m):
    sh, el, wr = (.54, -.02, CZ - .08), (.80, -.16, .74), (.78, -.46, .92)
    a = m.part("arm_L", sh, "body", pose=P)
    form = k.slab(k.rect2(.46, .34, .025, 3), .035, .008, mat="bone")
    form += k.print_text("We value your", .042).at(0, -.035, .115) + k.print_text("privacy.", .042).at(0, -.035, .068)
    form += k.slab(k.rect2(.38, .10, .018, 3), .018, .006, mat="orange", back=False).at(0, -.035, -.022) + k.print_text("ACCEPT ALL", .052, "paper").at(0, -.054, -.022)
    form += k.print_text("manage 847 options", .017, "putty_dark").at(0, -.035, -.115)
    a.add(k.limb([sh, el, wr], .042, .85, "graphite", "graphite", "brass"), k.hand(.13, "grip", "bone").mirror().rot(x=10).at(wr[0], wr[1] + .03, wr[2] - .04),
          form.rot(x=-6, y=6).at(wr[0], wr[1] - .02, wr[2] + .14))
    sh, el, wr = (-.53, -.02, CZ - .10), (-.76, -.10, .70), (-.80, -.40, .80)
    b = m.part("arm_R", sh, "body", pose=P)
    crumb = k.lumpy(k.hull([(-.13, .06, -.06), (.02, .06, -.10), (.12, .05, .0), (.05, .06, .11), (-.07, .05, .10), (-.11, -.05, -.05), (.02, -.06, -.08), (.10, -.05, .01), (.04, -.05, .09), (-.05, -.05, .08)], .03, 2, "sepia"), .03, 9, 4)
    crumb += k.dome(.028, .022, 9, 3, "toner").stand("front").at(.02, -.05, .02)
    b.add(k.limb([sh, el, wr], .042, .85, "graphite", "graphite", "brass"), k.hand(.13, "grip", "bone").aim((0, -.35, 1)).at(*wr), crumb.at(wr[0], wr[1] - .08, wr[2] + .15))


def _legs(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip, ank = (s * .20, .02, .50), (s * .24, -.04 if s > 0 else .03, .07)
        g = k.limb([hip, (s * .27, -.05, .28), ank], .05, .85, "graphite", "graphite", "brass")
        shoe = k.foot(.17, .27, .085, "oxblood", "bone") + k.Geo.join(k.box(.09, .012, .012, .003, 1, "bone").rot(x=-30).at(0, -.055 - i * .035, .088 - i * .012) for i in range(3))
        m.part(name, hip).add(g, shoe.rz(s * 10).at(ank[0], ank[1], 0))
    crumbs = k.Geo.join(k.lumpy(k.sphere(r, 7, 5, "sepia"), r * .6, 20, i).at(x, y, r * .8)
                        for i, (x, y, r) in enumerate(((-.55, -.34, .030), (-.46, -.44, .018), (-.68, -.20, .022), (-.36, -.36, .014))))
    m.parts["leg_R"].add(crumbs)
