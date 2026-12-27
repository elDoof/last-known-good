"""Compactor: a hydraulic press on tracks. The plate is the upper jaw, the headlights are the eyes, you are an item."""
import kit as k
from models._mj import case, cube, monitor, tangle

SHOT = dict(az=26, el=7)
P = k.Pose(x=3, y=0, about=(0, .2, .5))
FY = -.44


def build():
    m = k.Model("compactor", "elite")
    m.part("body", (0, .10, .55), pose=P).add(_frame(), _crosshead(), _bed(), _meal(), _deck())
    _eyes(m)
    _plate(m)
    _beacon(m)
    _arms(m)
    _tracks(m)
    m.marker("fx_cast", (0, -.8, 1.3))
    m.marker("fx_hit", (0, -.6, 1.9))
    return m


def _frame():
    """Two columns and a back wall. Everything here is thicker than it needs to be."""
    g = k.box(1.24, .10, 1.36, .02, 2, "dark_steel").at(0, .34, 1.30) + k.box(1.12, .02, 1.30, 0, 1, "black_glass").at(0, .285, 1.30)
    for s in (-1, 1):
        x = s * .70
        g += k.box(.26, .62, 1.40, .035, 2, "yellowed").at(x, .06, 1.29) + k.box(.31, .20, 1.34, .02, 1, "graphite").at(x, .14, 1.28)
        g += k.hazard(.20, .50).at(x, -.252, .92) + k.Geo.join(k.bolt(.026, .02).at(x + dx, -.252, z) for dx in (-.08, .08) for z in (1.78,))
        g += k.poly([(-.05, -.09), (.03, -.12), (.06, .01), (.02, .10), (-.04, .06)], "rust", .003).at(x + s * .03, -.252, 1.52)
        side = "left" if s > 0 else "right"
        g += k.tube([(0, 0, -.40), (0, -.07, -.32), (0, -.07, .24), (0, 0, .34)], .026, 7, "copper", 2).face(side).at(x + s * .155, .26, 1.30)
        if s < 0:
            continue
        g += k.label(.30, .22, "KEEP CLEAR", bar="orange", lines=2, seed=3 + s).ry(3).face(side).at(x + s * .131, -.10, 1.44)
    return g


def _crosshead():
    """Forehead, pump, and the two rams that do the thinking."""
    z = 2.17
    g = k.box(1.70, .82, .46, .06, 3, "yellowed", taper=(.96, .92)).at(0, .02, z) + k.box(1.62, .74, .07, .02, 2, "graphite").at(0, .02, z - .25)
    g += k.hazard(1.46, .095).at(0, FY + .030, z + .150) + k.screws(1.56, .34, .026, "steel", "hex", skip=(3,)).at(0, FY + .040, z - .01)
    g += k.gauge(.115, title="TONNES", needle=.86).at(0, FY + .040, z - .055)
    g += k.print_text("CP-28", .070, "graphite").at(.655, FY + .037, z + .055)
    for x in (-.40, .40):
        g += k.lathe([(.165, 0), (.165, .045), (.150, .055), (.150, .23), (.165, .24), (.165, .285), (0, .285)], 18, "graphite", edge=(1, 5), sharp=40).at(x, .06, z + .21) + k.cyl(.168, .030, .008, 18, "steel").at(x, .06, z + .455) + k.cyl(.05, .07, .01, 8, "brass").at(x, .06, z + .48)
    ribs = [(r, i * .034 + d) for i in range(10) for r, d in (((.135, 0), (.135, .015)) if i % 2 else ((.112, 0), (.112, .020)))]
    g += k.lathe([(0, 0)] + ribs + [(0, .34)], 16, "teal", sharp=40).stand("left").at(-.17, .16, z + .33)
    for x, c in ((-.40, "graphite"), (.40, "oxblood")):
        s = 1 if x > 0 else -1
        g += k.tube([(x, .06, z + .53), (x + s * .06, .16, z + .58), (x + s * .22, .30, z + .42), (x + s * .24, .40, z + .05), (x + s * .16, .42, z - .40)], .030, 8, c, 4)
    return g + k.vents(.60, .22, 5, "yellowed").face("back").at(0, .43, z) + k.label(.34, .22, "CUBES ONLY", bar="teal", lines=2, seed=9).face("back").at(.52, .43, z)


