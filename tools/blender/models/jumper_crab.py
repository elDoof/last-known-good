"""Jumper Crab: a DIP chip that walks sideways, wears a jumper cap on every foot and has all its pins out."""
import kit as k

SHOT = dict(az=22, el=11)
CZ = .70
P = k.Pose(x=15, y=-4, about=(0, 0, CZ))          # nose down, claws up
W, D, H = 1.20, .74, .30


def build():
    m = k.Model("jumper_crab", "enemy")
    m.part("body", (0, .05, CZ), pose=P).add(_shell(), _mouth(), _header(), _barnacles())
    for name, s, roll in (("eye_L", 1, 9), ("eye_R", -1, -15)):
        base = (s * .20, -.26, CZ + H / 2)
        m.part(name, base, "body", pose=P).add(_eye(s, .27 if s > 0 else .20, roll).at(*base))
    _claws(m)
    _legs(m)
    m.marker("fx_cast", (0, -.8, 1.0))
    m.marker("fx_hit", (0, -.4, .8))
    return m


def _shell():
    """Two-part moulded package, notch at one end, printed like it matters."""
    g = k.box(W, D, H * .52, .025, 2, "graphite", taper=(1.03, 1.05)).at(0, 0, CZ - H * .24)
    g += k.box(W * 1.03, D * 1.05, H * .52, .04, 3, "graphite", taper=(.90, .82)).at(0, 0, CZ + H * .26)
    top = CZ + H * .52
    g += k.slab(k.circle2(.10, 18), .012, .004, mat="black_glass", back=False).face("top").at(-W * .39, -.02, top - .004)
    g += (k.print_text("LKG-14", .17, "label", "mono").at(0, 0, .05) + k.print_text("DO NOT CONFIGURE", .058, "label", "mono").at(0, 0, -.09)).face("top").at(.06, -.12, top + .001)
    g += k.box(W * .7, D * .6, .06, .02, 2, "dark_steel").at(0, 0, CZ - H * .52)
    sticker = k.label(.20, .13, "1-2 ON", bar="orange", lines=1, seed=4).rot(y=7)
    return g + sticker.face("left").at(W * .507, .06, CZ - .04) + k.label(.22, .14, "2-3 OFF", bar="teal", lines=1, seed=6).face("right").at(-W * .507, .05, CZ - .03)


def _mouth():
    """The front row of pins never got a job, so it became teeth."""
    y = -D / 2 - .012
    g = k.slab(k.rect2(.84, .10, .03, 3), .014, .005, mat="black_glass", back=False).at(0, y + .004, CZ - .035)
    for i in range(9):
        l = (.13, .10, .12, .09, .11, .10, .13, .08, .12)[i]
        tooth = k.box(.052, .028, l, .004, 1, "gold_pin") + k.box(.028, .024, .05, .003, 1, "gold_pin", taper=(.6, .8)).rx(180).at(0, 0, -l / 2 - .018)
        g += tooth.rot(y=(i % 3 - 1) * 4).at((i - 4) * .088, y - .018, CZ + .012 - l / 2)
    return g + k.box(.90, .05, .035, .01, 2, "graphite").at(0, y - .012, CZ + .030)


def _header():
    """Pins out. Two of them have been shorted since the factory."""
    pitch, g = .145, k.box(.76, .32, .10, .01, 2, "graphite").at(0, .17, CZ + H * .52 + .04)
    z = CZ + H * .52 + .06
    for i in range(5):
        for j in range(2):
            x, y = (i - 2) * pitch, .17 + (j - .5) * pitch
            if (i, j) == (4, 0):
                g += k.box(.038, .038, .20, .008, 1, "gold_pin", taper=(.5, .5)).rot(x=28, y=34).at(x + .05, y - .04, z + .07)
                continue
            g += k.box(.038, .038, .36, .008, 1, "gold_pin", taper=(.55, .55)).at(x, y, z + .18)
    cap = k.box(.115, .27, .24, .018, 2, "orange", taper=(.92, .96)).at(0, 0, .13) + k.box(.05, .20, .02, .004, 1, "black_glass").at(0, 0, .245)
    return g + cap.at(-pitch, .17, z + .02)


def _barnacles():
    g = k.ceramic(.055, "orange", .03).rot(y=14, z=20).at(.50, -.12, CZ + H * .5) + k.solder_blob(.05).at(.42, -.22, CZ + H * .5)
    g += k.solder_blob(.035).at(-.52, .22, CZ + H * .5)
    return g + k.resistor(.16, .028).rz(70).at(.52, .16, CZ + H * .5)


