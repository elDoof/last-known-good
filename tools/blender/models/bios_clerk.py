"""BIOS Clerk: a ROM chip in a green eyeshade, seated on the clock battery, approving things in triplicate."""
import kit as k

SHOT = dict(az=26, el=11)
W, D, H, Z0 = .60, .26, .92, .50
Y0 = .16                                       # where the clerk sits
FY = Y0 - D / 2
DESK_Y, DESK_Z = -.42, .74


def build():
    m = k.Model("bios_clerk", "enemy")
    body = m.part("body", (0, Y0, Z0))
    body.add(_chip(), _collar())
    _head(m)
    _arms(m)
    m.part("leg_stool", (0, Y0, .3)).add(_stool())
    m.part("leg_desk", (0, DESK_Y, DESK_Z)).add(_desk(), _paperwork())
    m.marker("fx_cast", (-.3, -.7, 1.4))
    m.marker("fx_hit", (0, -.1, 1.1))
    return m


def _chip():
    """Upright DIP. The pins are folded back like shirt sleeves."""
    zc = Z0 + H * .30
    g = k.box(W, D * .52, H * .60, .022, 2, "graphite", taper=(1.0, 1)).at(0, Y0 + D * .24, zc) + k.box(W * .97, D * .52, H * .60, .03, 3, "graphite").at(0, Y0 - D * .24, zc)
    pin = k.box(.10, .05, .055, .006, 1, "steel").at(.05, 0, 0) + k.box(.024, .15, .055, .006, 1, "steel").at(.095, .055, 0) + k.box(.022, .10, .030, .004, 1, "steel").at(.095, .17, 0)
    g += k.row(pin, 5, (0, 0, .105)).at(W / 2 - .01, Y0, zc - .01).both()
    back = k.label(.34, .22, "ROM 2.0", bar="teal", lines=2, seed=4).at(0, 0, .06) + k.quad(.16, .16, "black_glass", 0, -.16)
    return g + back.face("back").at(0, Y0 + D / 2, zc)


def _collar():
    """Shirt front, tie and a pocket full of resistors. Standards."""
    z = Z0 + H * .56
    g = k.slab([(-.20, 0), (0, -.33), (.20, 0), (.12, .02), (-.12, .02)], .014, .004, mat="paper", back=False).at(0, FY, z)
    wing = k.slab([(0, -.02), (.15, .015), (.17, -.075), (.06, -.115)], .026, .006, mat="paper", back=False)
    g += wing.both().at(0, FY - .012, z)
    tie = k.slab([(-.032, 0), (.032, 0), (.024, -.06), (.055, -.27), (0, -.34), (-.055, -.27), (-.024, -.06)], .024, .006, mat="oxblood", back=False)
    g += tie.ry(3).at(0, FY - .016, z - .02) + k.box(.12, .014, .020, .003, 1, "brass").at(.004, FY - .046, z - .17)
    pocket = k.slab(k.rect2(.13, .11, .015, 2), .014, .004, mat="putty", back=False).at(.20, FY - .004, z - .20)
    for i, c in enumerate(("oxblood", "teal", "orange")):
        pocket += k.cyl(.012, .13, .003, 8, c).at(.165 + i * .034, FY - .012, z - .20)
    return g + pocket