def _eyes(m):
    """Headlights with stone guards. One has seen a stone."""
    z = 2.145
    for name, s, r in (("eye_L", 1, .150), ("eye_R", -1, .150)):
        at = (s * .385, FY + .02, z)
        e = m.part(name, at, "body", pose=P)
        lamp = k.lathe([(r * 1.15, 0), (r * 1.18, .05), (r * 1.10, .085), (r, .09), (r * .95, .05)], 20, "steel", edge=(1, 2), sharp=45).stand("front")
        lamp += k.dome(r * .97, .045, 22, 4, "led_amber", False).stand("front").at(0, -.045, 0)
        guard = k.Geo.join(k.box(r * 2.1, .012, .016, 0, 1, "dark_steel").at(0, -.105, dz) for dz in (-.06, .02)) + k.box(.016, .012, r * 2.0, 0, 1, "dark_steel").at(0, -.105, 0)
        lid = k.slab([(-r * 1.25, r * .30), (r * 1.25, r * .30), (r * 1.10, r * 1.18), (-r * 1.10, r * 1.18)], .125, .02, mat="graphite").ry(-s * 17)
        g = lamp + guard + lid
        if s < 0:
            g += k.tape_strip(.20, .045, "cloth_dark", 3).ry(38).at(.03, -.114, -.03)
        e.add(g.at(*at))


def _plate(m):
    """Upper jaw. Hinged at the back, comes down at the front, reduces."""
    hinge = (0, .26, 1.66)
    j = m.part("jaw", hinge, "body", pose=P)
    g = k.box(1.08, .74, .20, .03, 2, "graphite").at(0, -.09, 1.62) + k.box(1.10, .10, .17, .025, 2, "yellowed").at(0, FY - .02, 1.63) + k.hazard(1.02, .10).at(0, FY - .070, 1.635)
    g += k.teeth(1.02, 7, .155, .085, "steel", .22, 4).rx(180).at(0, FY + .005, 1.535) + k.teeth(.98, 6, .11, .085, "steel", .30, 6).rx(180).at(0, FY + .22, 1.535)
    for x in (-.40, .40):
        g += k.cyl(.078, .34, .004, 16, "steel").at(x, .06, 1.68) + k.cyl(.13, .05, .012, 18, "dark_steel").at(x, .06, 1.70)
    g += k.spring(.055, .24, 5, .012, "dark_steel").at(0, .06, 1.70)
    j.add(g)


def _bed():
    """Lower jaw. It has never once been wiped down."""
    g = k.box(1.62, 1.00, .20, .035, 2, "yellowed").at(0, -.02, .61) + k.box(1.10, .70, .06, .01, 1, "dark_steel").at(0, -.08, .73)
    g += k.teeth(1.02, 7, .13, .085, "steel", .25, 9).at(0, FY - .010, .735) + k.hazard(1.40, .10).at(0, -.522, .61)
    drip = k.lathe([(0, -.16), (.020, -.145), (.028, -.11), (.012, -.05), (.024, 0)], 9, "toner", sharp=80)
    return g + drip.at(-.30, -.525, .56) + drip.scale(.8).at(-.24, -.525, .565) + k.lumpy(k.cyl(.15, .02, .006, 16, "toner"), .03, 8, 3).scale(1.4, .8, .8).at(-.24, -.36, .76)


def _meal():
    """Lunch: one tower, one monitor, somebody's mouse."""
    tower = k.lumpy(case(.40, .56, .62, "putty", 2, 4, None), .055, 5.5, 3).scale(1.05, 1, .66)
    g = tower.rot(z=26, x=3).at(-.22, -.02, .76)
    g += k.lumpy(monitor(.50, "putty_dark"), .045, 6, 8).scale(1, 1, .78).rot(x=-16, y=-13, z=-18).at(.26, -.24, .95)
    g += tangle(.24, 2, .016, 5, seg=4).at(.05, -.18, .77)
    g += k.cable((.40, -.30, .86), (.50, -.60, .45), .012, a_dir=(.03, -.22, .04), b_dir=(0, -.02, .22), mat="graphite", seg=6)
    return g + k.mouse_body(.19, "putty").rot(x=88, z=12).at(.50, -.60, .37)


