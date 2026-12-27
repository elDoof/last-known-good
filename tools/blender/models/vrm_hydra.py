"""VRM Hydra: three choke-block heads on copper-wound necks, sharing one heatsink and one opinion."""
from mathutils import Vector

import kit as k

SHOT = dict(az=20, el=7)

#        name  neck points (base first)                                                   aim (yaw, pitch, roll) size  coat
HEADS = (("1", [(0, -.12, 1.02), (.04, .10, 1.42), (-.03, .06, 1.86), (.02, -.24, 2.14)], (4, 8, -4), 1.18, "graphite"),
         ("2", [(.40, -.10, .98), (.66, .06, 1.24), (.92, -.04, 1.50), (.90, -.38, 1.66)], (24, 20, 10), .95, "teal"),
         ("3", [(-.40, -.12, .98), (-.72, -.02, 1.12), (-.98, -.16, 1.30), (-.92, -.52, 1.26)], (-22, 4, -14), .95, "graphite"))


def build():
    m = k.Model("vrm_hydra", "elite")
    m.part("body", (0, .1, .55)).add(_board(), _hump(), _spines())
    for h in HEADS:
        _head(m, *h)
    _legs(m)
    _tail(m)
    m.marker("fx_cast", (0, -.7, 2.1))
    m.marker("fx_hit", (0, -.4, 1.3))
    return m


def _board():
    """Snapped-off corner of a motherboard, worn like a saddle blanket."""
    o = [(-.62, -.52), (.58, -.52), (.66, -.40), (.66, .30), (.50, .36), (.56, .50), (.30, .62), (-.10, .56), (-.22, .64), (-.62, .58)]
    b = k.pcb(1.25, 1.1, .035, outline=o, seed=12, traces=26, holes=False).face("top").at(0, .02, .58)
    b += k.row(k.inductor(.17, .13, "R15"), 3, (.23, 0, 0)).at(.02, -.38, .615)
    for i, x in enumerate((-.50, -.50, .54)):
        y = (-.38, -.16, -.36)[i]
        b += k.capacitor(.062, .20, ("oxblood", "graphite", "graphite")[i], bulge=(0, .9, 0)[i], seg=18).rz(60).at(x, y, .615)
    b += k.box(.98, .80, .10, .03, 2, "dark_steel").at(0, .02, .52)
    haz = k.hazard(.62, .085, .06).at(.0, -.385, .52)
    lab = k.label(.22, .13, "12 V", bar="orange", lines=2, seed=2)
    b += haz + lab.face("left").at(.492, -.05, .52) + k.bundle((.3, .3, .62), (.52, -.05, .62), ("orange", "yellowed", "graphite"), .014, .06, a_dir=(.35, .1, .3), b_dir=(.1, .3, .2))
    return b


def _hump():
    """Finned torso with a clipped-on fan-less cooler and retention clips."""
    g = k.heatsink(.92, .74, .44, 13, "steel", base=.2).at(0, .08, .61)
    clip = k.tube([(-.52, 0, .0), (-.50, 0, .40), (-.40, 0, .47), (0, 0, .43), (.40, 0, .47), (.50, 0, .40), (.52, 0, .0)], .016, 7, "copper", 3)
    g += clip.at(0, -.14, .60) + clip.at(0, .30, .60)
    plate = k.slab(k.rect2(1.04, .30, .05, 3), .05, .014, mat="dark_steel").face("top").at(0, -.10, .98)
    g += plate + k.screws(.92, .20, .02, "steel", "hex", skip=(3,)).face("top").at(0, -.10, 1.03)
    face = k.label(.30, .17, "NO STEP", bar="oxblood", lines=2, seed=9).rot(y=-6).at(.16, -.302, .82)
    return g + face + k.tape_strip(.16, .05, "yellowed", 3).rot(y=30).at(.03, -.306, .90)