def _head(m):
    """Face by seven segments, mouth by PC speaker, eyeshade by regulation."""
    z = Z0 + H * .62
    h = m.part("head", (0, Y0, z), "body")
    zc = z + .205
    g = k.box(W * 1.02, D * 1.12, .40, .035, 3, "graphite", taper=(.98, .96)).at(0, Y0, zc)
    pin = k.box(.10, .05, .055, .006, 1, "steel").at(.05, 0, 0) + k.box(.024, .15, .055, .006, 1, "steel").at(.095, .055, 0)
    g += k.row(pin, 3, (0, 0, .105)).at(W / 2 - .01, Y0, zc).both()
    y = Y0 - D * .56
    g += k.slab(k.rect2(.535, .245, .025, 3), .020, .007, mat="putty_dark", back=False).at(0, y + .003, zc + .045)
    g += k.sevenseg("o-o", .155, "led_amber").at(0, y - .014, zc + .045)
    g += k.grille(.052, 3, "putty_dark").at(0, y, zc - .130) + k.led(.010, "led_green").at(.22, y, zc - .13)
    g += k.print_text("LKG BIOS", .036, "label", "mono").at(-.17, y - .001, zc - .135)
    # eyeshade: green celluloid on a strap
    zt = zc + .165
    peak = [(-.33, 0), (-.31, .16), (-.17, .255), (0, .28), (.17, .255), (.31, .16), (.33, 0)]
    g += k.slab(k.round2(peak, .03, 2), .018, .006, mat="pcb_green").face("bottom").rx(15).at(0, y + .012, zt + .005)
    g += k.slab(k.rect2(W * 1.08, D * 1.26, .05, 3), .055, .012, mat="cloth_dark").face("top").at(0, Y0, zt - .015)
    g += k.tube([(-.10, Y0 - .02, zt + .03), (-.13, Y0 - .10, zt + .15), (-.05, Y0 - .13, zt + .17)], .008, 5, "steel", 3) + k.tube([(.06, Y0, zt + .03), (.10, Y0 + .02, zt + .13), (.18, Y0 - .02, zt + .14)], .008, 5, "steel", 3)
    pencil = k.cyl(.016, .30, .002, 6, "yellowed") + k.cyl(.016, .05, .001, 6, "bone", .004).at(0, 0, .30) + k.cyl(.018, .035, .004, 8, "oxblood").at(0, 0, -.03)
    g += pencil.aim((.1, -.95, .12)).at(W / 2 + .045, Y0 + .10, zt - .055)
    h.add(g)


def _stamp():
    """APPROVED. Handle at the origin, business end down."""
    g = k.lathe([(.018, 0), (.026, .02), (.022, .07), (.045, .12), (.050, .155), (.035, .185), (0, .195)], 16, "oxblood", sharp=70)
    return g + k.box(.20, .12, .06, .012, 2, "brass").at(0, 0, -.03) + k.box(.19, .11, .025, .004, 1, "rubber").at(0, 0, -.07)


def _arms(m):
    z = Z0 + H * .50
    sh, el, wr = (-.36, Y0 - .02, z), (-.62, -.02, .92), (-.50, -.34, 1.17)
    a = m.part("arm_R", sh, "body")
    a.add(_sleeve(sh, el), k.limb([el, wr], .030, .9, "dark_steel", "graphite", "brass"), k.gripper(.12, 3, .015, 24, "graphite").aim((.05, -.35, 1)).at(*wr))
    stamp = _stamp().rot(x=16, y=-10).at(wr[0] + .01, wr[1] - .05, wr[2] + .15)
    a.add(stamp, k.print_text("OK", .07, "orange").rx(16).at(wr[0], wr[1] - .16, wr[2] + .11))
    sh, el, wr = (.36, Y0 - .02, z), (.60, -.10, .92), (.36, -.44, .82)
    a = m.part("arm_L", sh, "body")
    a.add(_sleeve(sh, el), k.limb([el, wr], .030, .9, "dark_steel", "graphite", "brass"))
    a.add(k.box(.10, .13, .035, .012, 2, "graphite").rz(-30).at(wr[0] - .02, wr[1] - .03, wr[2] - .02))
    a.add(k.Geo.join(k.box(.024, .10, .024, .007, 1, "rubber").rx(10).rz(-32 + i * 14).at(wr[0] - .075 + i * .036, wr[1] - .105 - (i % 2) * .008, wr[2] - .035) for i in range(3)))


def _sleeve(a, b):
    """Black oversleeve with a garter."""
    g = k.segment(a, b, .062, .052, "cloth_dark", "tube") + k.joint(.058, .11, "graphite", "brass", axis="y").at(*a)
    mid = [a[i] + (b[i] - a[i]) * .55 for i in range(3)]
    d = [b[i] - a[i] for i in range(3)]
    return g + k.cyl(.056, .025, .006, 14, "oxblood").aim(d).at(*mid)


