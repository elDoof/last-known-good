"""Drive Spider: an open hard drive that walks on its own actuator arms and spins ribbon-cable silk."""
from mathutils import Vector

import kit as k

SHOT = dict(az=22, el=16)
REAR = k.Pose(x=34, y=-4, about=(0, 0, .82))
Z = .80


def build():
    m = k.Model("drive_spider", "enemy")
    body = m.part("body", (0, .05, Z), pose=REAR)
    body.add(_drive(), _underside())
    _platter(m)
    _head(m)
    _legs(m)
    _silk(m)
    m.marker("fx_cast", REAR((0, -.62, .85)))
    m.marker("fx_hit", REAR((0, -.1, .95)))
    return m


def _drive():
    """Casting with the lid prised off. The sticker asked nicely."""
    g = k.drive_case(.62, .82, .13, "steel").at(0, .10, Z)
    lid = k.slab(k.rect2(.60, .42, .03, 3, 0, .21), .012, .004, [k.circle2(.03, 14, .20, .34)], mat="steel").face("top")
    lid += k.label(.34, .19, "TOO LATE", bar="orange", lines=2, seed=6).face("top").rz(-5).at(-.06, .22, .012)
    lid += k.screws(.54, .30, .012, skip=(1,)).face("top").at(0, .22, .012)
    g += lid.rot(x=44, y=0, z=5).at(0, .49, Z + .125)
    for x in (.20, -.20):
        g += k.joint(.022, .09, "dark_steel", "brass").at(x, .50, Z + .13)
    g += k.actuator(.30, 2, .04, "steel").rz(-128).at(.20, .36, Z + .045)
    g += k.box(.17, .10, .05, .01, 2, "dark_steel").at(-.18, .44, Z + .07) + k.screws(.12, .05, .010).face("top").at(-.18, .44, Z + .095)
    g += k.ribbon([(.17, .42, Z + .10), (.06, .46, Z + .12), (-.05, .45, Z + .07)], .05, 5, up=(0, .3, 1), stripe=None, mat="copper")
    g += k.label(.18, .07, "40 MB", bar=None, lines=1).face("left").at(.3165, -.10, Z + .07) + k.barcode(.16, .05, 3).face("left").at(.3165, .14, Z + .07)
    return g


def _underside():
    """Controller board slung below, with the power plug nobody will ever pull."""
    b = k.pcb(.56, .60, .014, seed=8, traces=14, parts=5).face("bottom").at(0, .08, Z)
    b += k.chip_qfp(.16, 8, .03).rx(180).at(.05, .05, Z - .014)
    b += k.idc(.34, .05, .06, "graphite").rot(x=90).at(0, .50, Z + .02)
    b += k.box(.16, .07, .06, .006, 1, "bone").at(.22, .52, Z + .02)
    return b


def _platter(m):
    at = (0, -.07, Z + .04)
    r = m.part("reel_platter", at, "body", rot=(-90, 0, 0), pose=REAR)
    r.add_local(k.platter(.265, 3, .036).stand("front"), k.quad(.05, .012, "oxblood", .13, 0, .036 * 3.2 + .013 + .0015))


def _head(m):
    """Connector-block skull with eight lamps, as is traditional."""
    c = (0, -.42, Z + .03)
    h = m.part("head", (0, -.32, Z + .04), "body", pose=REAR)
    skull = k.hull([(-.20, .08, -.07), (.20, .08, -.07), (-.21, .08, .10), (.21, .08, .10), (-.15, -.17, -.05), (.15, -.17, -.05),
                    (-.17, -.15, .06), (.17, -.15, .06), (-.10, -.02, .15), (.10, -.02, .15)], .02, 2, "putty")
    face = k.Geo()
    face += k.lens(.066, .05, "dark_steel", pupil="led_red").rot(x=-4, z=-10, y=0).at(-.082, -.162, .02)
    face += k.lens(.056, .05, "dark_steel", pupil="led_red").rot(x=-4, z=10).at(.076, -.165, .028)
    for x, y, z, r in ((-.17, -.135, .062, .018), (.165, -.14, .066, .018), (-.05, -.09, .112, .02), (.045, -.09, .114, .02), (-.115, -.10, .102, .013), (.11, -.10, .104, .013)):
        face += k.led(r, "led_red", "steel").rot(x=-35).at(x, y, z)
    brow = k.slab([(-.20, .03), (0, -.012), (.20, .03), (.19, .062), (0, .03), (-.19, .062)], .06, .008, mat="graphite").rx(-20).at(0, -.125, .058)
    pins = k.pin_header(9, 2, .030, .06).rot(x=180).at(0, .0, -.062)
    h.add((skull + face + brow + pins).scale(1.38).rot(x=-20).at(*c))
    for name, s in (("jaw_L", 1), ("jaw_R", -1)):
        at = (s * .12, -.565, Z - .05)
        f = k.claw(.27, .046, 70, "copper", 8).rot(x=165).rot(z=s * -14)
        f += k.joint(.036, .06, "dark_steel", "brass")
        m.part(name, at, "head", pose=REAR).add(f.at(*at))


