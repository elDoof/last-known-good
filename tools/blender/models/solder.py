"""SOLDER, the Engineer: a workbench that got up and left. Two hands hold the job, two hands do it."""
import math

import kit as k

SHOT = dict(az=30, el=9)
BZ = .86                                   # top of the worktop
W, D = 1.02, .56
LEAN = k.Pose(x=3, y=-3, about=(0, 0, .5))
HEAD = (.02, -.22, 1.53)


def build():
    m = k.Model("solder", "character")
    body = m.part("body", (0, 0, .5), pose=LEAN)
    body.add(_bench(), _drawers(), _worktop(), _pegboard())
    _head(m)
    _low_arms(m)
    _high_arms(m)
    _tripod(m)
    spool = m.part("reel_solder", (-.33, .10, BZ + .105), "body", rot=(0, 0, 90), pose=LEAN)
    spool.add_local(_solder_reel())
    m.marker("fx_cast", LEAN((-.72, -.30, 1.62)))
    m.marker("fx_hit", LEAN((0, -D / 2, .75)))
    return m


def _bench():
    """Laminate top, steel nosing, anti-static mat."""
    g = k.box(W, D, .055, .012, 2, "card_stock").at(0, 0, BZ - .028)
    g += k.box(W * 1.01, .03, .06, .008, 1, "brass").at(0, -D / 2, BZ - .028) + k.box(W * 1.01, .03, .06, .008, 1, "brass").at(0, D / 2, BZ - .028)
    mat = k.slab(k.rect2(.60, .36, .02, 2), .006, .002, mat="teal").face("top").at(.06, -.06, BZ)
    lines = k.Geo.join(k.quad(.002, .33, "putty", -.24 + i * .08, 0).face("top").at(.06, -.06, BZ + .006) for i in range(7))
    return g + mat + lines


def _drawers():
    """Small-parts cabinet slung under the top: this is the torso."""
    w, d, h, zc = .66, .42, .34, .64
    g = k.box(w, d, h, .016, 2, "putty").at(0, 0, zc) + k.box(w * .8, d * .8, .05, .01, 1, "dark_steel").at(0, 0, zc - h / 2 - .015)
    fronts = {(1, 0): .13, (2, 2): .05}
    tones = ("putty_dark", "brass", "putty_dark", "putty_dark", "putty_dark", "oxblood", "putty_dark", "putty_dark", "putty_dark")
    for c in range(3):
        for r in range(3):
            x, z, out = (c - 1) * .205, zc + (1 - r) * .102, fronts.get((c, r), 0)
            y = -d / 2 - out
            if out:
                g += k.box(.17, out, .07, .004, 1, "putty_dark").at(x, y + out / 2, z - .008) + k.quad(.15, out * .9, "graphite").face("top").at(x, y + out / 2, z + .027)
                g += k.Geo.join(k.cyl(.011, .03, .002, 6, m).at(x - .05 + i * .033, y + out * .5 + .02 * (i % 2), z + .02) for i, m in enumerate(("brass", "steel", "brass", "steel")))
            g += k.slab(k.rect2(.19, .088, .008, 2), .016, .005, mat=tones[c * 3 + r], back=False).at(x, y, z)
            g += k.quad(.075, .026, "label", x, z + .016, .0172).at(0, y, 0) + k.box(.05, .02, .012, .004, 1, "steel").at(x, y - .024, z - .02)
    rear = k.slab(k.rect2(.56, .25, .012, 2), .010, .003, mat="putty_dark", back=False) + k.slots(.22, .11, 9).at(-.13, -.010, .02) + k.mains_inlet(.10, .085).at(.16, -.010, .03)
    rear += k.screws(.51, .20, .010, "steel", skip=(2,)).at(0, -.010, 0) + k.label(.13, .05, "240 V", ink="oxblood", lines=0).at(.16, -.010, -.065)
    g += rear.face("back").at(0, d / 2, .645)
    side = k.label(.17, .11, "MIND THE IRON", bar="orange", lines=2).at(0, 0, .69) + k.slots(.2, .05, 8).at(0, 0, .56)
    return g + side.face("left").at(w / 2, .02, 0) + side.face("right").at(-w / 2, .02, 0)


