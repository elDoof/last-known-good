"""Frostbitten Blade: one server blade on sentry duty. Nobody has relieved it since the rack was sold."""
from mathutils import Matrix

import kit as k
from models.fan_wraith import icicle

SHOT = dict(az=24, el=7)
W, D, H, CZ, FY = .56, .56, 1.0, .98, -.28
P = k.Pose(x=-3, y=-2, z=12, about=(0, 0, .5))


def build():
    m = k.Model("frost_rack", "enemy")
    m.part("body", (0, 0, .50), pose=P).add(_chassis(), _tunic(), _frost())
    _head(m)
    _drawer(m)
    _arms(m)
    _legs(m)
    _fit(m, .87)
    m.marker("fx_cast", P((0, -.6, 1.2)))
    m.marker("fx_hit", P((0, -.35, 1.0)))
    return m


def _fit(m, f):
    """Scale the finished model about the floor."""
    for p in m.parts.values():
        p.geo, p.matrix = p.geo.scale(f), Matrix.Translation(p.matrix.translation * f) @ p.matrix.to_3x3().to_4x4()


def _chassis():
    g = k.box(W * .96, D, H, .016, 2, "putty").at(0, .02, CZ)
    g += k.slab(k.rect2(W, H * 1.0, .03, 3), .05, .015, mat="oxblood", back=False).at(0, FY + .035, CZ)
    g += k.vents(.34, .52, 9, "putty").face("left").at(W * .48, .04, CZ + .10) + k.vents(.34, .52, 9, "putty").face("right").at(-W * .48, .04, CZ + .10)
    g += k.label(.26, .15, "UNIT 9", bar="teal", lines=2, seed=5).face("left").at(W * .48, .06, CZ - .32)
    # rear: ports, a fan grille, and the rack it was pulled from
    g += k.grille(.15, 4, "putty_dark").face("back").at(-.08, D / 2 + .02, CZ + .22) + k.dsub(15, 1.3).face("back").at(0, D / 2 + .02, CZ - .10)
    g += k.row(k.rj45(1.0).face("back"), 3, (.13, 0, 0)).at(-.03, D / 2 + .02, CZ - .28)
    for s in (-1, 1):  # rack ears become epaulettes
        ear = k.slab(k.rect2(.13, .30, .02, 2), .018, .005, [k.rect2(.028, .05, .013, 3, 0, .09), k.rect2(.028, .05, .013, 3, 0, -.09)], 1, "steel")
        g += ear.at(s * (W / 2 + .045), FY + .02, CZ + .33)
        g += k.box(.20, .24, .045, .016, 2, "brass").rot(y=s * 8).at(s * (W / 2 + .03), -.03, CZ + .52)
        g += k.Geo.join(k.box(.018, .016, .075, .003, 1, "gold_pin").at(s * (W / 2 + .115), -.12 + i * .035, CZ + .475) for i in range(6))
    return g


def _tunic():
    """Hot-swap bays for buttons, cross belts made of cable tie, one brass plate."""
    y = FY - .015
    g = k.Geo()
    for i in range(4):
        z = CZ + .20 - i * .155
        for s in (-1, 1):
            if (i, s) == (3, 1):
                continue
            g += k.slab(k.rect2(.20, .115, .010, 2), .016, .005, mat="graphite", back=False).at(s * .15, y, z)
            g += k.led(.010, "led_amber" if (i + s) % 3 else "led_white").at(s * .225, y - .014, z + .032) + k.box(.022, .022, .085, .005, 1, "steel").at(s * .072, y - .022, z)
    belt = k.slab(k.rect2(.082, .98, .008, 1), .012, .004, mat="bone", back=False)
    g += belt.ry(33).at(0, y - .030, CZ - .02) + belt.ry(-33).at(0, y - .038, CZ - .02)
    g += k.slab(k.rect2(.14, .15, .02, 2), .022, .006, mat="brass", back=False).at(0, y - .048, CZ - .01) + k.print_text("9", .10, "graphite").at(0, y - .0705, CZ - .01)
    return g


def _drawer(m):
    """The bay that slides out. Seventeen damage of it."""
    at = (.15, FY - .02, CZ + .20 - 3 * .155)
    j = m.part("jaw_drawer", (.15, FY + .02, at[2]), "body", pose=P)
    g = k.box(.20, .26, .115, .010, 1, "steel").at(at[0], at[1] - .11, at[2])
    g += k.slab(k.rect2(.22, .13, .012, 2), .03, .010, mat="graphite", back=False).at(at[0], at[1] - .235, at[2])
    g += k.handle(.12, .045, .009, "orange").at(at[0], at[1] - .262, at[2]) + icicle(.022, .13).at(.10, at[1] - .16, at[2] - .055) + icicle(.017, .08).at(.19, at[1] - .20, at[2] - .055)
    j.add(g)


