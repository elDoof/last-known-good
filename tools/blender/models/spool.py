"""SPOOL, the Archivist: a tape library that has read everything and misfiled itself. Roller skates for the long aisles."""
import math

import kit as k

SHOT = dict(az=30, el=8)
W, D, H, Z0 = .84, .50, .60, .40
FY, BY, TOP = -D / 2, D / 2, Z0 + H
LEAN = k.Pose(x=4, y=2, about=(0, 0, Z0))
REEL_R, REEL_D, REEL_X, REEL_Z = .36, .15, .60, 1.13
NECK = (0, -.04, TOP + .10)
HZ = 1.44


def build():
    m = k.Model("spool", "character")
    body = m.part("body", (0, 0, Z0), pose=LEAN)
    body.add(_cabinet(), _shelves(), _catalogue(), _deck())
    for name, s, fill in (("reel_L", 1, .86), ("reel_R", -1, .56)):
        reel = m.part(name, (s * REEL_X, 0, REEL_Z), "body", rot=(0, 0, s * 14), pose=LEAN)
        reel.add_local(_reel(fill).at(0, REEL_D / 2, 0))
    _head(m)
    _picker(m)
    _filing_arm(m)
    for s, name in ((1, "leg_L"), (-1, "leg_R")):
        _skate_leg(m, name, s)
    m.marker("fx_cast", LEAN((.30, -.62, 1.50)))
    m.marker("fx_hit", LEAN((0, FY, .8)))
    return m


def _cart(h=.15, spine="label", mat="graphite", w=.034, d=.12):
    """One tape cartridge, spine to the front, standing on z=0."""
    g = k.box(w, d, h, .004, 1, mat).at(0, 0, h / 2)
    return g + k.quad(w * .7, h * .62, spine, 0, h * .55).at(0, -d / 2, 0) + k.quad(w * .7, h * .07, "graphite", 0, h * .62, .0014).at(0, -d / 2, 0)


def _cabinet():
    g = k.box(W, D, H, .035, 3, "putty").at(0, 0, Z0 + H / 2)
    g += k.box(W * 1.03, D * 1.05, .07, .014, 2, "teal").at(0, 0, Z0 + .04)
    g += k.box(W * .7, D * .7, .05, .01, 1, "dark_steel").at(0, 0, Z0 - .015)
    side = k.vents(.22, .13, 5, "putty").at(0, 0, .60) + k.handle(.2, .045, .011, "steel").at(0, 0, .80)
    side += k.label(.12, .05, "000-099", lines=0).at(0, 0, .71)
    return g + side.face("left").at(W / 2, 0, 0) + side.face("right").at(-W / 2, 0, 0)


def _shelves():
    """Two rows of tapes behind the front opening. One of them is upside down and knows it."""
    w, h, cz = .52, .37, .755
    x0 = -.10
    g = k.slab(k.rect2(w + .07, h + .07, .03, 3), .03, .012, [k.rect2(w, h, .012, 2)], 2, "putty_dark", False).at(x0, FY, cz)
    g += k.quad(w, h, "toner").at(x0, FY, cz) + k.box(w, .03, .014, .003, 1, "steel").at(x0, FY - .012, cz - .002)
    spines = ("label", "yellowed", "label", "teal", "label", "oxblood", "label", "yellowed", "teal", "label", "label")
    for row, base in enumerate((cz + .006, cz - h / 2)):
        for i in range(11):
            if (row, i) in ((0, 8), (1, 3), (1, 4)):
                continue
            tilt = {(0, 9): -13, (1, 5): -16}.get((row, i), 0)
            c = _cart(.138 + .012 * ((i * 7 + row) % 3), spines[(i * 3 + row * 5) % 11], ("graphite", "putty_dark", "graphite")[(i + row) % 3], d=.03)
            g += c.ry(tilt).at(x0 - w / 2 + .036 + i * .0452, FY - .014, base)
    x = .275
    g += k.slab(k.rect2(.13, .37, .016, 2), .012, .004, mat="graphite", back=False).at(x, FY, cz)
    g += k.sevenseg("3", .10, "led_amber").at(x, FY - .010, cz + .10)
    for i, mat in enumerate(("led_amber", "led_amber", "led_green")):
        g += k.led(.011, mat).at(x - .036 + i * .036, FY - .012, cz - .005)
    return g + k.knob(.032, .03, "putty").at(x, FY - .012, cz - .08) + k.quad(.08, .012, "label").at(x, FY - .013, cz - .15)