def _worktop():
    """Vise, mug of drivers, a tin of flux."""
    vise = k.box(.13, .10, .05, .01, 2, "teal").at(0, 0, .025) + k.box(.12, .035, .10, .008, 2, "teal").at(0, .03, .09) + k.box(.12, .03, .085, .008, 2, "teal").at(0, -.055, .085)
    vise += k.box(.10, .008, .04, .002, 1, "steel").at(0, .008, .115) + k.box(.10, .008, .04, .002, 1, "steel").at(0, -.037, .115)
    vise += k.cyl(.011, .16, .002, 10, "steel").stand("front").at(0, .0, .065) + k.cyl(.006, .13, .002, 8, "steel").stand("left").at(-.065, -.155, .065)
    vise += k.pcb(.09, .10, .008, seed=3, traces=5, parts=2, holes=False).at(0, -.012, .16)
    g = vise.rot(z=20).at(.40, -.14, BZ)
    mug = k.ringcyl(.052, .044, .11, .006, 14, "putty") + k.disc(.046, "graphite", 12).face("top").at(0, 0, .085) + k.torus(.03, .008, 8, 5, "putty", 190).rot(x=90).rot(y=90).at(.05, 0, .055)
    for i, (mat, a) in enumerate((("oxblood", 16), ("yellowed", -12), ("teal", 4))):
        drv = k.cyl(.007, .10, .001, 8, "steel") + k.lathe([(.012, .10), (.017, .12), (.015, .17), (.017, .20), (.010, .215), (0, .215)], 10, mat)
        mug += drv.rot(y=a, x=-6 + 8 * i).at(-.016 + .016 * i, .01 * i, .05)
    g += mug.at(.42, .14, BZ)
    return g + k.cyl(.038, .024, .004, 18, "brass").at(-.40, -.17, BZ) + k.disc(.028, "putty", 12).face("top").at(-.40, -.17, BZ + .024)


def _pegboard():
    """A backpack of tools, hung on the outside where a second pair of hands can reach."""
    y, zc, w, h = D / 2 - .03, 1.09, .84, .42
    holes = [k.circle2(.0095, 6, -.35 + i * .10, -.15 + j * .10) for i in range(8) for j in range(4)]
    g = k.slab(k.rect2(w, h, .02, 2), .02, .004, mat="yellowed").at(0, y + .02, zc)
    dots = k.Geo.join(k.poly(o, "graphite") for o in holes)
    g += dots.at(0, y, zc) + dots.face("back").at(0, y + .02, zc)
    for s in (1, -1):
        g += k.box(.035, .035, .52, .006, 1, "steel").at(s * (w / 2 + .012), y + .01, 1.06)
    back = _wire_coil(.105, "copper").at(-.27, 0, .03) + _wire_coil(.075, "orange").at(-.10, 0, .09) + _hammer().at(.20, -.018, -.03) + _snips().at(.33, -.02, .02)
    back += k.label(.17, .10, "OUT", ink="oxblood", bar="teal", lines=1).ry(-5).at(-.05, 0, -.11)
    return g + back.face("back").at(0, y + .02, zc)


def _wire_coil(r, mat):
    rings = k.Geo.join(k.torus(r * (1 - .05 * (i % 2)), .014, 15, 4, mat).rot(x=90 + 4 * (i - 1), z=5 * (i - 1)).at(0, -.02 - i * .018, 0) for i in range(3))
    tie = k.box(.03, .07, .045, .006, 1, "graphite").at(0, -.038, r)
    return rings + tie + k.cyl(.007, .08, .002, 6, "steel").stand("front").at(0, 0, r * .84)


def _hammer():
    g = k.cyl(.013, .27, .004, 8, "card_stock").at(0, 0, -.18) + k.cyl(.017, .10, .006, 10, "oxblood").at(0, 0, -.19)
    head = k.box(.10, .04, .042, .006, 2, "dark_steel") + k.cyl(.025, .03, .004, 12, "dark_steel").stand("left").at(.045, 0, 0) + k.box(.05, .03, .02, .004, 1, "dark_steel", taper=(.4, 1)).rot(y=-90).at(-.066, 0, 0)
    return g + head.at(0, 0, .095)


