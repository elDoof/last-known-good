"""Banner Ad: a roadside sign that got tired of waiting for traffic. You are its millionth visitor. So was the last one."""
import kit as k

from models import _common as c

SHOT = dict(az=22, el=6)
W, H, D, CZ = 1.42, .66, .26, 1.28
P = k.Pose(x=5, y=4, z=14, about=(0, 0, .95))


def build():
    m = k.Model("banner_ad", "enemy")
    m.part("body", (0, .05, .95), pose=P).add(_cabinet(), _face_plate(), _bulbs(), _back())
    _eyes(m)
    _jaw(m)
    _arrow(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.5, 1.3)))
    m.marker("fx_hit", P((0, -.2, 1.25)))
    return m


def _cabinet():
    g = k.slab(k.rect2(W, H, .07, 4), D, .022, mat="oxblood").at(0, D / 2, CZ)
    g += k.slab(k.rect2(W + .03, H + .03, .08, 4), .05, .014, [k.rect2(W - .17, H - .17, .04, 3)], mat="yellowed", back=False).at(0, -D / 2 + .02, CZ)
    g += k.slab(k.rect2(W - .16, H - .16, .04, 3), .012, 0, mat="black_glass", back=False).at(0, -D / 2 - .004, CZ)
    g += k.box(W * .60, .16, .07, .016, 2, "graphite").at(0, 0, CZ - H / 2 - .03)
    side = k.vents(.13, .30, 7, "oxblood") + k.label(.12, .07, "AD", lines=0, seed=1, ink="oxblood").at(0, 0, .23)
    return g + side.face("left").at(W / 2, .0, CZ - .02) + k.slots(.12, .28, 4).face("right").at(-W / 2, 0, CZ)


def _face_plate():
    y = -D / 2 - .017
    g = k.print_text("YOU ARE VISITOR", .098, "paper").at(0, y, CZ + .185)
    g += k.print_text("NUMBER", .040, "yellowed").at(.0, y, CZ + .118)
    return g


def _bulbs():
    """Half of them blink. The other half used to."""
    g, y = k.Geo(), -D / 2 - .030
    pts = [(x, s * (H / 2 - .036)) for s in (-1, 1) for x in [-(W / 2 - .05) + i * (W - .10) / 12 for i in range(13)]]
    pts += [(s * (W / 2 - .036), z) for s in (-1, 1) for z in [-(H / 2 - .036) + i * (H - .072) / 6 for i in range(1, 6)]]
    for i, (x, z) in enumerate(pts):
        dead = i in (3, 8, 17, 21, 30)
        mat = "graphite" if dead else ("led_amber", "bone")[round(x * 8.3 + z * 11) % 2]
        g += (k.dome(.022, .024, 9, 3, mat, base=False) + k.lathe([(.030, 0), (.027, .008)], 9, "brass", sharp=80)).stand("front").at(x, y, CZ + z)
    return g


def _back():
    """All frame and wiring, like every advert from behind."""
    y = D / 2
    g = k.Geo.join(k.box(.045, .05, H * .9, .006, 1, "dark_steel").at(x, y + .02, CZ) for x in (-.46, .0, .46)) + k.box(W * .9, .04, .045, .006, 1, "dark_steel").at(0, y + .055, CZ + .12)
    g += k.psu(.26, .18, .14).rz(180).at(.24, y + .13, CZ - .28) + k.bundle((.20, y + .16, CZ - .14), (-.40, y + .05, CZ - .10), ("oxblood", "yellowed", "graphite"), .010, .03, .12)
    g += k.bundle((.30, y + .16, CZ - .14), (.42, y + .06, CZ + .24), ("oxblood", "graphite"), .010, .02, -.02)
    return g + k.label(.34, .20, "THIS SPACE", bar="teal", lines=3, seed=6).face("back").at(-.24, y + .003, CZ - .16)


def _eyes(m):
    """Two spotlights with lashes of chrome. They never look away from your cursor."""
    y = -D / 2 - .016
    for name, x, r, lid in (("eye_L", .40, .118, 10), ("eye_R", -.40, .118, -10)):
        at = (x, y, CZ - .015)
        e = k.lens(r, .055, "yellowed", "black_glass", "brass", pupil="led_amber")
        e += k.ring(k.box(.016, .016, .05, .003, 1, "brass").at(0, -.018, r * 1.28), 7, "y", -64, 128)
        shade = k.lathe([(r * 1.16, 0), (r * 1.18, .05), (r * .98, .09)], 14, "oxblood", arc=180, sharp=80).stand("front").ry(-lid)
        m.part(name, at, "body", pose=P).add((e + shade).at(*at))