def _catalogue():
    """The back is a card index. Behind him is where you see most of him, so this is his good side."""
    g = k.slab(k.rect2(.76, .47, .02, 2), .016, .005, mat="card_stock", back=False).at(0, 0, .745)
    for c in range(3):
        for r in range(3):
            x, z, out = (c - 1) * .245, .745 + (1 - r) * .15, 0
            if (c, r) == (2, 1):
                out = .20
            if (c, r) == (0, 2):
                out = .05
            y = -.016 - out
            if out:
                g += k.box(.20, out, .10, .004, 1, "card_stock").at(x, y + out / 2, z - .012)
            if out > .1:
                g += k.Geo.join(k.quad(.17, .10 + .012 * (i % 3), "orange" if i == 3 else ("paper", "label")[i % 2]).rx(-8).at(x, y + .03 + i * .022, z + .022) for i in range(7))
                g += k.Geo.join(k.quad(.17, .10 + .012 * (i % 3), ("paper", "label")[i % 2]).face("back").rx(-8).at(x, y + .032 + i * .022, z + .022) for i in range(7))
            g += k.slab(k.rect2(.222, .128, .008, 2), .018, .005, mat="card_stock", back=False).at(x, y, z)
            g += k.slab(k.rect2(.10, .046, .004, 1), .005, .001, mat="brass", back=False).at(x, y - .018, z + .024)
            g += k.quad(.084, .032, "paper", x, z + .024, .006).at(0, y - .018, 0) + k.quad(.05, .006, "graphite", x, z + .026, .007).at(0, y - .018, 0)
            g += k.dome(.017, .02, 10, 3, "brass", False).stand("front").at(x, y - .018, z - .028)
    return g.face("back").at(0, BY, 0)


def _deck():
    """Top plate, reel mounts and the tape path, worn as a bow tie."""
    g = k.box(.60, .40, .05, .016, 2, "putty_dark").at(0, 0, TOP + .015)
    for s in (1, -1):
        c = (s * REEL_X, 0, REEL_Z)
        turn = lambda q: q.rot(z=s * 14).at(*c)  # noqa: E731
        g += turn(k.cyl(.10, .05, .01, 20, "graphite").stand("back").at(0, REEL_D / 2 + .004, 0))
        g += turn(k.cyl(.045, .02, .004, 6, "steel").stand("back").at(0, REEL_D / 2 + .052, 0))
        g += k.segment((s * .28, .13, .95), (s * REEL_X * .99, .115, REEL_Z), .05, .045, "dark_steel", "box", (0, 1, 0))
        g += k.cyl(.036, .10, .006, 16, "steel").stand("front").at(s * .17, FY + .055, TOP + .055)
        g += k.cyl(.046, .012, .003, 16, "graphite").stand("front").at(s * .17, FY - .04, TOP + .055)
        path = [(s * .335, -.115, 1.19), (s * .27, -.20, 1.13), (s * .19, FY + .005, TOP + .095), (s * .12, FY + .005, TOP + .058), (0, FY, TOP + .040)]
        g += k.sweep(k.rect2(.004, .07), k.curve_pts(path, 4), "oxblood", up=(0, 1, 0))
    g += k.box(.085, .09, .085, .014, 2, "teal").at(0, FY + .01, TOP + .05) + k.screw(.012, "brass").at(0, FY - .035, TOP + .05)
    return g


def _reel(fill):
    g = k.tape_reel(REEL_R, REEL_D, fill, "bone", "oxblood")
    back = k.disc(REEL_R * .1, "graphite", 8).face("back")
    ring = k.slab(k.circle2(.085, 20), .012, .004, mat="teal", back=False).at(0, -REEL_D * 1.12, 0)
    return g + back + ring + k.poly(k.circle2(.03, 6), "graphite", .0135).at(0, -REEL_D * 1.12, 0)