def _leg(hip, knee, ankle, tip):
    """Three actuator-arm blades, a pivot bearing at each bend, a read head for a toe."""
    pts = [Vector(p) for p in (hip, knee, ankle, tip)]
    side = 1 if knee[0] > 0 else -1
    g, r = k.Geo(), (.072, .056, .036)
    for i in range(3):
        a, b = pts[i], pts[i + 1]
        out = Vector((side * .35, -1, .25))
        g += k.segment(a, b, r[i], r[i] * .62, ("steel", "steel", "graphite")[i], "blade", up=out)
        if i:
            g += k.joint(r[i] * 1.05, r[i] * 1.5, "graphite", "brass", axis="y").at(*a)
    d = (pts[3] - pts[2]).normalized()
    g += k.joint(.066, .095, "copper", "brass", axis="y").at(*hip)
    wire = [pts[0] + Vector((0, .03, .05)), pts[0].lerp(pts[1], .5) + Vector((0, .02, .055)), pts[1] + Vector((0, .02, .05)), pts[1].lerp(pts[2], .16) + Vector((0, -.02, .02)), pts[1].lerp(pts[2], .5) + Vector((0, -.012, 0))]
    g += k.tube(wire, .009, 5, "orange", 3)
    return g + k.box(.05, .07, .024, .005, 1, "orange").at(tip[0], tip[1] - .008, tip[2] + .012) + k.cyl(.012, .05, .002, 8, "brass").aim(-d).at(*tip)


def _legs(m):
    hips = ((-.18, .30), (.02, .33), (.22, .33), (.42, .30))
    #        knee x, y, z          ankle x, y, z       tip x, y
    poses = (((.62, -.42, 1.20), (.70, -.84, .60), (.62, -.98, 0)),
             ((.74, -.12, 1.16), (.98, -.34, .62), (1.02, -.44, 0)),
             ((.76, .26, 1.20), (1.04, .32, .60), (1.12, .34, 0)),
             ((.62, .62, 1.24), (.84, .92, .62), (.88, 1.04, 0)))
    for i, (hy, hx) in enumerate(hips):
        for s, key in ((1, "L"), (-1, "R")):
            hip = REAR((s * hx, hy, Z + .02))
            kn, an, tip = poses[i]
            if i == 0 and s < 0:  # the right front leg is the one that taps the glass
                kn, an, tip = (.66, -.34, 1.42), (.74, -.72, 1.30), (.60, -.98, 1.02)
            jig = (.05, -.04, .03)[i % 3] * s
            pts = [hip, (s * kn[0], kn[1] + jig, kn[2] + jig * .6), (s * an[0], an[1] + jig, an[2]), (s * tip[0], tip[1] + jig, tip[2])]
            g = _leg(*pts)
            m.part(f"leg_{key}{i + 1}", hip).add(g)


def _silk(m):
    root = REAR((0, .58, Z + .04))
    t = m.part("tail_silk", root, "body")
    t.add(k.ribbon([root, (.03, .82, 1.02), (.10, .98, .74), (.30, 1.02, .42), (.30, 1.10, .12), (.52, 1.16, .05), (.80, 1.10, .055)], .20, 10, up=(0, .5, 1), sub=4))