def _jaw(m):
    """The counter: number drums for teeth. One digit is always about to roll over."""
    y, z = -D / 2 - .010, CZ - .085
    w = .50
    b = m.parts["body"]
    b.add(k.slab(k.rect2(w + .07, .20, .035, 3), .05, .014, [k.rect2(w, .125, .015, 2)], mat="bone", back=False).at(0, y, z), k.quad(w, .13, "black_glass", 0, z, .002).at(0, y, 0))
    for i, ch in enumerate("0999999"):
        x = (i - 3) * .069
        roll = 10 if i == 6 else 0
        drum = k.cyl(.075, .062, .005, 18, "graphite" if i else "oxblood").stand("left").at(-.031, 0, 0)
        b.add(drum.at(x, y + .046, z), k.print_text(ch, .092, "paper", "mono").rx(-roll).at(x, y - .0305, z - (.02 if roll else 0)))
    b.add(k.teeth(.42, 9, .046, .014, "paper", .3, 5).rot(x=180).at(0, y - .004, z - .100))   # behind the button, waiting
    j = m.part("jaw", (0, y + .018, z - .210), "body", pose=P)
    btn = k.slab(k.rect2(.44, .098, .03, 3), .045, .014, mat="orange", back=False) + k.print_text("CLICK HERE", .058, "paper").at(0, -.0455, 0)
    j.add(btn.at(0, y - .012, z - .155))


def _arrow(m):
    """The big curved arrow, pointing at itself."""
    root = (-.42, .02, CZ + H / 2)
    a = m.part("antenna_arrow", root, "body", pose=P)
    pts = k.curve_pts([(-.52, 0, CZ + .30), (-.56, 0, CZ + .49), (-.36, 0, CZ + .63), (-.04, 0, CZ + .615), (.20, -.01, CZ + .52)], 5)
    a.add(k.sweep(k.rect2(.10, .115, .018, 2), pts, "yellowed", up=(0, -1, 0), sharp=40))
    tip = k.slab(k.round2([(0, -.15), (.165, .07), (-.165, .07)], .014, 2), .11, .016, mat="yellowed").ry(-50).at(.25, .045, CZ + .465)
    a.add(tip)
    for i, p in enumerate(pts[2::3]):
        a.add(k.led(.019, ("led_red", "led_amber")[i % 2], "brass").at(p[0], p[1] - .052, p[2]))
    a.add(k.led(.022, "led_red", "brass").at(.255, -.068, CZ + .45))


def _arms(m):
    sh, el, wr = (W / 2 - .01, 0, CZ - .06), (W / 2 + .24, -.16, CZ - .36), (.62, -.44, CZ - .335)
    m.part("arm_L", sh, "body", pose=P).add(c.arm([sh, el, wr], 1, .034, "point", .17, "bone", cap="brass", aim=(-1, .02, .16), roll=-90))
    sh, el, wr = (-W / 2 + .01, 0, CZ - .12), (-W / 2 - .16, -.02, CZ - .40), (-W / 2 - .06, -.34, CZ - .44)
    b = m.part("arm_R", sh, "body", pose=P)
    b.add(c.arm([sh, el, wr], -1, .034, "grip", .13, "bone", cap="brass", aim=(0, -.5, 1)))
    ros = k.slab(k.gear2(.115, 14, .18), .018, .005, mat="orange") + k.slab(k.circle2(.074, 20), .012, .004, mat="bone", back=False).at(0, -.018, 0) + k.print_text("1ST", .052, "oxblood").at(0, -.031, .012)
    ros += k.quad(.07, .005, "oxblood", 0, -.028, .0315)
    for s in (-1, 1):
        ros += k.slab([(-.03, 0), (.03, 0), (.036, -.20), (0, -.165), (-.036, -.20)][::-1], .006, 0, mat="orange").ry(s * 15).at(s * .02, .004, -.08)
    b.add(ros.rot(x=-4, y=8).at(wr[0], wr[1] - .10, wr[2] + .17))


def _legs(m):
    """Showgirl stockings, salesman shoes."""
    for name, s, hip, knee, ank in (("leg_L", 1, (.30, .02, .93), (.37, -.10, .54), (.40, .02, .10)), ("leg_R", -1, (-.30, .02, .93), (-.36, -.04, .52), (-.44, -.06, .10))):
        g = k.joint(.062, .12, "graphite", "brass").at(*hip)
        g += c.striped(hip, knee, .050, .034, 6) + c.striped(knee, ank, .040, .026, 6)
        g += k.joint(.044, None, "graphite", "brass").at(*knee)
        shoe = k.hull([(-.062, .10, 0), (.062, .10, 0), (-.075, -.16, 0), (.075, -.16, 0), (-.04, -.24, 0), (.04, -.24, 0), (-.05, .09, .10), (.05, .09, .10), (-.045, -.03, .11), (.045, -.03, .11), (-.05, -.18, .055), (.05, -.18, .055)], .022, 2, "graphite")
        shoe += k.box(.15, .10, .022, .004, 1, "rubber").at(0, .06, .011) + k.quad(.05, .02, "brass").rot(x=-55).at(0, -.115, .098)
        m.part(name, hip).add(g, shoe.rz(s * 14).at(ank[0], ank[1] - .01, 0))