def _spines():
    """Electrolytics down the back, tallest first. One has already gone."""
    g = k.Geo()
    for i, (y, r, h, c) in enumerate(((.16, .085, .34, "graphite"), (.32, .075, .28, "oxblood"), (.44, .06, .20, "graphite"))):
        for s in (-1, 1):
            burst = (i, s) == (1, 1)
            cap = k.capacitor(r, h * (.8 if burst else 1), c, bulge=1.0 if burst else .15, seg=18).rot(x=-14 - i * 12, y=s * 16)
            g += cap.at(s * .20, y, .98 - i * .02)
            if burst:
                g += k.lumpy(k.sphere(r * .8, 9, 6, "toner"), .05, 9, 4).at(s * .27, y + .11, .96 + h * .74)
    return g


def _skull(coat, burnt=False):
    """Choke-block head pointing to -Y, neck joint at the origin. Returns (head, jaw, hinge)."""
    top = k.hull([(-.15, .06, -.02), (.15, .06, -.02), (-.16, .04, .15), (.16, .04, .15), (-.13, -.34, .0), (.13, -.34, .0), (-.115, -.36, .07),
                  (.115, -.36, .07), (-.14, -.12, .19), (.14, -.12, .19)], .022, 2, coat)
    # copper wound round the snout, with the ferrite nose showing
    wind = k.Geo.join(k.slab(k.rect2(.30 - i * .008, .125 - i * .006, .035, 3), .026, .010, seg=1, mat="copper", back=True).at(0, -.165 - i * .031, .066 - i * .004) for i in range(5))
    nose = k.print_text("R15", .07, "label", "mono").face("top").rot(x=14).at(0, -.02, .176)
    nostril = k.disc(.014, "black_glass", 8, .001).rot(x=12).at(.045, -.374, .05).both()
    brow = k.slab([(-.02, .008), (.12, .052), (.135, .082), (-.02, .044)], .07, .008, mat="dark_steel").rot(x=-14).at(.028, -.115, .150).both()
    eye = k.slab([(.022, -.024), (.10, -.030), (.142, .046), (.026, .006)], .012, .003, mat="led_red" if not burnt else "led_amber", back=False).rot(x=-8)
    eyes = (eye.both() if not burnt else eye + k.disc(.026, "black_glass", 10).at(-.085, 0, .012)).at(0, -.176, .150)
    socket = k.box(.28, .06, .09, .012, 1, "black_glass").at(0, -.145, .152)
    pins = k.Geo()
    for x, l in ((-.115, .12), (-.07, .06), (-.02, .05), (.03, .06), (.075, .05), (.118, .12)):
        pins += k.box(.024, .024, l, 0, 1, "gold_pin", taper=(.25, .25)).rx(180).at(x, -.335, -l / 2 + .012)
    frill = k.ring(k.box(.045, .012, .16, 0, 1, "steel", taper=(.55, 1)).at(0, 0, .20), 7, "y", -78, 156).rot(x=-24).at(0, .06, .05)
    ears = k.lathe([(0, 0), (.02, .012), (.02, .05), (0, .062)], 8, ("brass", "oxblood", "brass")).stand("left").at(.155, -.02, .10).both()
    head = top + wind + nose + nostril + brow + eyes + socket + pins + frill + ears
    if burnt:
        head += k.lumpy(k.sphere(.07, 12, 7, "toner", .4), .05, 9, 3).at(-.10, -.20, .13) + k.tape_strip(.18, .05, "yellowed", 5).face("top").rot(x=18, z=35).at(.03, -.06, .192)
    jaw = k.hull([(-.13, .02, -.055), (.13, .02, -.055), (-.12, .02, .0), (.12, .02, .0), (-.10, -.33, -.035), (.10, -.33, -.035), (-.10, -.34, .005), (.10, -.34, .005)], .012, 2, "dark_steel")
    for x, l in ((-.09, .09), (-.035, .05), (.03, .05), (.09, .09)):
        jaw += k.box(.022, .022, l, 0, 1, "gold_pin", taper=(.25, .25)).at(x, -.31, l / 2)
    jaw += k.box(.09, .26, .014, .005, 1, "oxblood").rot(x=6).at(0, -.17, .016)
    return head, jaw, (0, .0, -.03)