def _snips():
    half = k.slab([(.004, .02), (.02, .03), (.012, .09), (0, .10)], .014, .003, mat="steel", seg=1) + k.tube([(0, -.005, .02), (-.022, -.005, -.03), (-.02, -.005, -.10)], .010, 7, "teal", 3)
    return half.both() + k.cyl(.011, .02, .003, 8, "steel").stand("front").at(0, .002, .025)


def _solder_reel():
    g = k.cyl(.052, .09, .002, 18, "steel").stand("front").at(0, .045, 0)
    fl = k.slab(k.circle2(.085, 18), .010, .003, [k.circle2(.022, 8)], 1, "brass")
    g += fl.at(0, .055, 0) + fl.at(0, -.045, 0)
    return g + k.ring(k.disc(.011, "graphite", 7).at(0, -.0555, .055), 4, "y") + k.ring(k.disc(.011, "graphite", 7).face("back").at(0, .0555, .055), 4, "y")


def _head(m):
    """Inspection lamp: one eye, one shade, a moustache that is really a wire brush."""
    neck = (.02, .20, 1.24)
    head = m.part("head", neck, "body", pose=LEAN)
    head.add(k.cyl(.05, .06, .01, 16, "graphite").at(neck[0], neck[1] - .02, 1.27), k.joint(.05, .11, "graphite", "brass").at(.02, .18, 1.35))
    for dx in (.03, -.03):
        head.add(k.segment((.02 + dx, .18, 1.35), (.02 + dx, .03, 1.56), .014, .014, "steel", "tube"))
    head.add(k.spring(.017, .18, 7, .004, "steel", 7).aim((0, -.58, .81)).at(.02, .165, 1.385), k.joint(.045, .11, "graphite", "brass").at(.02, .03, 1.56))
    t = lambda q: q.rot(x=9, y=6).at(*HEAD)  # noqa: E731
    shade = k.lathe([(.07, .21), (.105, .205), (.13, .17), (.17, .10), (.245, -.02), (.255, -.03), (.245, -.035), (.16, .08), (0, .09)][::-1], 24,
                    ["bone", "bone", "brass", "brass", "brass", "brass", "brass", "brass"], edge=(3, 6), sharp=45)
    g = shade.stand("back")
    g += k.lathe([(.06, 0), (.075, .03), (.06, .08), (.03, .10), (0, .10)], 16, "graphite").stand("back").at(0, .20, 0)
    head.add(t(g))
    for s in (1, -1):
        brow = k.slab([(-.075, -.012), (.075, -.018), (.08, .022), (-.07, .034)], .03, .008, mat="graphite")
        head.add(t(brow.ry(-9).mirror().at(-.085, -.02, .165) if s < 0 else brow.ry(-9).at(.085, -.02, .165)))
    tache = [(0, .035), (.05, .05), (.12, .03), (.185, -.045), (.13, -.035), (.075, -.05), (0, -.028)]
    m1 = k.slab([(x, z) for x, z in tache], .05, .012, mat="card_stock", seg=2)
    bristle = k.Geo.join(k.box(.012, .035, .05, 0, 1, "sepia").ry(-10 - 4 * i).at(.022 + i * .021, -.028, -.045 - .001 * i) for i in range(7))
    head.add(t((m1 + bristle).both().at(0, -.015, -.165)))
    eye = m.part("eye_lamp", LEAN(HEAD), "head")
    ring = k.ringcyl(.185, .150, .02, .005, 28, "led_white", True).stand("front").at(0, -.02, 0)
    eye.add(LEAN(t(k.lens(.125, .075, "graphite", "black_glass", "brass", "led_amber").at(0, .02, 0) + ring)))


def _arm(m, name, pts, r, hand, mats=("graphite", "brass")):
    p = m.part(name, pts[0], "body", pose=LEAN)
    p.add(k.sphere(r * 1.45, 12, 6, mats[1]).at(*pts[0]), k.limb(pts, r, .86, mats[0], "graphite", "brass", ("tube", "piston")), *hand)
    return p


