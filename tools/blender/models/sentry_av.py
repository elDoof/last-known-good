"""Beat Cop AV: a badge on a tank tread with a cap, a moustache and a barcode scanner. Evening."""
import kit as k

SHOT = dict(az=24, el=7)
P = k.Pose(x=3, y=3, about=(0, 0, .45))
FY, CZ = -.13, 1.04
BADGE = [(0, -.62), (.20, -.52), (.38, -.34), (.47, -.10), (.47, .22), (.52, .40), (.34, .42), (.16, .38), (0, .46)]


def _badge(scale=1.0):
    pts = BADGE + [(-x, z) for x, z in reversed(BADGE[1:-1])]
    return k.round2([(x * scale, z * scale) for x, z in pts], .03 * scale, 2)


def build():
    m = k.Model("sentry_av", "enemy")
    body = m.part("body", (0, .05, .45), pose=P)
    body.add(_torso(), _face(), _tally())
    _eyes(m)
    _cap(m)
    _scanner_arm(m)
    _baton_arm(m)
    m.part("leg_tread", (0, .05, .30)).add(_tread())
    m.part("tail_ticket", P((.36, .12, .74)), "body").add(_ticket())
    m.marker("fx_cast", (.6, -.8, 1.0))
    m.marker("fx_hit", (0, -.3, 1.05))
    return m


def _torso():
    """The shield is the whole officer. Behind it, a box of rules."""
    g = k.slab(_badge(), .15, .045, seg=3, mat="putty").at(0, FY + .15, CZ)
    rim = k.slab(_badge(.93), .022, .008, [_badge(.84)], 1, "pcb_navy", False)
    g += rim.at(0, FY + .002, CZ)
    g += k.box(.66, .30, .62, .04, 2, "putty_dark").at(0, .17, CZ + .02)
    back = k.vents(.40, .22, 6, "putty_dark").at(0, 0, .12) + k.label(.30, .16, "UNIT 9", bar="teal", lines=2, seed=3).at(-.10, 0, -.14) + k.led(.016, "led_green").at(.22, 0, -.12)
    g += back.face("back").at(0, .32, CZ)
    g += k.cyl(.12, .20, .02, 16, "graphite").at(0, .06, .40) + k.Geo.join(k.torus(.135, .022, 16, 6, "rubber").at(0, .06, .42 + i * .04) for i in range(4))
    g += k.joint(.09, .16, "graphite", "brass").at(.46, .06, CZ + .17) + k.joint(.09, .16, "graphite", "brass").at(-.46, .06, CZ + .17)
    return g + k.screw(.022, "steel").at(.42, FY, CZ + .33) + k.disc(.015).at(-.42, FY, CZ + .33)


def _face():
    """Visor and a regulation moustache made of brush seal."""
    g = k.slab(k.rect2(.68, .21, .06, 4), .035, .012, [k.rect2(.60, .13, .04, 4)], mat="graphite", back=False).at(0, FY, CZ + .20)
    g += k.quad(.61, .14, "black_glass", 0, CZ + .20, .006).at(0, FY, 0)
    hair = k.Geo()
    for i in range(15):
        x = (i - 7) * .036
        l = .125 - abs(x) * .16 + (i % 3) * .008
        hair += k.box(.030, .050, l, .006, 1, "graphite", taper=(.85, .8)).rx(180).rot(y=-x * 95).at(x, FY - .040, CZ + .045 - l / 2 - abs(x) * .10)
    clip = k.slab([(-.27, -.03), (0, .025), (.27, -.03), (.25, .02), (0, .075), (-.25, .02)], .06, .012, mat="steel").at(0, FY, CZ + .045)
    return g + hair + clip


