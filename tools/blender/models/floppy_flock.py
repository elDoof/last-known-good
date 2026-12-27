"""Floppy Flock: disk one of three, holding the other two out to the sides and hoping. Attracted to any light left on."""
import math

import kit as k

SHOT = dict(az=20, el=6)
Z = 1.02
P = k.Pose(x=6, y=-5, about=(0, 0, Z))


def build():
    m = k.Model("floppy_flock", "enemy")
    m.part("body", (0, 0, Z), pose=P).add(_disk_one(), _ruff())
    _eyes(m)
    _feelers(m)
    _wing(m, "arm_L", 1)
    _wing(m, "arm_R", -1)
    _legs(m)
    m.marker("fx_cast", (0, -.5, 1.1))
    m.marker("fx_hit", (0, -.2, 1.0))
    return m


def _disk_one():
    """The body. Label facing the audience."""
    g = k.floppy(.62, "graphite", "graphite", ink="graphite").ry(180).at(0, 0, .02)
    paper = k.slab(k.rect2(.46, .24, .015, 2), .008, .002, mat="label", back=False) + k.quad(.46, .050, "orange", 0, .094, .0085) + k.print_text("DISK 1 OF 3", .062, "graphite", lift=.0085).at(0, 0, .022)
    paper += k.quad(.34, .008, "graphite", 0, -.035, .0085) + k.quad(.34, .008, "graphite", 0, -.072, .0085)
    g += paper.at(0, -.020, -.155)
    # abdomen: ribbon cable, coiled for the winter
    abdomen = k.Geo.join(k.lathe([(.05, 0), (.110 - i * .012, .012), (.110 - i * .012, .058), (.05, .070)], 14, ("ribbon", "sepia")[i % 2], sharp=50).at(0, 0, -.052 * i) for i in range(6))
    return (g + abdomen.rot(x=-20).at(0, .075, -.27)).at(0, 0, Z)


def _ruff():
    """Every moth has a coat. This one is lint."""
    fluff = [((.20 * math.cos(a), .02 + .06 * math.sin(a * 2), .335 + .045 * math.sin(a)), .085) for a in [math.tau * i / 9 for i in range(9)]]
    return k.lumpy(k.blob(fluff + [((x, -.015, .30), .075) for x in (-.24, -.12, 0, .12, .24)], .032, "fur", 1), .03, 13, 3).at(0, .01, Z)


def _eyes(m):
    """Reels for eyes: hub rings, round and permanently worried."""
    e = m.part("eye_pair", (0, -.03, Z + .21), "body", pose=P)
    eye = k.lathe([(.108, 0), (.106, .030), (.090, .036), (.084, .018)], 22, "steel", edge=(1, 2), sharp=45).stand("front") + k.dome(.088, .045, 20, 4, "led_amber", False).stand("front").at(0, -.014, 0)
    eye += k.dome(.036, .018, 12, 3, "black_glass", False).stand("front").at(-.016, -.050, -.004) + k.disc(.011, "led_white", 8, .001).at(-.004, -.068, .012)
    lid = k.slab([(-.100, .020), (.100, .058), (.070, .112), (-.070, .112)], .075, .012, mat="graphite")
    e.add((eye + lid).at(.125, -.030, Z + .205).both())


def _feelers(m):
    for name, s in (("antenna_L", 1), ("antenna_R", -1)):
        root = (s * .10, .0, Z + .36)
        pts = [(0, 0, 0), (s * .05, -.03, .15), (s * .16, -.07, .27), (s * .30, -.10, .31), (s * .38, -.12, .25)]
        g = k.tube(pts, .010, 6, "copper", 4)
        line = k.curve_pts(pts, 4)
        for i in range(4, len(line) - 1, 1):
            p, l = line[i], .075 * math.sin(math.pi * (i - 3) / (len(line) - 4)) + .018
            g += k.box(.007, .007, l * 2, 0, 1, "copper").rot(y=s * (62 - i * 3)).at(*p)
        m.part(name, P(root), "body").add(g.at(*P(root)))


def _wing(m, name, s):
    """Disks two and three. The metal shutter is the fore wing joint."""
    root = (s * .30, .02, Z + .12)
    w = m.part(name, P(root), "body")
    c = ("teal", "oxblood")[s < 0]
    disk = k.floppy(.66, c, c, ink=c).ry(180).at(.36, 0, .02)
    spot = k.disc(.072, "graphite", 18, .0085) + k.disc(.042, c, 16, .009) + k.disc(.018, "led_amber", 12, .0095)
    label = k.slab(k.rect2(.44, .23, .015, 2), .008, .002, mat="label", back=False) + spot.at(-s * .10, 0, 0) + k.print_text(("2", "3")[s < 0], .15, "graphite", lift=.0085).at(s * .095, 0, -.005)
    hinge = k.cyl(.022, .22, .004, 10, "brass").at(.022, -.004, -.09) + k.box(.10, .014, .16, .004, 1, "steel").at(.075, -.018, 0)
    # little hind wing: the paper sleeve it came in
    hind = k.slab(k.round2([(0, 0), (.36, -.34), (.12, -.46), (-.04, -.20)], .03, 2), .010, .002, mat="card_stock").at(.06, .035, -.16) + k.Geo.join(k.disc(.030, "sepia", 12, .011).at(x, .035, z) for x, z in ((.20, -.42), (.27, -.48))) + k.quad(.012, .28, "sepia", 0, 0, .0112).ry(-42).at(.17, .035, -.36)
    flat = disk.ry(-21) + hinge + hind
    full = (flat if s > 0 else flat.mirror()) + label.at(s * .36, -.022, -.140).ry(s * -21)
    w.add(full.rz(s * -24).at(*P(root)))


def _legs(m):
    """Unbent paper clips. Six would have been correct."""
    for i, (name, s, y, dx, dy) in enumerate((("leg_L1", 1, -.02, .14, -.24), ("leg_R1", -1, -.02, -.18, -.18), ("leg_L2", 1, .06, .20, .20), ("leg_R2", -1, .06, -.16, .24))):
        hip = (s * .15, y, Z - .30)
        knee, foot = (hip[0] + dx * 1.15, y + dy * .9, Z - .22 - .1 * (i % 2)), (hip[0] + dx * 1.35, y + dy * 1.3, .014)
        g = k.tube([hip, (hip[0] + dx * .5, y + dy * .4, Z - .19), knee, (foot[0] - dx * .10, foot[1] - dy * .10, .30), (foot[0], foot[1], .016), (foot[0] + dx * .30, foot[1] + dy * .36, .013)], .013, 6, "steel", 4)
        m.part(name, hip).add(g + k.sphere(.022, 8, 6, "graphite").at(*hip))