def _low_arms(m):
    """The pair that holds the job."""
    pts = [(.35, -.12, .70), (.62, -.26, .60), (.40, -.56, .72)]
    board = k.pcb(.26, .20, .012, seed=8, traces=6, parts=0) + k.box(.085, .024, .085, .005, 1, "graphite").at(-.03, -.022, .02) + k.row(k.box(.016, .02, .03, .003, 1, "graphite"), 3, (.03, 0, 0)).at(.075, -.02, -.05)
    _arm(m, "arm_L", pts, .036, [k.hand(.12, "grip", "brass").rot(z=20).aim((-.3, -.25, 1)).at(*pts[2]), board.rot(x=-48, z=8).at(.22, -.68, .86)])
    pts = [(-.35, -.12, .70), (-.60, -.30, .58), (-.30, -.54, .74)]
    drv = k.cyl(.009, .16, .001, 8, "steel").at(0, 0, .09) + k.lathe([(0, -.05), (.018, -.045), (.022, 0), (.018, .06), (.022, .085), (.010, .095), (0, .095)], 12, "oxblood")
    _arm(m, "arm_R", pts, .036, [k.hand(.12, "fist", "brass").mirror().rot(z=-60).aim((.6, -.3, .55)).at(*pts[2]), drv.aim((.75, -.30, .28)).at(-.24, -.63, .80)])


def _high_arms(m):
    """The pair that does it."""
    pts = [(-.44, .20, 1.24), (-.74, .10, 1.24), (-.74, -.16, 1.44)]
    iron = k.lathe([(0, -.10), (.020, -.095), (.024, -.02), (.020, .05), (.030, .065), (.030, .075), (.018, .08)], 10, "orange") + k.cyl(.016, .12, .002, 12, "steel").at(0, 0, .078)
    iron += k.cyl(.009, .05, .002, 8, "steel").at(0, 0, .196) + k.cyl(.0085, .035, .001, 10, "led_red", .002).at(0, 0, .245)
    p = _arm(m, "arm_R2", pts, .034, [k.hand(.12, "fist", "brass").mirror().aim((.1, -.2, 1)).at(*pts[2]), iron.aim((.45, -.35, .9)).at(-.735, -.235, 1.555)])
    p.add(k.cable((-.765, -.20, 1.47), (-.42, .27, 1.02), .010, a_dir=(-.10, .10, -.42), b_dir=(-.32, .12, -.05), mat="graphite", n=14))
    pts = [(.44, .20, 1.24), (.76, .16, 1.20), (.72, -.08, 1.46)]
    jaw = [(-.026, 0), (.026, 0), (.024, .20), (.075, .25), (.082, .325), (.048, .345), (.040, .275), (-.012, .275), (-.012, .35), (-.055, .335), (-.070, .27), (-.024, .20)]
    wrench = k.slab(k.round2(jaw, .008, 2), .026, .006, [k.rect2(.022, .13, .010, 2, 0, .09)], 1, "steel") + k.cyl(.017, .034, .003, 12, "brass").stand("left").at(-.017, -.013, .235)
    _arm(m, "arm_L2", pts, .034, [k.hand(.12, "fist", "brass").aim((-.05, -.2, 1)).at(*pts[2]), wrench.at(0, .013, -.08).rot(y=16).at(.735, -.165, 1.56)])


def _tripod(m):
    """Survey-tripod legs with rubber boots. The back one has a wedge under it, as every bench does."""
    for name, a in (("leg_L", 38), ("leg_R", -38), ("leg_B", 180)):
        s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
        hip, knee, end = (s * .16, c * .13, .47), (s * .30, c * .26, .27), (s * .42, c * .38, .05)
        leg = m.part(name, hip)
        leg.add(k.joint(.052, .12, "graphite", "brass").rot(z=a).at(*hip), k.segment(hip, knee, .040, .036, "yellowed", "box"))
        leg.add(k.segment(knee, end, .024, .022, "steel", "tube"), k.cyl(.040, .035, .006, 14, "brass").aim((s * .5, c * .5, -1)).at(s * .285, c * .245, .295))
        leg.add(k.knob(.020, .02, "graphite").rot(z=a).at(s * .335, c * .30, .275), k.lathe([(.062, 0), (.066, .015), (.046, .05), (.030, .085), (0, .085)], 14, "rubber").at(s * .425, c * .385, .016 if name == "leg_B" else 0))
        if name == "leg_B":
            leg.add(k.box(.16, .16, .008, .001, 1, "paper").rot(z=8).at(s * .425, c * .385, .004), k.box(.15, .15, .008, .001, 1, "card_stock").rot(z=-6).at(s * .425, c * .385, .012))
