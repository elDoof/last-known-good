"""REDLINE, the Overclocker: a tower case with no side panel and no patience. Built like a hot rod."""
import kit as k

SHOT = dict(az=30, el=8)
W, D, H, Z0 = .44, .62, 1.06, .54
FY = -D / 2
LEAN = k.Pose(x=6, y=-7, about=(0, 0, Z0))
FAN_AT, FAN_R = (.47, .20, .98), .56


def build():
    m = k.Model("redline", "character")
    body = m.part("body", (0, 0, Z0), pose=LEAN)
    body.add(_case(), _front(), _guts(), _exhausts())
    fan = m.part("fan_main", FAN_AT, "body", rot=(0, 0, 48), pose=LEAN)
    rotor = k.fan(FAN_R, .13, 7, "graphite", "orange", None, pitch=36)
    fan.add_local(rotor.only("rotor"), k.label(.13, .06, "9000 RPM", lines=0).at(0, -.13 * .88, 0))
    body.geo = body.geo + fan.place(rotor.only("shroud") + _fan_trim())
    body.add(_brackets())
    _face(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", LEAN((.44, -.7, 1.62)))
    m.marker("fx_hit", LEAN((0, FY, 1.1)))
    return m


def _case():
    g = k.tower(W, D, H, "putty", (), "left", feet=False, floppy=False, power=False, vent=False).at(0, 0, Z0)
    g += k.box(W * .8, D * .62, .07, .014, 2, "dark_steel").at(0, .02, Z0 - .03)
    side = k.slots(.3, .2, 9).at(0, 0, 1.36) + k.label(.2, .13, "WARRANTY", bar="oxblood", lines=2).ry(-8).at(-.06, 0, 1.05)
    side += k.poly([(-.31, .62), (-.05, .62), (.18, .9), (.31, .9), (.31, 1.0), (.13, 1.0), (-.1, .72), (-.31, .72)], "orange")
    return g + side.face("right").at(-W * .485, .02, 0)


def _front():
    """Taped racing stripe, turbo switch and the warranty seal, broken long ago."""
    g = k.tape_strip(.075, .98, "orange", 3).at(-.135, FY, Z0 + H / 2)
    g += k.quad(.014, .97, "graphite", -.082, Z0 + H / 2, .0016)
    g += k.slots(.2, .1, 7).at(.06, FY, Z0 + .10)
    z = .845
    g += k.slab(k.rect2(.18, .07, .008, 2), .008, .002, mat="graphite", back=False).at(.09, FY, z)
    g += k.print_text("TURBO", .03, "label").at(.055, FY - .008, z) + k.button(.042, .042, .02, "orange", .01).at(.148, FY - .008, z)
    g += k.gauge(.095, title="x100C", rim="steel").at(.075, FY, .99)
    g += k.label(.12, .05, "VOID", bar=None, lines=1, ink="oxblood").rot(y=-24).at(.165, FY, .74)
    g += k.screw(.012).at(-.195, FY, Z0 + .03) + k.screw(.012).at(.195, FY, Z0 + .03) + k.disc(.008).at(.195, FY, Z0 + H - .03)
    return g


def _guts():
    """Everything that should be behind a side panel."""
    wall = k.pcb(.5, .6, seed=5, traces=14, parts=4)
    wall += k.heatsink(.17, .17, .10, 7, "copper", notch=.18).stand("front").at(-.03, -.012, .12)
    wall += k.Geo.join(k.ram_stick(.2, .06, 4).ry(90).rot(z=0).at(.13 + i * .035, -.012, .14) for i in range(2))
    wall += k.row(k.capacitor(.018, .06, "teal", seg=10), 4, (.05, 0, 0)).stand("front").at(-.1, -.012, .26)
    wall += k.chip_qfp(.1, 7, .016).stand("front").at(.1, -.012, -.13)
    wall += k.inductor(.05, .035).stand("front").at(-.19, -.012, .16)
    wall += k.led(.009, "led_red").at(.2, -.012, -.02) + k.led(.009, "led_amber").at(.2, -.012, -.06)
    g = wall.face("left").at(-W * .485 + .03, .04, 1.22)
    g += k.quad(.4, .02, "led_amber").face("bottom").at(-.02, -.1, Z0 + H - .03)
    g += k.psu(.32, .26, .16).at(-.02, .14, Z0 + .02)
    g += k.bundle((.05, .08, .74), (-.12, -.12, 1.0), ("orange", "yellowed", "graphite", "oxblood"), .009, .05, a_dir=(.28, -.1, .1), b_dir=(.3, 0, -.05))
    g += k.ribbon([(-.13, -.12, 1.3), (.06, -.16, 1.36), (.12, -.1, 1.5), (.04, -.12, 1.56)], .1, 8, up=(0, 1, 0))
    g += k.bundle((.1, .2, .7), (.20, .2, .62), ("orange", "graphite"), .009, .04, a_dir=(.2, 0, -.05), b_dir=(.16, .1, -.35))
    return g


def _exhausts():
    """Heat pipes, straight out of the lid, tuned by ear."""
    g = k.Geo()
    for x, y, h, out in ((-.13, .04, .24, .10), (-.03, .11, .33, .13), (.08, .17, .27, .16)):
        z = Z0 + H
        g += k.tube([(x, y, z - .3), (x, y, z + h * .45), (x + .01, y + out * .35, z + h * .8), (x + .02, y + out, z + h)], .03, 10, "copper", 3)
        tip = k.lathe([(.03, 0), (.036, .02), (.043, .07), (.045, .075), (.036, .072), (.024, .01), (0, .01)], 12, ["copper"] * 4 + ["toner"] * 2, edge=(2, 3))
        g += tip.aim((.05, out, h * .34)).at(x + .02, y + out - .01, z + h - .005)
        g += k.cyl(.045, .02, .004, 16, "graphite").at(x, y, z)
        g += k.cyl(.036, .016, .003, 12, "steel").at(x, y, z + h * .3)
    return g


def _fan_trim():
    d = .13
    g = k.fan_guard(FAN_R * .43, 3, .006).at(0, -d - .012, 0)
    g += k.screws(FAN_R * .86, FAN_R * .86, .02, "steel", "hex", skip=(3,)).at(0, -d, 0)
    g += k.hazard(.2, .045).ry(0).at(-.02, -d, FAN_R * .465)
    return g


def _brackets():
    """Two shelf brackets and some faith."""
    x, y, z = FAN_AT
    g = k.Geo()
    for dz in (.2, -.2):
        g += k.segment((.2, -.16, z + dz), (x - .02, y - .10, z + dz * .9), .018, .018, "steel", "box")
        g += k.segment((.2, .24, z + dz), (x - .1, y + .12, z + dz * .9), .018, .018, "steel", "box")
        g += k.bolt(.016, .012).face("left").at(.214, .24, z + dz)
    return g + k.cable((x - .06, y + .14, z - .22), (.06, .2, .7), .011, a_dir=(-.05, .1, -.2), b_dir=(.1, .1, .05), mat="oxblood")


def _face(m):
    """Top bay is a visor, the optical drive is an underbite."""
    ez = 1.445
    b = m.parts["body"]
    b.add(k.slab(k.rect2(.42, .18, .016, 3), .024, .008, mat="graphite", back=False).at(0, FY, ez))
    b.add(k.slab(k.rect2(.39, .145, .012, 2), .004, .001, mat="black_glass", back=False).at(0, FY - .024, ez))
    brow = k.slab([(-.215, .0), (.0, -.045), (.215, .0), (.2, .055), (-.2, .055)], .085, .012, mat="putty").at(0, FY - .005, ez + .085)
    b.add(brow)
    eyes = m.part("eye_pair", (0, FY - .028, ez - .012), "body", pose=LEAN)
    eye = k.slab([(.03, -.04), (.14, -.04), (.172, .036), (.03, -.006)], .008, .002, mat="led_red", back=False)
    eyes.add(eye.both().at(0, FY - .028, ez - .008))
    jz = 1.245
    b.add(k.slab(k.rect2(.40, .135, .01, 2), .016, .004, [k.rect2(.33, .06, .006, 2)], mat="putty_dark", back=False).at(0, FY, jz))
    b.add(k.quad(.34, .07, "black_glass", 0, jz, .002).at(0, FY, 0))
    b.add(k.led(.007, "led_amber").at(.17, FY - .016, jz - .05), k.button(.04, .018, .008, "graphite", .003).at(.12, FY - .016, jz - .05))
    jaw = m.part("jaw", (0, FY, jz - .02), "body", pose=LEAN)
    tray = k.slab(k.rect2(.31, .15, .012, 2), .018, .004, [k.circle2(.018, 12)], 1, "graphite").face("top").at(0, FY - .055, jz - .034)
    tray += k.slab(k.rect2(.33, .055, .008, 2), .02, .006, mat="putty").at(0, FY - .118, jz - .02)
    tray += k.teeth(.27, 6, .036, .016, "keycap", .3, 6).at(0, FY - .112, jz + .004)
    jaw.add(tray.rot(y=4, x=3, about=(0, FY, jz)))
    needle = m.part("prop_needle", (.075, FY, .99), "body", rot=(0, .001, 0), pose=LEAN)
    needle.add_local(k.dial_needle(.095, value=.97))


def _arms(m):
    sh, el, wr = (-.235, -.12, 1.32), (-.60, -.06, 1.12), (-.36, -.20, .88)
    r = m.part("arm_R", sh, "body", pose=LEAN)
    r.add(k.sphere(.065, 14, 7, "orange").at(*sh), k.limb([sh, el, wr], .042, .86, "graphite", "graphite", "orange", ("tube", "piston")))
    r.add(k.hand(.13, "fist", "orange").mirror().rot(z=70).aim((.55, .1, -.35)).at(*wr))
    sh, el, wr = (.225, -.25, 1.30), (.56, -.28, 1.30), (.64, -.34, 1.60)
    l = m.part("arm_L", sh, "body", pose=LEAN)
    l.add(k.sphere(.065, 14, 7, "orange").at(*sh), k.limb([sh, el, wr], .042, .86, "graphite", "graphite", "orange", ("tube", "piston")))
    l.add(k.hand(.13, "grip", "orange").rot(z=10).aim((.1, -.12, 1)).at(*wr))
    c = k.clamp(.30, "oxblood").rot(y=16).at(.60, -.42, 1.56)
    l.add(c, k.cable((.60, -.42, 1.57), (.14, -.1, .80), .014, a_dir=(-.1, -.02, -.4), b_dir=(.35, -.25, -.2), mat="oxblood", n=10))


def _legs(m):
    """One foot planted, the other already tapping."""
    hip, kn, an = (.13, .02, .52), (.18, -.10, .31), (.17, .03, .10)
    leg = m.part("leg_L", hip)
    leg.add(k.limb([hip, kn, an], .05, .88, "graphite", "graphite", "steel", ("box", "tube"), last=True), _shoe().at(.17, .03, 0))
    hip, kn, an = (-.13, .02, .52), (-.18, -.17, .36), (-.20, -.17, .115)
    leg = m.part("leg_R", hip)
    leg.add(k.limb([hip, kn, an], .05, .88, "graphite", "graphite", "steel", ("box", "tube"), last=True))
    leg.add(_shoe().rot(x=-17, z=-14, about=(0, .08, 0)).at(-.20, -.17, .004))


def _shoe():
    g = k.box(.16, .30, .035, .012, 2, "bone").at(0, -.06, .0175)
    g += k.hull([(-.07, .085, .03), (.07, .085, .03), (.075, -.19, .03), (-.075, -.19, .03), (-.05, .075, .14), (.05, .075, .14),
                 (-.05, -.03, .14), (.05, -.03, .14), (-.06, -.18, .065), (.06, -.18, .065)], .016, 2, "orange")
    g += k.Geo.join(k.box(.07, .012, .012, .003, 1, "bone").rot(x=30).at(0, -.065 - i * .035, .125 - i * .019) for i in range(3))
    return g + k.poly([(-.05, .05), (.02, .05), (.06, .09), (-.01, .09)], "graphite").face("left").at(.0722, -.02, 0)