def _head(m):
    """Bearskin: three winters of condensation and lint, standard issue."""
    z0 = CZ + H / 2
    h = m.part("head", (0, 0, z0), "body", pose=P)
    face = k.box(.42, .36, .23, .03, 3, "graphite").at(0, -.02, z0 + .11)
    face += k.slab(k.rect2(.35, .155, .03, 3), .014, .004, mat="black_glass", back=False).at(0, -.198, z0 + .105)
    cap = k.lathe([(.225, 0), (.265, .06), (.285, .18), (.275, .32), (.225, .44), (.13, .51), (0, .535)], 20, "toner", sharp=80).scale(1, .88, .88)
    cap = k.lumpy(cap, .035, 9, 3).at(0, -.005, z0 + .19)
    snow = k.lumpy(k.lathe([(.245, 0), (.262, .035), (.235, .12), (.14, .20), (0, .225)], 18, "frost", sharp=80).scale(1, .9, 1), .035, 8, 5).at(0, 0, z0 + .455)
    drip = k.Geo.join(icicle(.026, l).at(x, -.225 + abs(x) * .35, z0 + .225) for x, l in ((-.20, .10), (-.14, .06), (.155, .07), (.205, .13)))
    h.add(face, cap, snow, drip)
    strap = k.ribbon([(-.218, -.12, z0 + .22), (-.225, -.17, z0 + .10), (-.12, -.222, z0 - .005), (.0, -.235, z0 - .025), (.12, -.222, z0 - .005), (.225, -.17, z0 + .10), (.218, -.12, z0 + .22)],
                     .035, 4, up=(0, -1, 0), mat="brass", stripe=None, sub=3)
    h.add(strap)
    e = m.part("eye_pair", (0, -.21, z0 + .115), "head", pose=P)
    lamp = k.slab([(-.050, -.030), (.050, -.030), (.050, .016), (-.050, .030)], .010, .003, mat="led_amber", back=False).at(.085, -.212, z0 + .115)
    e.add(lamp.both())


def _frost():
    """The ice that does not melt between turns."""
    g = k.Geo()
    z0 = CZ + H / 2
    for i, (x, y, r, s) in enumerate(((.24, .12, .16, .5), (-.20, .16, .18, .5), (.0, .20, .17, .55))):
        g += k.lumpy(k.sphere(r, 14, 8, "frost", s), .035, 8, i).at(x, y, z0 + .01)
    for x, y, l, r in ((-.27, -.20, .24, .034), (-.21, -.29, .14, .024), (.285, -.10, .30, .038), (.29, .02, .18, .028), (.285, .16, .34, .036), (.10, -.30, .10, .020), (.27, -.26, .20, .028)):
        g += icicle(r, l, "ice" if l > .15 else "frost").at(x, y, CZ - H / 2 + .02)
    for x, z, r in ((-.235, CZ - .44, .10), (-.12, CZ - .47, .075), (.25, CZ - .47, .07)):
        g += k.lumpy(k.sphere(r, 12, 7, "frost", .7), .03, 9, int(r * 100)).at(x, FY - .01, z)
    return g


def _arms(m):
    """Left arm shoulders a rack rail. Right arm swings, as per the manual."""
    sh = (W / 2 + .05, -.02, CZ + .42)
    el, wr = (W / 2 + .17, -.12, CZ + .08), (W / 2 + .10, -.40, CZ + .03)
    a = m.part("arm_L", sh, "body", pose=P)
    g = k.limb([sh, el, wr], .058, .82, "oxblood", "dark_steel", "brass") + k.hand(.13, "grip", "bone", "bone").rot(x=78, z=-20).at(*wr)
    x, y = wr[0] - .01, wr[1] - .09
    rail = k.slab(k.rect2(.075, 1.36, .008, 1), .022, .004, [k.rect2(.026, .06, .012, 2, 0, z) for z in (-.55, -.40, -.25, -.10, .05, .20, .35, .50)], 1, "steel")
    rail += k.box(.022, .05, 1.36, .004, 1, "steel").at(.032, .018, 0) + k.box(.085, .10, .20, .02, 2, "sepia").at(0, .01, -.62)
    tip = k.lathe([(.040, 0), (.036, .10), (.018, .26), (0, .36)], 6, "ice", sharp=20) + k.cyl(.046, .05, .008, 10, "brass")
    a.add(g, (rail + tip.at(0, 0, .66)).rot(x=-26, y=7).at(x + .10, y + .14, wr[2] + .28))
    sh = (-W / 2 - .05, -.02, CZ + .42)
    el, wr = (-W / 2 - .16, .10, CZ + .12), (-W / 2 - .14, -.18, CZ - .08)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .058, .82, "oxblood", "dark_steel", "brass"), k.hand(.13, "fist", "bone", "bone").mirror().aim((0, -.9, -.4)).at(*wr), icicle(.028, .16).at(el[0], el[1], el[2] - .03))


def _legs(m):
    """Slide rails for legs, mid-stride. The front ski is on the ground, the pride is not."""
    for name, s, foot, knee in (("leg_L", 1, (.17, .10, .06), (.17, .06, .30)), ("leg_R", -1, (-.17, -.46, .22), (-.17, -.26, .42))):
        hip = (s * .17, 0, .56)
        g = k.joint(.062, .16, "dark_steel", "brass").at(*hip)
        g += k.segment(hip, knee, .062, .055, "steel", "plate") + k.joint(.05, .13, "graphite", "brass").at(*knee) + k.segment(knee, foot, .050, .045, "dark_steel", "box")
        ski = k.sweep(k.rect2(.12, .028, .008, 1), [(0, .30, .0), (0, .0, .0), (0, -.24, .0), (0, -.32, .025), (0, -.37, .075)], "steel", up=(0, 0, 1), sharp=30)
        ski += k.box(.13, .20, .05, .010, 1, "graphite").at(0, 0, .035) + k.Geo.join(k.disc(.018, "black_glass", 8, .0006).face("top").at(0, y, .0145) for y in (-.17, .15, .22))
        tilt = 0 if s > 0 else -24
        g += ski.rot(x=tilt).at(foot[0], foot[1], foot[2] - .045)
        if s < 0:
            g += icicle(.024, .13).at(-.17, -.40, .16)
        m.part(name, hip).add(g)