def _tally():
    """It keeps a tally. It is proud of the tally."""
    g = k.sevenseg("016", .12, "led_red").at(0, FY - .002, CZ - .245)
    g += k.print_text("CARDS / TURN", .036, "graphite").at(0, FY - .002, CZ - .128)
    marks = k.Geo()
    for i in range(9):
        x = -.075 + (i % 5) * .022 + (i // 5) * .13
        marks += k.quad(.007, .05, "oxblood", x, 0) if i % 5 < 4 else k.quad(.11, .007, "oxblood", x - .055, 0)
    return g + marks.at(-.01, FY - .002, CZ - .375)


def _eyes(m):
    e = m.part("eye_pair", (0, FY + .20, CZ + .20), "body", pose=P)
    for s in (-1, 1):
        lamp = k.slab([(-.075, -.040), (.075, -.040), (.075, .030 if s > 0 else .008), (-.075, .008 if s > 0 else .030)], .012, .004, mat="led_amber", back=False)
        e.add(lamp.at(s * .155, FY - .008, CZ + .195))
    e.add(k.quad(.028, .055, "black_glass", .135, CZ + .188, .0135).at(0, FY - .008, 0), k.quad(.028, .055, "black_glass", -.175, CZ + .188, .0135).at(0, FY - .008, 0))


def _cap(m):
    """Peaked cap, half a size too small. The beacon is not standard issue."""
    z = CZ + .395
    h = m.part("head_cap", (0, .02, z), "body", pose=P)
    crown = k.lathe([(.31, -.03), (.325, .07), (.46, .19), (.455, .225), (.36, .25), (0, .27)], 28, ["graphite", "pcb_navy", "pcb_navy", "pcb_navy", "pcb_navy"], edge=(2,), sharp=60).scale(1, .82, 1)
    piping = k.torus(.462, .010, 28, 5, "brass").scale(1, .82, 1).at(0, 0, .205)
    peak = [(-.30, 0), (-.27, .13), (-.14, .21), (0, .235), (.14, .21), (.27, .13), (.30, 0), (.15, .035), (0, .05), (-.15, .035)]
    brim = k.slab(k.round2(peak, .02, 2), .022, .008, mat="black_glass").face("bottom").rx(20).at(0, -.215, .035)
    badge = k.slab(_badge(.17), .022, .007, mat="brass", back=False) + k.poly([(-.030, .0), (-.012, -.026), (.034, .030), (.022, .038), (-.011, -.004), (-.020, .008)], "graphite", .0228)
    badge = badge.rx(-34).at(0, -.318, .135)
    h.add((crown + piping + brim + badge).rot(y=-6).at(0, .02, z))
    base = (.03, .02, z + .262)
    h.add((k.cyl(.10, .04, .01, 18, "steel") + k.cyl(.085, .03, .004, 18, "graphite").at(0, 0, .04)).at(*base))
    lens = [(.075, 0), (.078, .09), (.06, .125), (0, .135)]
    lamp = k.lathe(lens, 12, "led_red", arc=180, sharp=80).rz(150) + k.lathe(lens, 12, "oxblood", arc=180, sharp=80).rz(-30)
    top = (base[0], base[1], base[2] + .07)
    m.part("orbit_beacon", top, "head_cap", pose=P).add(lamp.at(*top))


def _scanner_arm(m):
    """Do you know how many cards you were doing?"""
    sh, el, wr = P((-.50, .06, CZ + .17)), (-.80, -.06, .90), (-.66, -.46, 1.04)
    a = m.part("arm_R", sh, "body")
    a.add(k.limb([sh, el, wr], .052, .85, "steel", "graphite", "brass"))
    grip = k.box(.085, .11, .24, .025, 2, "graphite", taper=(1, 1.05)).rx(-12).at(0, .02, -.04)
    top = k.hull([(-.07, .10, .06), (.07, .10, .06), (-.075, .08, .17), (.075, .08, .17), (-.12, -.24, .06), (.12, -.24, .06), (-.12, -.24, .20), (.12, -.24, .20)], .022, 2, "yellowed")
    nose = k.slab(k.rect2(.21, .115, .02, 2), .03, .008, mat="graphite").at(0, -.232, .13) + k.quad(.175, .080, "black_glass", 0, .13, .031).at(0, -.232, 0) + k.quad(.165, .020, "led_red", 0, .13, .0325).at(0, -.232, 0)
    trig = k.box(.03, .03, .07, .008, 1, "orange").at(0, -.055, .035)
    gun = grip + top + nose + trig
    fingers = k.Geo.join(k.box(.12, .13, .042, .014, 1, "rubber").at(0, .01, -.10 + i * .05) for i in range(3))
    a.add((gun + fingers).rot(x=4, z=12).at(wr[0], wr[1] - .02, wr[2] + .06))
    a.add(k.cable((wr[0], wr[1] + .02, wr[2] - .10), (-.30, .24, .82), .013, a_dir=(-.05, .05, -.35), b_dir=(-.3, .1, -.1), mat="graphite", seg=6))


def _baton_arm(m):
    """The other hand has a torch. It is mostly for the weight."""
    sh, el, wr = P((.50, .06, CZ + .17)), (.74, .12, .88), (.80, -.16, .68)
    a = m.part("arm_L", sh, "body")
    a.add(k.limb([sh, el, wr], .052, .85, "steel", "graphite", "brass"))
    b = k.cyl(.040, .52, .008, 14, "graphite").at(0, 0, -.18) + k.cyl(.052, .05, .008, 14, "orange").at(0, 0, .14)
    b += k.lathe([(.040, .34), (.075, .42), (.078, .50), (.066, .505), (.055, .47)], 16, "graphite", edge=(2,)) + k.disc(.066, "black_glass", 14).face("top").at(0, 0, .480) + k.dome(.034, .014, 12, 3, "led_white", False).at(0, 0, .482)
    b += k.Geo.join(k.torus(.041, .006, 12, 4, "rubber").at(0, 0, -.14 + i * .03) for i in range(4))
    fist = k.Geo.join(k.box(.13, .13, .045, .015, 1, "rubber").at(0, 0, -.045 + i * .05) for i in range(3))
    a.add((b + fist).aim((.42, -.75, .30)).at(*wr))


def _tread():
    """One wide tread with a mudguard. Nine traces a night, every night."""
    g = k.tread(.86, .155, .40, 26).at(0, .03, 0)
    guard = k.sweep(k.rect2(.46, .03, .01, 1), [(0, -.36, .24), (0, -.30, .335), (0, -.18, .365), (0, .20, .365), (0, .36, .325), (0, .43, .22)], "pcb_navy", up=(0, 0, 1), sharp=40)
    g += guard + k.box(.30, .36, .08, .015, 2, "graphite").at(0, .04, .40)
    g += k.hazard(.30, .05).rx(38).at(0, -.352, .295) + k.led(.030, "led_white").rx(12).at(.17, -.395, .235).both()
    for s in (-1, 1):
        side = "left" if s > 0 else "right"
        g += k.box(.025, .56, .06, .008, 1, "steel").at(s * .218, .03, .155)
        g += k.Geo.join(k.bolt(.03, .02, "brass").face(side).at(s * .228, y, .155) for y in (-.244, .304))
    return g


def _ticket():
    """The citation printer. It has been printing since the first card."""
    x, y, z = .36, .12, .74
    g = k.box(.17, .22, .16, .02, 2, "graphite").at(x, y, z) + k.quad(.13, .012, "led_amber", 0, 0).at(x, y - .11, z + .055)
    pts = [(x, y - .09, z - .02), (x + .03, y - .19, z - .05), (x + .07, y - .24, z - .22), (x + .08, y - .20, z - .44), (x + .10, y - .28, z - .62), (x + .14, y - .46, z - .725), (x + .17, y - .62, z - .71)]
    return P(g) + k.paper_strip(pts, .13, rows=2, holes=False, up=(0, -1, .5), sub=3, seed=5)
