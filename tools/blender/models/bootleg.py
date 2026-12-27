"""Bootleg: a counterfeit console with ninety-nine games, all the same game, and far too many buttons."""
import math
import random

import kit as k

SHOT = dict(az=26, el=8)
P = k.Pose(x=4, y=-4, z=14, about=(0, 0, .55))
W, D, CZ = 1.06, .62, .92
FY = -D / 2
TILT = -5       # the front leans back


def build():
    m = k.Model("bootleg", "enemy")
    m.part("body", (0, 0, .62), pose=P).add(_shell(), _face_plate(), _buttons(), _cartridge(), _rear())
    _eyes(m)
    _flap(m)
    m.part("antenna_ear", (-.40, .16, 1.20), "body", pose=P).add(k.antenna(.40, .011, 3, "steel", "orange").rot(x=-10, y=-32).at(-.40, .16, 1.19))
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.6, 1.0)))
    m.marker("fx_hit", P((0, -.3, .95)))
    return m


def _shell():
    """Two halves from two different moulds."""
    g = k.box(W, D, .40, .065, 3, "bone", taper=(.94, .88)).at(0, 0, CZ + .09) + k.box(W * 1.04, D * 1.07, .19, .035, 2, "putty_dark").at(0, 0, CZ - .205)
    g += k.box(W * .97, D * .97, .05, 0, 1, "graphite").at(0, 0, CZ - .11)
    g += k.box(.70, .24, .05, .014, 2, "graphite").at(.03, .04, CZ + .295) + k.vents(.22, .14, 5, "bone").face("top").at(-.36, .04, CZ + .289)
    for s in (-1, 1):
        g += k.slots(.34, .14, 6, "black_glass").face("left" if s > 0 else "right").rot(y=s * -4).at(s * (W / 2 - .010), .06, CZ + .20)
    return g


def _face_plate():
    """The name was nearly right."""
    g = k.quad(W * .90, .030, "oxblood", 0, .165) + k.quad(W * .90, .012, "orange", 0, .138)
    g += k.print_text("SUPER GAEM", .043, "graphite").at(-.015, 0, .092) + k.label(.13, .05, "NEW", lines=0, ink="oxblood", seed=1).rot(y=9).at(.40, -.001, .098)
    return g.rot(x=TILT).at(0, FY + .008, CZ + .10) + k.quad(.60, .155, "black_glass").at(-.02, FY - .001, CZ - .030)


def _round_button(r, mat, h=.030):
    return k.cyl(r * 1.25, .014, .004, 16, "graphite").stand("front") + k.lathe([(r, 0), (r, h * .7), (r * .8, h), (0, h * 1.1)], 14, mat, edge=(1,), sharp=60).stand("front").at(0, -.010, 0)


def _cross(s=.12, mat="graphite"):
    return k.box(s, .026, s * .34, .006, 1, mat).at(0, -.013, 0) + k.box(s * .34, .0255, s, .006, 1, mat).at(0, -.013, 0) + k.disc(s * .10, "putty_dark", 10, .0265)


def _buttons():
    """The manual lists four."""
    rng = random.Random(12)
    mats = ("oxblood", "teal", "orange", "keycap", "keycap_dark", "brass", "lavender")
    g, f = k.Geo(), FY * 1.07 - .001
    x = -.485
    for i in range(12):  # front tray
        r = rng.choice((.022, .028, .034))
        c = mats[(i * 3) % 7]
        b = _round_button(r, c) if i % 3 else k.button(r * 2.3, r * 1.5, .016, c)
        g += b.at(x + r, f, CZ - .185 + rng.uniform(-.018, .022))
        x += r * 2 + rng.uniform(.018, .036)
    for t, x in (("STRAT", -.36), ("SELCET", .02), ("A", .24), ("ALSO A", .40)):
        g += k.print_text(t, .026, "label").at(x, f, CZ - .270)
    side = _cross(.17).rot(y=11).at(-.13, 0, .10) + _round_button(.050, "oxblood").at(.10, 0, .13) + _round_button(.042, "oxblood").at(.21, 0, .05) + _round_button(.030, "teal").at(.08, 0, .01) + k.knob(.036, .034, "graphite", "orange").at(.20, 0, -.07)
    side += k.rocker(.046, .070).at(-.02, 0, -.075) + k.button(.075, .034, .016, "brass").rot(y=-20).at(-.16, 0, -.05) + _round_button(.020, "lavender").at(.10, 0, -.085)
    g += side.face("left").rot(y=-3.5).at(W / 2 - .006, -.02, CZ + .085)
    top = _round_button(.040, "orange").at(.42, 0, .17) + _round_button(.026, "teal").at(.44, 0, .05) + k.button(.07, .03, .014, "oxblood").at(.42, 0, -.05) + _round_button(.030, "keycap").at(.29, 0, .20) + _round_button(.024, "brass").at(-.16, 0, .21) + _round_button(.034, "oxblood").at(-.29, 0, .20) + k.knob(.032, .03, "bone", "oxblood").at(-.42, 0, .19)
    return g + top.face("top").at(0, 0, CZ + .289)


