"""Quarantine Unit: an armoured van that stood up to make an arrest. The cell is still in the front, and occupied."""
import math

from mathutils import Vector

import kit as k
from models._mj import grip

SHOT = dict(az=26, el=6)
P = k.Pose(x=4, y=-3, about=(0, 0, 1.0))
HEAD = k.Pose(x=5, y=-4, z=15, about=(0, 0, 2.05))
FY, CZ = -.50, 1.53                              # front of the cell and its middle


def build():
    m = k.Model("quarantine_unit", "elite")
    m.part("body", (0, .05, 1.0), pose=P).add(_van(), _door(), _prisoner(), _rear(), _shoulders())
    _head(m)
    _baton_arm(m)
    _custody_arm(m)
    _legs(m)
    a = m.part("antenna_1", P((-.52, .34, 2.08)), "body")
    a.add(k.antenna(.52, .012).at(*P((-.52, .34, 2.06))))
    m.marker("fx_cast", (.9, -.9, 1.3))
    m.marker("fx_hit", (0, -.6, 1.6))
    return m


def _van():
    """A holding cell with bodywork."""
    g = k.slab(k.rect2(1.52, 1.16, .08, 4), .44, .045, [k.rect2(1.04, .64, .05, 3, 0, -.03)], 3, "putty", False).at(0, FY + .44, CZ)
    g += k.box(1.46, .56, 1.12, .08, 3, "putty").at(0, .20, CZ) + k.box(1.20, .70, .16, .04, 2, "dark_steel").at(0, .04, CZ - .62)
    g += k.quad(1.06, .66, "yellowed", 0, -.03).at(0, FY + .42, CZ) + k.box(.80, .05, .030, .006, 1, "led_amber").at(0, FY + .28, CZ + .270)
    # somebody has been counting the days on the back wall
    for i in range(7):
        g += k.quad(.010, .085, "graphite", .16 + (i % 5) * .036 + (i // 5) * .23, .12, .002).at(0, FY + .42, CZ)
    g += k.quad(.20, .010, "graphite", .232, .12, .003).at(0, FY + .42, CZ)
    band = k.slab(k.rect2(1.34, .155, .025, 3), .020, .006, mat="pcb_navy", back=False) + k.print_text("QUARANTINE", .125, "label").at(0, -.020, 0)
    g += band.at(0, FY, CZ + .435) + k.hazard(1.26, .085).at(0, FY, CZ - .475) + k.screws(1.40, 1.04, .024, "steel", "hex", skip=(1,)).at(0, FY, CZ)
    side = k.slab(k.rect2(.60, .16, .02, 2), .012, .004, mat="pcb_navy", back=False).at(-.02, 0, .30) + k.print_text("RISK: POSSIBLE", .066, "label").at(-.02, -.012, .30)
    side += k.vents(.30, .22, 6, "putty").at(.16, 0, -.05) + k.label(.20, .14, "NO RIDERS", bar="orange", lines=1, seed=2).ry(4).at(-.20, 0, -.03) + k.rj45(1.1).at(-.2, 0, -.26)
    for s, x in (("left", .73), ("right", -.73)):
        g += side.face(s).at(x, .16, CZ)
    return g


def _door():
    """Barred door, hinges, and a padlock bigger than the crime."""
    y = FY - .004
    g = k.slab(k.rect2(1.12, .72, .05, 3), .040, .012, [k.rect2(1.00, .60, .03, 2)], 1, "dark_steel", False).at(0, y, CZ - .03)
    bar = k.cyl(.022, .64, .002, 9, "steel")
    for i in range(7):
        if i == 4:
            continue
        g += bar.at((i - 3) * .142, y - .012, CZ - .35)
    g += k.tube([(.142, y - .012, CZ - .35), (.148, y - .03, CZ - .16), (.215, y - .075, CZ - .02), (.150, y - .03, CZ + .13), (.142, y - .012, CZ + .29)], .022, 9, "steel", 4)
    g += k.box(1.02, .030, .045, .008, 1, "dark_steel").at(0, y - .010, CZ - .20)
    for z in (-.24, .18):
        g += k.cyl(.034, .16, .006, 12, "brass").at(-.575, y - .030, CZ + z - .08)
    lock = k.box(.20, .075, .17, .022, 2, "brass") + k.torus(.062, .017, 12, 7, "steel", 180).rx(90).at(0, 0, .085) + k.Geo.join(k.cyl(.017, .05, 0, 7, "steel").at(x, 0, .05) for x in (-.062, .062))
    lock += k.disc(.022, "black_glass", 12).at(0, -.0375, .015) + k.quad(.018, .055, "black_glass", 0, -.018).at(0, -.0375, 0)
    g += k.box(.15, .035, .10, .01, 2, "dark_steel").at(.545, y - .030, CZ + .02)
    return g + lock.ry(-7).at(.56, y - .085, CZ - .085)


def _prisoner():
    """One card from your hand. It did not do anything."""
    face = k.slab(k.rect2(.34, .47, .03, 3), .016, .005, mat="card_stock") + k.slab(k.rect2(.29, .24, .015, 2, 0, .08), .003, 0, mat="teal", back=False).at(0, -.016, 0)
    face += k.quad(.29, .13, "paper", 0, -.135, .018) + k.Geo.join(k.disc(.021, "black_glass", 10, .021).at(x, 0, .115) for x in (-.06, .06))
    mouth = k.tube([(-.055, 0, .010), (0, 0, .040), (.055, 0, .010)], .008, 5, "black_glass", 3).at(0, -.022, 0)
    brow = k.quad(.06, .012, "black_glass", 0, 0, .021)
    face += mouth + brow.ry(-24).at(-.062, 0, .165) + brow.ry(24).at(.062, 0, .165)
    g = face.rot(x=-3, y=4).at(-.20, FY + .13, CZ - .085)
    other = k.slab(k.rect2(.34, .47, .03, 3), .016, .005, mat="card_stock") + k.quad(.29, .24, "orange", 0, .08, .018) + k.quad(.29, .13, "paper", 0, -.135, .018)
    g += other.rot(x=-14, y=-16).at(.27, FY + .30, CZ - .12)
    for x in (-.355, -.075):  # hands on the bars
        g += k.Geo.join(k.capsule(.016, .062, 8, 3, "graphite").stand("left").at(x - .016, FY - .040, CZ - .10 + i * .034) for i in range(3))
    note = k.label(.20, .13, "HELP", lines=0, seed=1)
    return g + note.rot(x=8, y=-9).at(-.31, FY - .045, CZ - .315)


def _rear():
    """Spare wheel, tail lamps and an exhaust with a cough."""
    y = .48
    g = k.wheel(.27, .15, "rubber", "steel", 5).rz(90).at(.10, y + .07, CZ + .10) + k.label(.30, .12, "LKG 411", lines=0, bar=None).face("back").at(.10, y, CZ - .36)
    for x in (-.60, .60):
        g += (k.led(.05, "led_red") + k.led(.035, "led_amber").at(0, 0, -.12)).face("back").at(x, y, CZ - .28)
    pipe = k.tube([(-.50, y - .02, CZ - .45), (-.50, y + .11, CZ - .40), (-.50, y + .13, CZ), (-.50, y + .13, CZ + .52), (-.50, y + .20, CZ + .62)], .045, 9, "dark_steel", 3)
    return g + pipe + k.cyl(.075, .40, .02, 12, "rust").at(-.50, y + .13, CZ - .10)


def _shoulders():
    """Front wheels, now worn as epaulettes."""
    g = k.Geo()
    for s in (-1, 1):
        at = (s * .93, .04, 1.98)
        g += k.wheel(.27, .20, "rubber", "steel", 6).at(*at)
        path = [(0, .345 * math.cos(math.radians(a)), .345 * math.sin(math.radians(a))) for a in range(-8, 196, 17)]
        arch = k.sweep(k.rect2(.27, .040, .012, 1), path, "putty", sharp=40)
        g += arch.at(*at) + k.bolt(.045, .03, "brass").face("left" if s > 0 else "right").at(at[0] + s * .115, at[1], at[2])
    return g


def _head(m):
    """The cab: windscreen for a visor, grille for a mouth, opinions for a brain."""
    h = m.part("head", (0, .02, 2.05), "body", pose=HEAD)
    cab = k.hull([(-.43, -.40, 2.07), (.43, -.40, 2.07), (-.43, .26, 2.07), (.43, .26, 2.07), (-.42, -.44, 2.25), (.42, -.44, 2.25), (-.42, .26, 2.25), (.42, .26, 2.25),
                  (-.34, -.27, 2.53), (.34, -.27, 2.53), (-.34, .20, 2.53), (.34, .20, 2.53)], .035, 3, "putty")
    h.add(cab, k.cyl(.26, .10, .02, 20, "dark_steel").at(0, .02, 1.99))
    # visor lies on the slope between bonnet and roof
    tilt = -31
    visor = k.slab(k.round2([(-.36, -.135), (.36, -.135), (.30, .135), (-.30, .135)], .03, 3), .030, .010, mat="graphite", back=False)
    visor += k.slab(k.round2([(-.325, -.105), (.325, -.105), (.275, .105), (-.275, .105)], .02, 2), .036, .004, mat="black_glass", back=False)
    wiper = k.tube([(-.02, 0, -.12), (.13, 0, -.02), (.20, 0, .075)], .007, 4, "steel", 0).at(0, -.044, 0)
    h.add((visor + wiper).rx(tilt).at(0, -.345, 2.388))
    e = m.part("eye_pair", (0, -.10, 2.39), "head", pose=HEAD)
    eye = k.slab([(.055, -.030), (.225, -.030), (.235, .062), (.055, .012)], .010, .003, mat="led_red", back=False)
    e.add(eye.both().at(0, -.0365, -.010).rx(tilt).at(0, -.345, 2.388))
    grille = k.vents(.36, .105, 4, "dark_steel") + k.box(.92, .10, .085, .022, 2, "dark_steel").at(0, -.03, -.115)
    grille += k.slab(k.rect2(.24, .075, .01, 1), .010, .002, mat="label", back=False).at(.02, -.080, -.115) + k.print_text("LKG 411", .052, "graphite").at(.02, -.0905, -.115)
    lamp = k.lens(.062, .035, "steel", "glass", pupil=None) + k.dome(.045, .016, 14, 3, "led_white", False).stand("front").at(0, -.018, 0)
    h.add(grille.at(0, -.432, 2.165), lamp.at(.315, -.430, 2.168).both())
    b = m.part("lamp_bar", (0, -.02, 2.545), "head", pose=HEAD)
    bar = k.box(.70, .19, .045, .014, 2, "graphite") + k.box(.10, .15, .075, .014, 2, "steel").at(0, 0, .055)
    for x, c in ((-.20, "led_red"), (.20, "teal")):
        bar += k.box(.27, .155, .095, .035, 3, c, taper=(.88, .74)).at(x, 0, .066)
    b.add(bar.at(0, -.02, 2.565))


def _forearm(el, wr, mat="putty"):
    """Riot guard over a graphite bone."""
    g = k.joint(.105, .20, "graphite", "brass", axis="y").at(*el) + k.segment(el, wr, .100, .085, mat, "box")
    return g


def _baton_arm(m):
    """The baton is for the paperwork."""
    sh, el, wr = P((-.97, .04, 1.90)), (-1.24, -.06, 1.52), (-1.17, -.40, 1.72)
    a = m.part("arm_R", sh, "body")
    a.add(k.segment(sh, el, .080, .075, "graphite", "box"), _forearm(el, wr))
    axis = Vector((-.14, -.30, 1)).normalized()
    bar = k.cyl(.043, 1.08, .012, 14, "graphite").at(0, 0, -.22) + k.Geo.join(k.cyl(.046, .055, .003, 14, "orange").at(0, 0, z) for z in (.30, .44, .58)) + k.cyl(.052, .05, .012, 14, "steel").at(0, 0, .83)
    bar += k.cyl(.050, .04, .008, 14, "steel").at(0, 0, -.24)
    a.add((bar + grip(.043, .25, "rubber", "graphite", -1)).aim(axis, 180).at(wr[0] + .01, wr[1] - .12, wr[2] + .05))


def _custody_arm(m):
    """This one stays with me."""
    sh, el, wr = P((.97, .04, 1.90)), (1.24, .10, 1.44), (1.06, -.34, 1.20)
    a = m.part("arm_L", sh, "body")
    a.add(k.segment(sh, el, .080, .075, "graphite", "box"), _forearm(el, wr))
    claw = k.cyl(.10, .10, .02, 16, "graphite").at(0, 0, -.02)
    for ang in (0, 120, 240):
        f = k.box(.075, .060, .22, .018, 2, "orange", taper=(.85, .8)).rx(34).at(0, -.13, .14) + k.box(.062, .046, .20, .016, 2, "rubber", taper=(.7, .7)).rx(-22).at(0, -.155, .31)
        claw += f.rz(ang)
    a.add(claw.aim((-.10, -.95, -.05), 60).at(*wr))
    card = k.slab(k.rect2(.36, .50, .03, 3), .018, .005, mat="card_stock") + k.slab(k.rect2(.31, .25, .015, 2, 0, .085), .003, 0, mat="oxblood", back=False).at(0, -.018, 0) + k.quad(.31, .14, "paper", 0, -.145, .020)
    bolt = [(.018, .105), (-.062, -.010), (-.008, -.010), (-.026, -.100), (.062, .022), (.008, .022), (.042, .105)]
    card += k.slab(bolt, .024, 0, mat="orange", back=False).at(0, 0, .085) + k.Geo.join(k.quad(.22, .010, "graphite", 0, -.115 - i * .032, .022) for i in range(3))
    a.add(card.rot(x=-6, y=9, z=16).at(wr[0] - .02, wr[1] - .40, wr[2] + .03))


def _legs(m):
    """Rear axle. Both feet have right of way."""
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip = (s * .37, .04, .94)
        x = s * .40
        g = k.joint(.15, .40, "dark_steel", "brass").at(*hip) + k.box(.33, .38, .34, .04, 2, "graphite").at(x, .03, .76)
        g += k.joint(.125, .40, "copper", "steel").at(x, -.01, .585) + k.box(.36, .40, .36, .045, 2, "putty", taper=(.88, .88)).at(x, .01, .37)
        g += k.slab(k.rect2(.27, .10, .015, 2), .014, .004, mat="pcb_navy", back=False).at(x, -.185, .43) + k.print_text("0" + ("1" if s > 0 else "2"), .075, "label").at(x, -.200, .43)
        g += k.wheel(.185, .11, "rubber", "steel", 5).at(x + s * .245, .06, .36)
        g += k.box(.42, .66, .15, .045, 2, "dark_steel", taper=(.86, .80), shift=(0, .05)).at(x, -.09, .115) + k.box(.44, .69, .05, .014, 1, "rubber").at(x, -.09, .025)
        g += k.box(.36, .15, .10, .035, 2, "steel").at(x, -.375, .10)
        m.part(name, hip).add(g)
