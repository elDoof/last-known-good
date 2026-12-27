"""Feral Inkjet: an abandoned printer that has learned to bite. The tongue is somebody's report."""
import kit as k

SHOT = dict(az=30, el=9)
W = 1.0
PROWL = k.Pose(x=9, y=3, about=(0, 0, .85))


def build():
    m = k.Model("feral_inkjet", "enemy")
    body = m.part("body", (0, .1, .80), pose=PROWL)
    body.add(_chassis(), _mouth(), _feeder(), _panel())
    _eyes(m)
    _jaw(m)
    _legs(m)
    _tail(m)
    m.marker("fx_cast", PROWL((0, -.8, .9)))
    m.marker("fx_hit", PROWL((0, -.4, 1.0)))
    return m


def _chassis():
    """Two-part moulded shell with a gap where the case never closed again."""
    lower = k.box(W, .66, .16, .03, 3, "putty_dark", taper=(1.04, 1.02)).at(0, .10, .80)
    # upper shell: wedge with an overhanging snout
    top = k.hull([(-.51, .42, .94), (.51, .42, .94), (-.51, -.30, .98), (.51, -.30, .98), (-.47, .40, 1.20), (.47, .40, 1.20),
                  (-.45, -.10, 1.25), (.45, -.10, 1.25), (-.47, -.40, 1.06), (.47, -.40, 1.06), (-.47, -.38, .99), (.47, -.38, .99)],
                 .03, 3, "yellowed")
    lid = k.slab(k.rect2(.80, .30, .03, 3), .025, .008, mat="putty").face("top").rot(x=9, y=-3).at(-.02, .10, 1.232)
    side = k.vents(.26, .1, 5, "yellowed").face("left").at(.505, .22, 1.06)
    gears = k.poly(k.rect2(.34, .2, .03, 3), "black_glass", .004) + k.gear(.075, 14, .02).at(-.07, -.006, .0)
    gears += k.gear(.05, 10, .02, "bone").ry(9).at(.055, -.006, .03) + k.gear(.032, 8, .02, "steel", 0).at(.09, -.006, -.05)
    g = lower + top + lid + side + gears.face("right").at(-.512, .12, 1.07)
    g += k.tape_strip(.2, .06, "cloth_dark", 5).face("top").rot(x=0, y=0).rot(x=32, z=14).at(.02, -.235, 1.168)
    g += k.label(.2, .13, "JAM 13", bar="oxblood", lines=2, seed=4).face("left").rot(x=-4).at(.516, -.12, 1.055)
    g += k.Geo.join(k.box(.03, .50, .02, .006, 1, "graphite").at(x, .1, .715) for x in (-.3, 0, .3))
    return g


def _mouth():
    """Dark throat with the print carriage where the tonsils go, and a row of upper teeth."""
    g = k.box(.90, .44, .15, 0, 1, "black_glass").at(0, -.02, .925)
    g += k.cyl(.013, .9, .002, 10, "steel").stand("left").at(-.45, -.25, .955)
    c = k.box(.26, .12, .12, .012, 2, "graphite").at(0, 0, 0)
    for i, col in enumerate(("teal", "magenta", "yellowed", "toner")):
        c += k.box(.05, .06, .05, .006, 1, col).at(-.09 + i * .06, -.055, -.005)
    g += c.at(.12, -.26, .935)
    g += k.ribbon([(.1, -.2, .95), (-.05, -.16, .90), (-.2, -.2, .96), (-.4, -.16, .93)], .06, 6, up=(0, 1, 0))
    upper = k.teeth(.86, 11, .12, .045, "bone", .5, 3).rot(x=180).at(0, -.375, 1.0)
    fangs = k.box(.07, .055, .19, .012, 1, "bone", taper=(.15, .3)).rx(180).at(.36, -.385, .915).both()
    return g + upper + fangs


def _feeder():
    """Rear paper support raised like hackles, with the paper it has been given."""
    base = k.box(.76, .12, .10, .02, 2, "putty_dark").at(0, .36, 1.22)
    rest = k.slab(k.rect2(.66, .46, .04, 3), .02, .006, [k.rect2(.40, .10, .03, 3, 0, .10)], mat="yellowed").rot(x=-24, y=-4).at(.0, .44, 1.45)
    g = base + rest
    for i, (x, h, lean, roll, bow) in enumerate(((-.16, .56, 20, 9, .10), (.10, .50, 15, -7, .06), (-.02, .43, 8, 2, .12), (.22, .36, 4, -16, .14))):
        pts = [(0, 0, 0), (0, -bow * .2, h * .5), (0, bow, h)]
        sheet = k.paper_strip(pts, .36, rows=2, holes=i % 2 == 0, up=(0, -1, 0), sub=3, seed=i + 2)
        g += sheet.rot(x=-lean, y=roll).at(x, .37 + i * -.012, 1.24)
    return g + k.box(.05, .07, .13, .01, 2, "graphite").at(.36, .33, 1.29) + k.box(.05, .07, .13, .01, 2, "graphite").at(-.36, .33, 1.29)


def _panel():
    """Control strip on the brow. Every lamp is a complaint."""
    g = k.slab(k.rect2(.30, .085, .02, 2), .012, .004, mat="putty_dark", back=False)
    g += k.button(.055, .035, .012, "orange", .012).at(-.09, -.012, .0) + k.button(.045, .03, .01, "putty", .01).at(-.02, -.012, 0)
    g += k.led(.011, "led_amber").at(.05, -.012, .012) + k.led(.011, "led_red").at(.10, -.012, .012)
    g += k.quad(.1, .008, "graphite", .075, -.022, .0135)
    return g.rot(x=-59).at(.20, -.255, 1.163)