def _deck():
    """Finished work, stacked at the back."""
    g = k.box(1.10, .46, .07, .015, 1, "graphite").at(0, .62, .56)
    g += cube(.36, 11, 4).rz(9).at(-.24, .64, .78) + cube(.30, 12, 4).rz(-14).at(.22, .62, .75) + cube(.26, 13, 4).rz(30).at(-.10, .63, 1.10)
    stack = k.tube([(.52, .44, .62), (.52, .50, .9), (.52, .50, 1.9), (.52, .56, 2.10)], .048, 9, "rust", 3)
    return g + stack + k.cyl(.080, .42, .02, 12, "dark_steel").at(.52, .50, 1.05)


def _beacon(m):
    at = (-.70, .06, 2.40)
    m.parts["body"].add((k.cyl(.075, .035, .008, 16, "steel") + k.cyl(.062, .03, .003, 14, "graphite").at(0, 0, .03)).at(*at))
    prof = [(.055, 0), (.057, .075), (.042, .105), (0, .112)]
    lamp = k.lathe(prof, 10, "led_amber", arc=180, sharp=80).rz(150) + k.lathe(prof, 10, "orange", arc=180, sharp=80).rz(-30)
    top = (at[0], at[1], at[2] + .058)
    m.part("orbit_beacon", top, "body", pose=P).add(lamp.at(*top))


def _grapple(l, open_deg):
    """Orange-peel grab growing up from z=0."""
    g = k.cyl(l * .26, l * .30, l * .05, 16, "orange") + k.cyl(l * .16, l * .14, l * .03, 12, "dark_steel").at(0, 0, l * .28)
    tine = k.claw(l * 1.05, l * .16, 88, "dark_steel", 6, .62).rz(180).rx(open_deg).at(0, -l * .20, l * .24) + k.box(l * .17, l * .15, l * .15, l * .03, 1, "graphite").at(0, -l * .22, l * .24)
    return g + k.ring(tine, 3, "z", 60)


def _boom(sh, el, wr):
    """Box-section boom with an exposed ram along the forearm."""
    g = k.joint(.13, .20, "graphite", "brass").at(*sh) + k.segment(sh, el, .095, .080, "yellowed", "box") + k.joint(.105, .23, "graphite", "brass").at(*el)
    g += k.segment(el, wr, .075, .060, "yellowed", "box")
    a = [sh[i] * .45 + el[i] * .55 for i in range(3)]
    b = [el[i] * .25 + wr[i] * .75 for i in range(3)]
    lift = .15
    return g + k.segment((a[0], a[1] - .02, a[2] + lift), (b[0], b[1] + .02, b[2] + lift * .8), .038, .034, "graphite", "piston")


def _arms(m):
    sh, el, wr = P((-.93, .06, 1.80)), (-1.26, -.04, 1.92), (-1.24, -.46, 2.12)
    a = m.part("arm_R", sh, "body")
    a.add(_boom(sh, el, wr), _grapple(.44, 58).aim((-.05, -.42, .80), 10).at(wr[0], wr[1] - .02, wr[2]))
    sh, el, wr = P((.93, .06, 1.80)), (1.24, .04, 1.42), (1.08, -.46, 1.34)
    a = m.part("arm_L", sh, "body")
    a.add(_boom(sh, el, wr), _grapple(.42, 34).aim((-.02, -.30, -1), 10).at(wr[0], wr[1] - .02, wr[2] - .02))
    a.add(cube(.33, 21).rot(x=8, z=24).at(wr[0] - .01, wr[1] - .12, wr[2] - .40))


def _tracks(m):
    m.parts["body"].add(k.box(.94, 1.10, .26, .03, 2, "graphite").at(0, .10, .40))
    for name, s in (("leg_track_L", 1), ("leg_track_R", -1)):
        g = k.tread(1.55, .215, .32, 22).at(s * .66, .08, 0)
        g += k.box(.36, 1.24, .05, .012, 1, "yellowed").at(s * .66, .08, .475)
        g += k.box(.04, 1.0, .10, .01, 1, "dark_steel").at(s * .835, .08, .215)
        m.part(name, (s * .66, .08, .215)).add(g)