def _stool():
    """The clock battery. He has not stood up since 1994, so the date is right."""
    g = k.cyl(.27, .085, .02, 30, "steel").at(0, Y0, Z0 - .085) + k.cyl(.215, .03, .008, 30, "steel").at(0, Y0, Z0 - .105)
    g += k.print_text("+", .16, "graphite").at(0, Y0 - .272, Z0 - .044).scale(1) + k.print_text("3 V", .055, "graphite").at(.10, Y0 - .255, Z0 - .044)
    g += k.cyl(.045, .34, .006, 14, "dark_steel").at(0, Y0, .06) + k.spring(.075, .20, 5, .012, "steel").at(0, Y0, .19)
    foot = k.box(.05, .26, .045, .012, 2, "graphite", taper=(.8, .96)).at(0, -.13, .075) + k.pad(.035, .055).at(0, -.25, 0)
    return g + k.ring(foot, 5, "z", 36).at(0, Y0, 0)


def _desk():
    """An expansion card with legs. The edge connector still fits something."""
    g = k.slab(k.rect2(1.12, .52, .02, 2), .035, .006, mat="pcb_green").face("top").at(0, DESK_Y, DESK_Z - .035)
    g += k.row(k.box(.030, .014, .038, 0, 1, "gold_pin"), 20, (.047, 0, 0)).at(0, DESK_Y - .258, DESK_Z - .017)
    panel = k.slab(k.rect2(.98, .36, .02, 2), .03, .008, mat="putty", back=True).at(0, DESK_Y - .17, DESK_Z - .22)
    panel += k.slab(k.rect2(.44, .13, .015, 2), .014, .004, mat="brass", back=False).at(-.16, DESK_Y - .20, DESK_Z - .17) + k.print_text("BIOS", .10, "graphite").at(-.16, DESK_Y - .2145, DESK_Z - .165)
    panel += k.label(.26, .19, "WINDOW 1", bar="oxblood", lines=2, seed=8).ry(4).at(.28, DESK_Y - .20, DESK_Z - .20) + k.tape_strip(.10, .03, "yellowed", 3).ry(-20).at(.20, DESK_Y - .203, DESK_Z - .10)
    g += panel
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * .50, DESK_Y + sy * .20
            g += k.box(.045, .045, DESK_Z - .06, .008, 1, "gold_pin", taper=(1.25, 1.25)).at(x, y, (DESK_Z - .06) / 2 + .02) + k.solder_blob(.055).at(x, y, 0)
    return g


def _paperwork():
    """White copy, yellow copy, blue copy, ink, bell, tea."""
    z, g = DESK_Z, k.Geo()
    for i, c in enumerate(("teal", "yellowed", "paper", "teal", "yellowed", "paper")):
        g += k.box(.27, .34, .012, 0, 1, c).rz((-7, 4, -3, 8, -5, 3)[i]).at(.30, DESK_Y - .01, z + .006 + i * .012)
    form = k.quad(.20, .035, "graphite", 0, .13) + k.Geo.join(k.quad(.20, .008, "graphite", 0, .07 - i * .035) for i in range(5)) + k.print_text("0x80", .028, "paper", lift=.002).at(0, 0, .13)
    g += form.face("top").rz(3).at(.30, DESK_Y - .01, z + .0735)
    g += k.box(.24, .17, .035, .01, 2, "graphite").at(-.30, DESK_Y - .07, z + .018) + k.box(.20, .13, .012, .004, 1, "oxblood").at(-.30, DESK_Y - .07, z + .038)
    mug = k.ringcyl(.055, .046, .11, .006, 18, "bone") + k.cyl(.046, .004, 0, 16, "sepia").at(0, 0, .085) + k.torus(.032, .009, 12, 6, "bone", 200).rz(-100).rx(90).at(.058, 0, .055)
    return g + mug.rz(-40).at(-.02, DESK_Y + .10, z)
