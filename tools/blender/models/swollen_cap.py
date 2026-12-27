"""Swollen Cap: an electrolytic thug held together by a hose clamp. He feels fine."""
from mathutils import Vector

import kit as k

SHOT = dict(az=24, el=7)
P = k.Pose(x=6, y=-6, about=(0, 0, .35))
Z0 = .34
#  radius, height above Z0: pinched where the clamp bites, bulging above and below it
CAN = [(.36, 0), (.41, .03), (.485, .14), (.485, .22), (.415, .335), (.415, .375), (.50, .50), (.545, .66), (.52, .82), (.45, .94), (.405, .975), (.405, 1.0), (.445, 1.03), (.44, 1.07), (.40, 1.09)]


def build():
    m = k.Model("swollen_cap", "enemy")
    m.part("body", (0, 0, .40), pose=P).add(_can(), _vent(), _clamp(), _repairs(), _socket())
    _face(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", (0, -.6, 1.4))
    m.marker("fx_hit", (0, -.5, .95))
    return m


def _r(z):
    """Sleeve radius at height z above the base."""
    for (r0, z0), (r1, z1) in zip(CAN, CAN[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return CAN[-1][0]


def _can():
    n = len(CAN) - 1
    g = k.lathe(CAN, 32, ["steel"] + ["oxblood"] * (n - 2) + ["steel"], edge=(11, 12), sharp=60)
    prof = [(r + .006, z) for r, z in CAN[2:10]]
    stripe = k.lathe(prof, 4, "label", arc=34, sharp=60).rz(-38)
    for z in (.17, .56, .70, .84):
        stripe += k.box(.006, .11, .035, 0, 1, "oxblood").at(_r(z) + .008, 0, z).rz(-21)
    return (g + stripe).at(0, 0, Z0)


def _vent():
    """Scored lid, already peeling. The light inside is not supposed to be visible."""
    ring = k.lathe([(.40, 0), (.385, .055), (.31, .125), (.215, .165)], 28, "steel", sharp=70).pieces[0]
    out = k.Geo([k.Piece(ring.co, ring.faces[:-2], ring.mats[:-2], ring.edge[:-2], None, "lid", "", 70)])
    out += k.lathe([(.21, .13), (0, .15)], 20, "led_amber")
    for i, up in enumerate((38, 24, 46, 30)):
        petal = k.slab([(-.145, 0), (.145, 0), (.10, .07), (0, .205), (-.10, .07)], .016, .004, seg=1, mat="steel").face("top").rot(x=up)
        out += petal.at(0, -.20, .162).rz(45 + i * 90)
    return out.at(0, 0, Z0 + 1.085)


def _clamp():
    """Worm-drive hose clamp, one turn from the end of its thread."""
    r, z = .425, Z0 + .355
    band = k.lathe([(r, -.042), (r + .014, -.036), (r + .014, .036), (r, .042)], 32, "steel", edge=(0, 2), sharp=40).at(0, 0, z)
    slots = k.Geo.join(k.quad(.010, .05, "graphite").at(0, -r - .0145, 0).rz(a).at(0, 0, z) for a in range(38, 100, 7))
    screw = k.box(.16, .07, .10, .014, 2, "steel").at(0, -r - .035, z) + k.cyl(.040, .22, .006, 12, "brass").stand("left").at(-.11, -r - .055, z)
    head = k.cyl(.052, .05, .008, 6, "brass").stand("left").at(.10, -r - .055, z) + k.quad(.075, .012, "graphite").face("left").at(.151, -r - .055, z)
    tail = k.sweep(k.rect2(.078, .014, .004, 1), [(-.07, -r - .015, z), (-.16, -r - .035, z + .005), (-.24, -r - .09, z + .03), (-.26, -r - .17, z + .07)], "steel", up=(0, -1, 0), sharp=40)
    return band + slots + (screw + head + tail).rz(16)


def _repairs():
    """Rated for two thousand hours. Somebody has been counting."""
    def on(g, a, z, lean=0.0):
        return g.rx(lean).at(0, -_r(z) - .006, Z0 + z).rz(a)
    g = on(k.label(.24, .15, "2000 h", bar="orange", lines=0).ry(5), 52, .185)
    g += on(k.print_text("105 C", .13, "label").ry(-3), 6, .18)
    for a, z, t, sd in ((-52, .80, 28, 3), (-60, .66, -34, 5), (-44, .62, 20, 8)):
        g += on(k.tape_strip(.24, .062, "yellowed", sd).ry(t), a, z)
    # split sleeve at the shoulder, bare can showing, dried electrolyte below it
    g += on(k.poly([(-.05, -.12), (.0, -.15), (.03, -.02), (.075, .05), (.02, .10), (-.02, .01)], "steel", .004), 96, .74)
    crust = k.lumpy(k.dome(.07, .035, 12, 3, "yellowed", False).stand("front"), .02, 14, 2)
    g += on(crust, 98, .55) + on(crust.scale(.6), 107, .47)
    for a, z in ((180, .7), (150, .3)):
        g += on(k.label(.22, .15, "PASSED", lines=2, bar="teal", seed=7), a, z)
    return g


def _socket():
    """Brow, and the dark behind a very fixed smile."""
    y = -.525
    brow = k.slab([(-.32, .035), (-.03, -.045), (.03, -.045), (.32, .035), (.30, .125), (.02, .055), (-.02, .055), (-.30, .125)], .13, .022, mat="graphite").rx(6).at(0, y + .075, Z0 + .83)
    hole = k.slab(k.rect2(.40, .17, .05, 4), .05, .016, [k.rect2(.34, .11, .03, 4)], mat="graphite", back=False).at(0, y + .015, Z0 + .565)
    return brow + hole + k.quad(.35, .12, "black_glass", 0, 0, .012).at(0, y + .012, Z0 + .565)


def _face(m):
    y = -.555
    e = m.part("eye_pair", (0, y + .1, Z0 + .735), "body", pose=P)
    for s in (-1, 1):
        w, h = (.115, .062) if s > 0 else (.105, .040)
        lamp = k.slab(k.rect2(w, h, .016, 2), .03, .008, mat="led_amber", back=False) + k.quad(.026, h * .8, "black_glass", -s * .014, -.004, .031)
        ring = k.slab(k.rect2(w + .05, h + .05, .03, 3), .035, .01, [k.rect2(w, h, .016, 2)], mat="graphite", back=False)
        e.add((lamp + ring).ry(-s * 8).at(s * .135, y + .032, Z0 + .735))
    j = m.part("jaw", (0, y + .12, Z0 + .59), "body", pose=P)
    j.add(k.teeth(.32, 7, .058, .035, "bone", .10, 3).at(0, y - .004, Z0 + .506), k.box(.36, .05, .035, .012, 2, "steel").at(0, y - .006, Z0 + .497))
    body = m.parts["body"]
    body.add(k.teeth(.32, 7, .058, .035, "bone", .10, 5).rx(180).at(0, y - .004, Z0 + .622))
    drop = k.lathe([(0, 0), (.022, .012), (.027, .035), (.012, .07), (0, .095)], 10, "glass", sharp=80)
    body.add(drop.at(.30, -.445, Z0 + .83), drop.scale(.7).at(-.335, -.43, Z0 + .73))


def _arms(m):
    """Biceps are smaller capacitors. They are next."""
    specs = (("arm_L", 1, (.52, -.02, 1.10), (.84, -.10, 1.02), (.80, -.36, 1.34), "graphite", (-.12, -.25, 1)),
             ("arm_R", -1, (-.52, -.02, 1.06), (-.82, -.12, .78), (-.70, -.46, .62), "teal", (.32, -.62, -.42)))
    for name, s, sh, el, wr, col, aim in specs:
        sh = P(sh)
        d = Vector(el) - Vector(sh)
        g = k.joint(.10, .15, "graphite", "brass", axis="y").at(*sh) + k.capacitor(.105, d.length * .86, col, bulge=1, seg=18).aim(d, 100).at(*(Vector(sh) + d * .08))
        g += k.joint(.085, .17, "graphite", "brass", axis="y").at(*el) + k.segment(el, wr, .058, .072, "steel")
        fist = k.hand(.25, "fist", "graphite", "rubber")
        g += (fist if s > 0 else fist.mirror()).aim(aim, 200 if s > 0 else 160).at(*wr) + k.cyl(.10, .06, .015, 14, "steel").aim(aim).at(*wr)
        m.part(name, sh, "body").add(g)


def _legs(m):
    """Two leads each, bent under the load, soldered to nothing."""
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        g = k.Geo()
        for o in (-.07, .07):
            g += k.tube([(s * .20 + o, 0, Z0 + .06), (s * .22 + o * 1.1, -.02, Z0 - .04), (s * .29 + o, -.05, .20), (s * .27 + o * 1.2, -.05, .06)], .034, 8, "steel", 4)
        blob = k.lathe([(.17, 0), (.175, .03), (.14, .075), (.085, .11), (.05, .17), (0, .18)], 20, "steel", sharp=80).scale(1.05, 1.25, 1)
        m.part(name, (s * .20, 0, Z0 + .04)).add(g, k.lumpy(blob, .02, 7, 3 + s).ground().at(s * .28, -.08, 0))