def _eye(s, stalk, roll):
    """A 5 mm LED on its own two legs, under half a lid."""
    r = .088
    bulb = k.lathe([(r * 1.16, 0), (r * 1.16, .025), (r, .03), (r, .10), (r * .88, .145), (r * .55, .178), (0, .19)], 18, ["bone", "bone"] + ["led_amber"] * 4, edge=(1,), sharp=70).stand("front")
    pupil = k.slab(k.rect2(.034, .070, .016, 3), .05, .006, mat="black_glass", back=False).at(-s * .014, -.146, -.022)
    lid = k.lathe([(r * 1.10, .012), (r * 1.10, .115), (r * .95, .165), (r * .60, .20)], 12, "graphite", arc=180, sharp=70).stand("front").at(0, 0, .012)
    lid = lid.rot(y=-s * 20)
    head = (bulb + pupil + lid).rot(x=-13, y=roll * .3, z=s * 4)
    z = stalk + .06
    g = head.at(s * .03, -.02, z)
    for o in (-.032, .032):
        g += k.tube([(o, 0, -.02), (o * 1.1, .02, stalk * .5), (o + s * .03, .03, stalk + .03), (o + s * .03, 0, z)], .012, 6, "steel", 3)
    return g + k.solder_blob(.055).at(0, 0, -.004)


def _shunt(l, mat):
    """Jumper cap split down the middle into a claw, contacts showing."""
    o = [(0, 0), (.30, .03), (.50, .28), (.50, .66), (.30, .98), (.14, 1.04), (.15, .92), (.25, .62), (.16, .34), (0, .26)]
    jaw = k.slab([(x * l, z * l) for x, z in k.round2(o, .05, 2)], l * .50, l * .05, mat=mat).at(0, l * .25, 0)
    jaw += k.Geo.join(k.box(l * .035, l * .40, l * .05, .004, 1, mat).at(l * .505, 0, l * z) for z in (.34, .44, .54, .64))
    jaw += k.box(l * .05, l * .26, l * .46, .006, 1, "gold_pin").rot(y=-7).at(l * .185, 0, l * .60)
    jaw += k.Geo.join(k.box(l * .09, l * .22, l * .07, .006, 1, "gold_pin", taper=(.4, .8)).ry(-90).at(l * .125, 0, l * z) for z in (.46, .62, .78))
    return jaw.ry(13).both() + k.joint(l * .16, l * .62, "graphite", "brass", axis="y").at(0, 0, l * .12)


def _claws(m):
    """One claw is configured larger than the other."""
    specs = (("arm_R", [(-.56, -.26, .70), (-.98, -.32, .72), (-1.00, -.44, 1.02)], .46, "teal", (-.02, -.30, 1), -20),
             ("arm_L", [(.56, -.26, .66), (.88, -.46, .58), (.64, -.76, .52)], .30, "oxblood", (-.62, -.70, .22), 10))
    for name, pts, l, mat, aim, roll in specs:
        a = m.part(name, pts[0], "body")
        a.add(k.limb(pts, .062, .92, "steel", "graphite", "brass", "box"), k.cyl(.055, .10, .01, 12, "graphite").aim(aim).at(*pts[-1]))
        a.add(_shunt(l, mat).aim(aim, roll).at(*pts[-1]))


def _legs(m):
    """Six bent pins. The caps are shoes. None of them match."""
    caps = ("teal", "orange", "yellowed", "oxblood", "bone", "teal")
    n = 0
    for s, side in ((1, "L"), (-1, "R")):
        for i, (y, yaw, reach) in enumerate(((-.16, -26, .50), (.10, 4, .56), (.32, 34, .50))):
            hip = (s * .56, y, CZ - .02 - y * .25)
            up = (.6, 0, 1)
            wide = k.sweep(k.rect2(.125, .036, .008, 1), [(-.05, 0, 0), (.12, 0, .02), (reach * .62, 0, .17), (reach * .80, 0, .10)], "steel", up=up, sharp=30)
            zf = -hip[2]
            thin = k.sweep(k.rect2(.066, .032, .006, 1), [(reach * .74, 0, .125), (reach * .84, 0, .04), (reach, 0, zf + .12)], "steel", up=up, sharp=30)
            shoe = k.box(.10, .19, .17, .018, 2, caps[n], taper=(.86, .92)).at(0, 0, .085) + k.box(.05, .11, .012, .002, 1, "black_glass").at(0, 0, .17)
            leg = (wide + thin + shoe.at(reach, 0, zf)).rz(yaw)
            leg = leg if s > 0 else leg.mirror()
            m.part(f"leg_{side}{i + 1}", hip).add(leg.at(*hip))
            n += 1