def _head(m, key, neck, aim, size, coat):
    yaw, pitch, roll = aim
    base = neck[0]
    h = m.part(f"head_{key}", base, "body")
    ends = [Vector(p) for p in neck]
    h.add(k.coil_along(ends, .062 * size, 20, .022 * size, seg=8, wseg=3, sub=4, size=lambda t: 1.25 - .38 * t))
    h.add(k.cyl(.115 * size, .06, .012, 20, "graphite").at(base[0], base[1], base[2] - .02), k.ring(k.screw(.016).face("top").at(.095 * size, 0, .040), 5).at(*base))
    at = ends[-1] + Vector((0, -.02, -.02))
    pose = k.Pose(x=pitch, y=roll, z=yaw, move=at, scale=size)
    head, jaw, hinge = _skull(coat, key == "3")
    collar = k.cyl(.088, .09, .012, 18, "steel").stand("front").at(0, .10, .05) + k.cyl(.10, .03, .008, 18, "orange" if key == "1" else "graphite").stand("front").at(0, .12, .05)
    h.add(pose(head + collar))
    j = m.part(f"jaw_{key}", pose(hinge), f"head_{key}")
    j.add(pose(jaw.rot(x={"1": 24, "2": 13, "3": 30}[key], about=(0, .02, 0)).at(0, 0, -.022)))


def _legs(m):
    """Power-transistor feet: steel tab up the shin, three gold toes."""
    specs = (("leg_FL", (.44, -.34, .52), (.70, -.52, .40), 1), ("leg_FR", (-.44, -.34, .52), (-.72, -.60, .40), -1),
             ("leg_BL", (.44, .38, .52), (.70, .52, .40), 1), ("leg_BR", (-.44, .38, .52), (-.70, .50, .40), -1))
    for name, hip, knee, s in specs:
        g = k.segment(hip, knee, .085, .075, "dark_steel", "box") + k.joint(.10, .19, "copper", "steel", axis="y").at(*knee)
        x, y = knee[0] + s * .05, knee[1] - .03
        block = k.box(.23, .15, .23, .018, 2, "graphite", taper=(.92, .9)).at(0, 0, .225)
        tab = k.slab(k.rect2(.21, .16, .012, 2, 0, .08), .024, .005, [k.circle2(.034, 14, 0, .095)], mat="steel").at(0, .08, .32)
        toes = k.Geo()
        for i in (-1, 0, 1):
            toes += k.tube([(i * .07, -.05, .13), (i * .085, -.13, .13), (i * .10, -.20, .07), (i * .105, -.25, .012)], .019, 6, "gold_pin", 2)
        heel = k.box(.17, .10, .13, .02, 2, "graphite").at(0, .03, .065)
        g += (block + tab + toes + heel + k.print_text("Q" + name[-2], .06, "label", "mono").at(0, -.0755, .23)).rz(s * 16).at(x, y, 0)
        m.part(name, hip).add(g)


def _tail(m):
    """Supply lead, still looking for a supply."""
    t = m.part("tail_1", (0, .48, .60), "body")
    cols = ("orange", "graphite", "yellowed", "graphite")
    for i, c in enumerate(cols):
        o = Vector(((i % 2 - .5) * .05, 0, (i // 2 - .5) * .05))
        t.add(k.tube([o + Vector(p) for p in ((.05, .46, .60), (.10, .78, .54), (.46, .96, .60), (.86, .84, .86), (1.02, .62, 1.12))], .021, 6, c, 4))
    plug = k.box(.17, .13, .15, .014, 2, "bone").at(0, 0, .09) + k.grid(k.quad(.036, .036, "black_glass"), 3, 2, (.05, 0, 0), (0, 0, .055)).face("top").at(0, 0, .165)
    t.add(plug.aim((.35, -.5, .6)).at(1.02, .62, 1.12))