def _head(m):
    """A data cartridge: the two hubs are eyes, the spare spool is a hair bun, the glasses are for show."""
    head = m.part("head", NECK, "body", pose=LEAN)
    head.add(k.gooseneck([(0, -.02, TOP + .03), (0, .02, TOP + .15), (0, -.03, HZ - .10)], .05, "dark_steel", 9))
    tilt = lambda q: q.rot(x=7, y=-5).at(0, -.10, HZ)  # noqa: E731
    w, h, d = .50, .33, .20
    g = k.slab([(-w / 2, -h * .42), (-w * .38, -h / 2), (w * .38, -h / 2), (w / 2, -h * .42), (w / 2, h / 2 - .02), (w / 2 - .02, h / 2), (-w / 2 + .02, h / 2), (-w / 2, h / 2 - .02)],
               d, .018, mat="putty").at(0, d / 2, 0)
    f = -d / 2
    g += k.slab(k.rect2(w * .88, h * .52, .05, 5), .010, .004, mat="black_glass", back=False).at(0, f, .012)
    g += k.quad(w * .84, .048, "label", 0, h * .37).at(0, f, 0) + k.print_text("VOL. 1 OF ?", .034).at(0, f - .001, h * .37)
    g += k.slots(.20, .022, 8).at(0, f, -h * .39)
    g += k.screws(w * .92, h * .86, .011, "steel", skip=(1,)).at(0, f, 0)
    g += k.quad(w * .7, h * .5, "label", 0, 0).face("back").at(0, d / 2, 0) + k.quad(w * .7, h * .12, "teal", 0, h * .19, .0016).face("back").at(0, d / 2, 0)
    g += k.print_text("RETURN TO", .034).face("back").at(0, d / 2 + .001, .005) + k.print_text("SHELF", .034).face("back").at(0, d / 2 + .001, -.04)
    bun = k.tape_reel(.115, .10, .84, "bone", "oxblood").rot(x=90).at(0, 0, 0)
    g += bun.rot(x=-24).at(.02, .075, h / 2 + .05)
    pencil = k.cyl(.013, .30, .001, 6, "yellowed") + k.cyl(.014, .03, .002, 8, "oxblood").at(0, 0, .30) + k.cyl(.013, .04, .001, 6, "bone", .002).rx(180)
    g += pencil.aim((.08, .8, .42)).at(-w / 2 - .016, -.12, .02)
    head.add(tilt(g))
    eyes = m.part("eye_pair", (0, -.10 + f - .01, HZ + .012), "head", pose=LEAN)
    hub = k.lathe([(.062, 0), (.062, .010), (.05, .016), (.036, .016)], 20, "led_amber").stand("front")
    hub += k.disc(.036, "black_glass", 16, .017)
    hub += k.ring(k.quad(.013, .018, "led_amber", 0, .029, .018), 6, "y")
    lid = k.poly([(math.cos(a) * .066, math.sin(a) * .066) for a in (math.radians(22 + 136 * i / 10) for i in range(11))], "putty_dark", .020)
    eyes.add(tilt(((hub + lid.ry(8)).at(.108, 0, 0) + (hub + lid.ry(-8)).at(-.108, 0, 0)).at(0, f - .010, .012)))
    head.add(tilt(_glasses(w, f)))


def _glasses(w, f):
    """Half-moon readers on a chain, pushed well down."""
    y, z = f - .055, -.055
    g = k.Geo()
    for s in (1, -1):
        arc = [(s * .108 + .082 * math.cos(a), y, z + .078 * math.sin(a)) for a in (math.radians(180 + 18 * i) for i in range(11))]
        g += k.tube(arc + [arc[0]], .0075, 6, "brass", 0)
        g += k.tube([(s * .19, y, z), (s * (w / 2 + .012), y + .03, z + .01), (s * (w / 2 + .012), .05, z + .035)], .0065, 6, "brass", 3)
        g += k.tube([(s * (w / 2 + .012), .05, z + .035), (s * (w / 2 + .02), .10, z - .10), (s * .16, .17, z - .17), (0, .19, z - .185)], .0055, 5, "brass", 4)
    return g + k.tube([(-.026, y, z), (0, y - .004, z + .016), (.026, y, z)], .0075, 6, "brass", 3)