def _eyes(m):
    """One paper-out lamp works. The other is cracked and does its best."""
    for name, x, r, mat, tilt, slit in (("eye_L", .24, .075, "led_amber", 20, .45), ("eye_R", -.24, .062, "led_red", -26, .75)):
        at = (x, -.41, 1.075)
        e = m.part(name, at, "body", pose=PROWL)
        lamp = k.slab(k.rect2(r * 2.2, r * 1.5 * (1 - slit * .6), r * .25, 3), .012, .004, mat=mat, back=False)
        lid = k.slab(k.rect2(r * 3, r * 2.3, r * .6, 3), .035, .01, [k.rect2(r * 2.3, r * 1.6 * (1 - slit * .6), r * .3, 3)], mat="graphite", back=False)
        brow = k.box(r * 3.4, .07, .03, .01, 2, "yellowed").at(0, -.02, r * 1.15)
        e.add((lamp + lid + brow).ry(-tilt).at(*at))
    m.parts["eye_R"].add(k.tape_strip(.13, .03, "label", 7).ry(40).at(-.20, -.449, 1.05))


def _jaw(m):
    """Output tray, hinged where the paper comes out, drooling ink."""
    hinge = (0, -.18, .84)
    jaw = m.part("jaw", hinge, "body", pose=PROWL)
    tray = k.slab(k.rect2(.88, .56, .06, 4), .03, .01, mat="putty_dark").face("top").at(0, -.30, 0)
    lip = k.slab(k.rect2(.88, .56, .06, 4), .05, .008, [k.rect2(.80, .48, .04, 4)], 1, "yellowed", True).face("top").at(0, -.30, .012)
    guide = k.box(.03, .3, .05, .008, 1, "graphite").at(-.30, -.26, .05)
    low = k.teeth(.20, 2, .13, .045, "bone", .4, 8).at(-.30, -.555, .045) + k.teeth(.18, 2, .15, .045, "bone", .3, 5).at(.35, -.555, .045)
    low += k.Geo.join(k.box(.045, .06, .09, .01, 1, "bone", taper=(.2, .3)).at(s * .41, -.22 - i * .13, .085) for s in (-1, 1) for i in range(3))
    tongue = k.paper_strip([(.02, .06, .07), (.02, -.28, .065), (.03, -.54, .12), (.05, -.70, .03), (.06, -.75, -.18), (.04, -.74, -.36), (.03, -.80, -.47)], .42, rows=2, up=(0, 0, 1), sub=3, seed=11)
    drip = _drip(.03, .16).at(-.30, -.585, .0) + _drip(.02, .09).at(-.22, -.585, .0) + _drip(.024, .12).at(.36, -.575, .0)
    pool = k.lumpy(k.cyl(.10, .012, .004, 18, "toner"), .03, 7, 2).scale(1.2, .8, .35).at(-.30, -.36, .058)
    g = (tray + lip + guide + low + tongue + drip + pool).rot(x=16).at(*hinge)
    jaw.add(g)


def _drip(r, l):
    """Hanging ink drop, top at z=0."""
    return k.lathe([(0, -l), (r * .75, -l + r * .5), (r, -l + r * 1.2), (r * .45, -l * .45), (r * .5, -l * .2), (r * 1.3, 0)], 10, "black_glass", sharp=80)


def _paw(size=.1):
    """Rubber paw with three pick-up-hook claws, sole on z=0."""
    g = k.hull([(-.8, .6, 0), (.8, .6, 0), (.95, -.7, 0), (-.95, -.7, 0), (-.5, .5, .9), (.5, .5, .9), (-.7, -.5, .55), (.7, -.5, .55)], .12, 2, "graphite").scale(size)
    c = k.claw(size * 1.1, size * .27, 75, "steel").rot(x=62)
    return g + k.Geo.join(c.rz(a).at(size * x, -size * .55, size * .28) for x, a in ((-.62, -14), (0, 0), (.62, 14)))


def _legs(m):
    specs = (("leg_FL", (.44, -.10, .76), (.66, -.20, .50), (.60, -.34, .08), 12), ("leg_FR", (-.44, -.10, .76), (-.70, -.26, .54), (-.68, -.46, .08), -16),
             ("leg_BL", (.42, .34, .84), (.60, .22, .52), (.56, .46, .08), 10), ("leg_BR", (-.42, .34, .84), (-.60, .24, .52), (-.58, .50, .08), -10))
    for i, (name, hip, knee, foot, yaw) in enumerate(specs):
        g = k.limb([hip, knee, foot], .062, .8, "putty_dark" if i != 1 else "yellowed", "graphite", "brass", ("box", "plate"), last=True)
        g += k.cyl(.10, .07, .012, 20, "yellowed").stand("left" if hip[0] > 0 else "right").at(*hip) + k.spring(.032, .2, 6, .007).aim(
            (foot[0] - knee[0], foot[1] - knee[1] - .1, foot[2] - knee[2])).at(knee[0], knee[1] - .05, knee[2] - .02)
        g += _paw(.115).rz(yaw).at(foot[0], foot[1], 0)
        m.part(name, hip).add(g)


def _tail(m):
    """Parallel cable, held up like it means it."""
    root = PROWL((.12, .44, .95))
    pts = [root, (.16, .72, .92), (.30, .92, 1.14), (.24, .90, 1.45), (.44, .80, 1.62)]
    t = m.part("tail_1", root, "body")
    t.add(k.gooseneck(pts[:2] + [(.17, .73, .92)], .034, "graphite", 8), k.tube(pts, .027, 9, "putty_dark", 5))
    end = k.box(.24, .08, .12, .014, 2, "putty_dark", taper=(1.12, 1)).at(0, 0, .06) + k.dsub(15, 1.55).face("top").at(0, 0, .12)
    t.add(end.aim((.7, -.35, .55)).at(*pts[-1]))