def _cartridge():
    """Inserted with confidence, at the wrong angle."""
    g = k.slab(k.rect2(.62, .62, (.015, .015, .07, .07), 3), .13, .018, mat="graphite") + k.row(k.box(.030, .15, .11, .006, 1, "graphite").at(0, -.065, .315), 9, (.056, 0, 0))
    g += k.slab(k.rect2(.52, .44, .02, 2, 0, -.02), .005, .001, mat="label", back=False).at(0, -.13, 0) + k.quad(.52, .125, "oxblood", 0, .138, .0055).at(0, -.13, 0)
    g += k.print_text("99 IN 1", .098, "label").at(0, -.1355, .138)
    tile = k.quad(.110, .072, "teal") + k.quad(.110, .022, "pcb_green", 0, -.025, .0014) + k.quad(.022, .034, "oxblood", -.022, .002, .0020) + k.disc(.009, "brass", 7, .0020).at(.028, 0, .014)
    g += k.grid(tile, 4, 3, (.124, 0, 0), (0, 0, -.092)).at(0, -.1355, -.040)
    g += k.tape_strip(.20, .06, "yellowed", 4).rot(y=38).at(-.24, -.136, .26)
    return g.rot(x=-7, y=11).at(.05, .10, CZ + .53)


def _rear():
    g = k.vents(.44, .18, 6, "bone").face("back").rot(x=5).at(-.18, D / 2 - .008, CZ + .12) + k.label(.26, .17, "GENIUNE", bar="teal", lines=3, seed=9).face("back").rot(x=5).at(.27, D / 2 - .008, CZ + .12)
    return g + k.Geo.join(k.jack(.022, c).face("back").at(x, D / 2 * 1.07, CZ - .20) for x, c in ((-.30, "brass"), (-.20, "oxblood"), (-.10, "bone"))) + k.mains_inlet(.13, .10).face("back").at(.30, D / 2 * 1.07, CZ - .20)


def _eyes(m):
    """One came from an arcade, one from a lift."""
    y, z = FY + .008, CZ + .045
    at = (.245, y, z + .075)
    g = k.lathe([(.120, 0), (.120, .022), (.098, .036), (.092, .020)], 24, "steel", edge=(1, 2)).stand("front") + k.dome(.093, .034, 20, 4, "led_red", base=False).stand("front").at(0, -.018, 0)
    g += k.disc(.034, "black_glass", 14, .0545).at(-.010, 0, -.012) + k.disc(.010, "led_white", 8, .0560).at(.004, 0, .004)
    m.part("eye_L", P(at), "body").add(P(g.rot(x=TILT).at(*at)))
    at = (-.265, y, z + .065)
    g = k.slab(k.rect2(.21, .19, .02, 2), .024, .008, mat="graphite", back=False) + k.slab(k.rect2(.165, .145, .015, 2), .040, .010, mat="led_amber", back=False)
    g += k.quad(.050, .062, "black_glass", .010, -.014, .0406) + k.disc(.010, "led_white", 8, .0415).at(.024, 0, .004) + k.slab([(-.115, .034), (.115, .070), (.115, .108), (-.115, .100)], .052, .010, mat="graphite", back=False)
    m.part("eye_R", P(at), "body").add(P(g.rot(x=TILT, y=6).at(*at)))