def _picker(m):
    """The long arm. It reaches any shelf and has put something wrong back on all of them."""
    sh, el, wr = (-.25, .17, 1.04), (-.44, .20, 1.76), (.40, -.10, 1.96)
    arm = m.part("arm_R", sh, "body", pose=LEAN)
    arm.add(k.cyl(.085, .05, .012, 20, "graphite").at(sh[0], sh[1], 1.02), k.cyl(.065, .05, .006, 18, "teal").at(sh[0], sh[1], 1.06))
    arm.add(k.segment((sh[0], sh[1], 1.08), el, .062, .046, "putty", "box"), k.joint(.066, .13, "graphite", "steel").at(*el))
    arm.add(k.segment(el, wr, .046, .034, "putty", "box", (0, 0, 1)), k.joint(.046, .09, "graphite", "steel").at(*wr))
    arm.add(k.cable((-.25, .24, 1.10), (-.44, .25, 1.72), .011, a_dir=(-.06, .10, .1), b_dir=(-.02, .12, -.12), mat="rubber"))
    arm.add(k.cable((-.40, .20, 1.82), (.34, -.08, 2.0), .011, a_dir=(.08, -.02, .10), b_dir=(-.12, .06, .06), mat="rubber"))
    hx, hy, hz = .46, -.14, 1.83
    arm.add(k.segment(wr, (hx, hy, hz), .03, .03, "steel"), k.box(.20, .08, .05, .012, 2, "graphite").at(hx, hy, hz - .015))
    jaw = k.box(.022, .06, .15, .005, 1, "steel").at(.082, 0, -.075) + k.box(.026, .07, .05, .006, 1, "rubber").at(.074, 0, -.13)
    arm.add(jaw.both().at(hx, hy, hz - .02))
    c = k.box(.125, .19, .20, .010, 2, "orange") + k.quad(.09, .10, "label", 0, .02).at(0, -.095, 0) + k.print_text("?", .09).at(0, -.0965, .02)
    c += k.label(.15, .12, None, lines=3).face("left").at(.0625, 0, 0) + k.label(.15, .12, None, lines=3).face("right").at(-.0625, 0, 0)
    arm.add(c.rot(z=8, y=6).at(hx, hy, hz - .20))


def _filing_arm(m):
    sh, el, wr = (.41, -.16, .82), (.66, -.34, .66), (.60, -.58, .80)
    arm = m.part("arm_L", sh, "body", pose=LEAN)
    arm.add(k.sphere(.058, 14, 7, "teal").at(*sh), k.limb([sh, el, wr], .038, .88, "graphite", "graphite", "steel"))
    arm.add(k.hand(.125, "grip", "teal").rot(z=8).aim((-.2, -.2, 1)).at(*wr))
    card = k.slab(k.rect2(.19, .13, .004, 1), .003, 0, mat="paper") + k.quad(.17, .012, "oxblood", 0, .038, .004) + k.Geo.join(k.quad(.15 - .03 * (i % 2), .007, "graphite", -.01, .012 - i * .02, .004) for i in range(3))
    arm.add(k.Geo.join(card.ry(-22 + i * 18).at((i - 1) * .055, -.004 * i, .0) for i in range(3)).rot(x=-14).at(.575, -.665, .96))


def _skate_leg(m, name, s):
    """Short legs, big boots, four wheels each."""
    hip, an = (s * .22, 0, .39), (s * .24, -.01, .22)
    leg = m.part(name, hip)
    leg.add(k.joint(.065, .15).at(*hip), k.segment(hip, an, .055, .05, "graphite", "box"))
    boot = k.hull([(-.085, .12, .13), (.085, .12, .13), (.09, -.20, .13), (-.09, -.20, .13), (-.07, .11, .27), (.07, .11, .27),
                   (-.07, -.05, .27), (.07, -.05, .27), (-.075, -.19, .185), (.075, -.19, .185)], .018, 2, "teal")
    boot += k.box(.18, .35, .026, .008, 1, "bone").at(0, -.04, .122) + k.box(.10, .30, .03, .004, 1, "steel").at(0, -.04, .098)
    boot += k.Geo.join(k.box(.09, .012, .012, .003, 1, "bone").rot(x=30).at(0, -.075 - i * .036, .262 - i * .021) for i in range(3))
    wheel = (k.cyl(.058, .046, .012, 16, "oxblood") + k.cyl(.022, .052, .003, 8, "steel").at(0, 0, -.003)).at(0, 0, -.023).stand("left")
    boot += k.Geo.join(wheel.at(x, y, .058) for x in (-.068, .068) for y in (-.155, .075))
    boot += k.cyl(.034, .05, .01, 12, "rubber").stand("front").at(0, -.20, .11)
    leg.add(boot.rot(z=s * 10).at(s * .24, -.02 + (.05 if s < 0 else -.05), 0))