def _flap(m):
    """Blow on the contacts. It bites."""
    hinge = (-.02, FY + .01, CZ - .105)
    g = k.slab(k.rect2(.62, .175, .02, 2, 0, .0875), .030, .008, mat="putty_dark") + k.quad(.40, .016, "graphite", 0, .115).at(0, -.030, 0) + k.print_text("DO NOT PUSH", .036, "label").at(0, -.030, .062)
    g += k.teeth(.52, 8, .060, .024, "bone", .35, 5).at(0, -.012, .172)
    j = m.part("jaw", P(hinge), "body")
    j.add(P(g.rx(56).at(*hinge)))
    tongue = k.ribbon([(.10, -.18, CZ - .075), (.12, -.36, CZ - .055), (.13, -.44, CZ - .14), (.15, -.47, CZ - .27)], .11, 7, up=(0, -.3, 1), stripe="oxblood", mat="ribbon", sub=4)
    j.add(P(tongue + k.idc(.13, .035, .045).rot(x=-6).at(.15, -.475, CZ - .315)))
    m.parts["body"].add(k.teeth(.54, 9, .050, .020, "bone", .35, 8).rx(180).at(-.02, FY - .004, CZ + .046), k.row(k.quad(.022, .06, "gold_pin", lift=.0016), 13, (.040, 0, 0)).at(-.02, FY - .001, CZ - .045))


def _pad(mat, seed):
    """Game pad worn as a glove. Eleven buttons, two of them glued on."""
    o = k.round2([(-.21, -.115), (-.09, -.055), (.09, -.055), (.21, -.115), (.235, .03), (.17, .105), (-.17, .105), (-.235, .03)], .035, 3)
    g = k.slab(o, .085, .026, mat=mat) + _cross(.098).at(-.125, -.085, .022)
    rng = random.Random(seed)
    for i in range(6):
        a = math.tau * i / 6 + rng.random()
        g += _round_button(.017, ("oxblood", "orange", "brass", "teal", "keycap", "oxblood")[i], .02).at(.125 + .043 * math.cos(a), -.085, .024 + .043 * math.sin(a))
    return g + k.quad(.040, .012, "graphite", -.024, .012).rot(y=-20).at(0, -.085, 0) + k.quad(.040, .012, "graphite", .030, .012).rot(y=-20).at(0, -.085, 0)


def _arms(m):
    """One pad to press you with, one to hit you with. The raised one stays clear of the good eye."""
    grips = (("arm_L", 1, (.90, .14, 1.04), (.92, .02, 1.36), 22, (8, 22, 30), (.02, -.10, .19), "graphite"),
             ("arm_R", -1, (-.80, .04, .78), (-.74, -.40, .82), 62, (-12, -9, -6), (0, -.19, .055), "oxblood"))
    for name, s, el, wr, lean, (rx, ry, rz), (dx, dy, dz), mat in grips:
        sh = (s * .56, .02, 1.00)
        at = (wr[0] + dx, wr[1] + dy, wr[2] + dz)
        a = m.part(name, sh, "body", pose=P)
        a.add(k.joint(.085, .10, "putty_dark", "brass").at(*sh), k.limb([sh, el, wr], .046, .92, "graphite", "dark_steel", "steel"))
        fist = k.hand(.17, "fist", "bone", "graphite")
        a.add((fist if s > 0 else fist.mirror()).rot(x=lean).at(*wr), _pad(mat, 3 + s).scale(1.12).rot(x=rx, y=ry, z=rz).at(*at))
        a.add(k.cable((at[0], at[1] + .03, at[2] + .115), (sh[0] + s * .02, sh[1] - .10, sh[2] + .04), .011, a_dir=(s * .05, .05, .22), b_dir=(s * .14, -.20, .10), mat="rubber", seg=6, n=14))


def _legs(m):
    """Uneven from the factory. Corrected with a cartridge."""
    for name, s, y in (("leg_L", 1, -.08), ("leg_R", -1, .06)):
        hip, knee, ank = (s * .27, .02, .66), (s * .31, y - .05, .42), (s * .30, y, .20 if s > 0 else .12)
        g = k.limb([hip, knee, ank], .060, .92, "graphite", "dark_steel", "orange" if s > 0 else "brass", last=True)
        if s > 0:
            cart = k.slab(k.rect2(.26, .30, .012, 2), .075, .010, mat="teal").face("top")
            g += cart.ground().rz(8).at(s * .30, y - .05, 0) + k.foot(.22, .32, .10, "putty_dark").rz(14).at(s * .30, y, .075)
        else:
            g += k.foot(.24, .34, .11, "oxblood").rz(-4).at(s * .30, y, 0)
        m.part(name, hip).add(g)
