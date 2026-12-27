"""REV. 0, the Prototype: never shipped, never finished, never short of wire."""
import kit as k

SHOT = dict(az=30, el=8)
ZC = .96                                   # middle of the main board
LEAN = k.Pose(x=3, y=-9, about=(0, 0, .6))
BOARD = [(-.30, -.36), (.18, -.36), (.18, -.29), (.34, -.29), (.34, .12), (.25, .21), (.25, .37), (-.13, .37), (-.13, .30), (-.30, .30)]
HEAD = (.05, -.10, 1.60)
FACE = ["                        ", "   ########             ", "  ##      ##            ", "  #   ###  #     ####   ", "  #  ##### #    ##  ##  ", "  #  ##### #    # ## #  ",
        "  #   ###  #    #    #  ", "  ##      ##     ####   ", "   ########             ", "                        ", "      ##     ##    ##   ", "     #  #   #  #  #     ",
        "    #    # #    ##      ", "   #      #             ", "                        "]


def build():
    m = k.Model("rev0", "character")
    body = m.part("body", (0, 0, .62), pose=LEAN)
    body.add(_boards(), _front(), _rear(), _frame(), _bodges())
    _head(m)
    _big_arm(m)
    _small_arm(m)
    _legs(m)
    _tag(m)
    m.marker("fx_cast", LEAN((.86, -.45, 1.42)))
    m.marker("fx_hit", LEAN((0, -.12, 1.0)))
    return m


def _boards():
    """Two boards on brass standoffs. They were not meant for each other."""
    g = k.pcb(.64, .73, .018, "pcb_green", BOARD, 22, 6, 7, holes=False).at(0, -.05, ZC)
    g += k.pcb(.50, .50, .016, "pcb_navy", None, 12, 0, 3).at(.03, .12, ZC - .04)
    for x, z in ((-.18, .16), (.24, .16), (-.18, -.25), (.24, -.25)):
        g += k.cyl(.016, .155, .002, 6, "brass").stand("front").at(x, .105, ZC + z) + k.screw(.017, "brass").at(x, -.068, ZC + z)
        g += k.screw(.015, "steel").face("back").at(x, .122, ZC + z)
    return g


def _front():
    y = -.068
    g = k.chip_dip(20, .24, .11, .045, "graphite", "steel", "SAMPLE").stand("front").at(-.10, y, ZC + .12)
    g += k.slab(k.rect2(.17, .17, .010, 2), .022, .005, [k.rect2(.10, .10, .006, 1)], 1, "graphite", False).at(.14, y, ZC - .03) + k.quad(.09, .09, "toner").at(.14, y, ZC - .03)
    g += k.Geo.join(k.box(.006, .010, .006, 0, 1, "gold_pin").at(.14 - .072 + i * .018, y - .024, ZC - .03 + s * .067) for i in range(9) for s in (1, -1))
    g += k.print_text("TBD", .045, "label").at(.14, y - .001, ZC - .03)
    g += k.capacitor(.042, .13, "magenta", bulge=.5, seg=14).stand("front").at(-.20, y, ZC - .06) + k.capacitor(.030, .10, "graphite", seg=12).stand("front").at(-.20, y, ZC - .17)
    g += k.sevenseg("0", .10, "led_red").at(-.075, y, ZC - .12) + k.row(k.resistor(.07, .011), 4, (0, 0, .034)).stand("front").at(.045, y, ZC - .25)
    g += k.pin_header(6, 2, .024, .07).stand("front").at(.20, y, ZC + .22)
    g += k.print_text("REV 0", .062, "label").at(-.18, y - .001, ZC + .255) + k.label(.13, .12, "LEGS?", mat="yellowed", lines=2).ry(-9).at(.255, y - .002, ZC - .21)
    return g + k.Geo.join(k.led(.012, mm).at(-.03 + i * .04, y, ZC + .255) for i, mm in enumerate(("led_red", "led_amber", "led_red")))


def _rear():
    """The side with the evidence on it: batteries, tape and solder."""
    g = k.box(.34, .21, .05, .010, 2, "graphite").stand("front").at(0, -.025, -.06)
    for i, z in enumerate((-.112, -.060, -.008)):
        cell = k.cyl(.024, .27, .004, 14, ("magenta", "yellowed", "magenta")[i]) + k.cyl(.024, .05, .003, 14, "brass").at(0, 0, .225) + k.cyl(.009, .012, .002, 8, "steel").at(0, 0, .272)
        g += (cell if i % 2 else cell.rot(y=180).at(0, 0, .28)).stand("left").at(-.14, -.062, z)
    g += k.tape_strip(.07, .27, "cloth_dark", 5).ry(4).at(.07, -.088, -.06)
    g += k.label(.19, .12, "DO NOT SHIP", ink="oxblood", bar="orange", lines=1).ry(6).at(-.10, 0, .135)
    g += k.chip_qfp(.10, 7, .02).stand("front").at(.13, 0, .14) + k.jack(.022, "teal").at(.20, 0, -.20) + k.jack(.022, "magenta").at(.14, 0, -.20)
    return g.face("back").at(.03, .12, ZC - .02)


def _frame():
    """Aluminium extrusion on the sides they had extrusion for."""
    def rail(a, b, up=(0, -1, 0)):
        return k.segment(a, b, .021, .021, "steel", "box", up)
    g = rail((-.335, .03, .56), (-.335, .03, 1.36)) + rail((-.37, .03, .575), (.40, .03, .575)) + rail((.37, .03, .56), (.37, .03, .98))
    g += k.Geo.join(k.box(.09, .012, .09, .003, 1, "dark_steel", taper=(.25, 1), shift=(-.033 * s, 0)).at(s * .29, .0, .635) + k.bolt(.010, .010).at(s * .31, -.006, .625) for s in (1, -1))
    for z in (.70, 1.18):
        g += k.box(.06, .10, .022, .004, 1, "yellowed").at(-.31, -.01, z)
    g += k.box(.05, .10, .022, .004, 1, "magenta").at(.345, -.01, .80)
    return g + k.tape_strip(.075, .06, "magenta", 3).at(-.335, .008, 1.02) + k.box(.055, .05, .055, .004, 1, "magenta").at(-.335, .03, 1.02)


def _bodges():
    """Blue, because that was the wire they had. Then they had pink."""
    def arc(a, b, out, mat, r=.0105):
        return k.cable(a, b, r, a_dir=out[0], b_dir=out[1], mat=mat, seg=7, n=14) + k.solder_blob(.018).stand("front" if a[1] < 0 else "back").at(*a) + k.solder_blob(.018).stand("front" if b[1] < 0 else "back").at(*b)
    f, b = -.069, .121
    g = arc((-.22, f, ZC + .20), (.10, f, ZC - .10), ((-.16, -.34, .10), (.05, -.30, .02)), "teal")
    g += arc((-.25, f, ZC + .02), (.02, f, ZC - .31), ((-.14, -.26, -.10), (.02, -.24, -.08)), "teal")
    g += arc((.29, f, ZC + .06), (.08, f, ZC + .30), ((.24, -.20, .10), (.02, -.26, .10)), "magenta")
    g += arc((.29, f, ZC - .10), (-.02, b, ZC + .16), ((.34, -.10, .16), (.12, .30, .22)), "teal")
    g += arc((-.16, b, ZC + .12), (.20, b, ZC - .24), ((-.22, .30, .02), (.20, .34, .02)), "teal")
    return g + arc((-.10, b, ZC - .25), (.24, b, ZC + .15), ((-.10, .30, .10), (.26, .26, .04)), "magenta")


def _head(m):
    """A picture tube with nothing on. Best seen from the side, where you can count the reasons not to touch it."""
    neck = (.03, .03, 1.33)
    head = m.part("head", neck, "body", pose=LEAN)
    head.add(k.box(.10, .012, .20, .004, 1, "steel").at(.05, .03, 1.36), k.bolt(.013, .012).at(.03, .022, 1.31), k.bolt(.013, .012).at(.07, .022, 1.31))
    head.add(k.spring(.030, .10, 5, .006, "steel", 9).at(.05, .02, 1.40), k.box(.16, .16, .016, .004, 1, "dark_steel").at(.05, .01, 1.455))
    t = lambda q: q.rot(x=4, y=11).at(*HEAD)  # noqa: E731
    w, h = .46, .38
    secs = [(k.rect2(w, h, .05, 5), .0), (k.rect2(w * .99, h * .99, .06, 5), -.07), (k.rect2(w * .70, h * .70, .08, 5), -.17), (k.rect2(w * .34, h * .36, .06, 5), -.25), (k.rect2(.09, .09, .044, 5), -.29)]
    g = k.loft(secs, "graphite", sharp=40).stand("front")
    g += k.slab(k.rect2(w * 1.035, h * 1.04, .055, 5), .035, .007, [k.rect2(w * .90, h * .88, .05, 5)], 1, "steel", False).at(0, .025, 0)
    for sx in (1, -1):
        for sz in (1, -1):
            ear = k.slab(k.rect2(.07, .05, .016, 3), .006, .001, [k.circle2(.011, 8, .012)], 1, "steel").at(.02, 0, 0)
            g += (ear if sx > 0 else ear.mirror()).ry(-35 * sx * sz).at(sx * w * .52, .015, sz * h * .50)
    g += k.torus(.095, .034, 20, 7, "copper").rot(x=90).at(0, .225, 0) + k.ring(k.box(.012, .075, .080, .003, 1, "graphite").at(.095, 0, 0), 6, "y").at(0, .225, 0)
    g += k.cyl(.042, .17, .008, 16, "smoke").stand("back").at(0, .26, 0) + k.cyl(.050, .035, .005, 14, "bone").stand("back").at(0, .41, 0)
    g += k.pcb(.15, .15, .012, "pcb_green", None, 4, 0, 2, holes=False).at(0, .455, 0) + k.dome(.035, .028, 12, 3, "oxblood", False).stand("top").at(.10, .11, h * .40)
    g += k.poly([(-.10, -.03), (.10, -.03), (0, .10)], "yellowed").face("top").rot(x=-20).at(-.07, .085, h * .487) + k.print_text("!", .09).face("top").rot(x=-20).at(-.07, .083, h * .489)
    head.add(t(g))
    head.add(k.bundle(t(k.Geo([*k.box(.01, .01, .01).at(-.03, .46, -.05).pieces])).bounds()[0], (-.05, .12, 1.14), ("oxblood", "teal", "yellowed", "magenta"), .008, .03, a_dir=(0, .10, -.10), b_dir=(-.02, .16, .10)))
    head.add(k.cable(tuple(t(k.box(.01, .01, .01).at(.10, .10, h * .47)).bounds()[0]), (.20, .11, 1.12), .012, a_dir=(.20, .10, .16), b_dir=(.22, .12, .14), mat="oxblood", n=14))
    scr = m.part("screen_face", HEAD, "head", pose=LEAN)
    scr.add(t(k.screen_glass(w * .93, h * .92, .03, "screen_amber", 10, .16).at(0, .008, 0)))
    m.face("screen_face", FACE, "screen_amber")


def _big_arm(m):
    """Salvaged from an industrial arm. It has its own opinions about lunch."""
    sh, el, wr = (.36, .02, 1.00), (.72, .06, .88), (.86, -.27, 1.06)
    p = m.part("arm_L", sh, "body", pose=LEAN)
    p.add(k.joint(.075, .15, "graphite", "brass", "y").at(*sh), k.segment(sh, el, .062, .058, "yellowed", "box"), k.joint(.075, .15, "graphite", "brass", "y").at(*el))
    p.add(k.segment(el, wr, .055, .05, "yellowed", "piston"), k.hazard(.13, .05).rot(y=15).at(.54, -.040, .945), k.cyl(.075, .045, .01, 18, "dark_steel").aim((.14, -.33, .18)).at(.855, -.258, 1.053))
    p.add(k.pincer(.40, .25, "magenta", "steel", 34).rot(z=8).aim((-.05, -.35, .85)).at(.862, -.275, 1.075))
    p.add(k.cable((.38, .11, 1.02), (.83, -.19, 1.04), .013, a_dir=(.12, .10, .26), b_dir=(.02, .16, .20), mat="rubber", n=12))


def _small_arm(m):
    """This one is a desk-lamp neck and a crocodile clip."""
    sh, wr = (-.35, .02, 1.20), (-.66, -.26, 1.18)
    p = m.part("arm_R", sh, "body", pose=LEAN)
    p.add(k.cyl(.034, .03, .006, 14, "graphite").stand("right").at(-.355, .03, 1.20), k.gooseneck([sh, (-.52, .02, 1.12), (-.68, -.06, 1.02), (-.72, -.18, 1.08), wr], .019, "steel", 22, 5))
    p.add(k.clamp(.20, "teal", "steel", 24).rot(z=30).aim((.20, -.25, 1)).at(*wr))


def _legs(m):
    """A bar-stool leg and an office-chair castor. Together they are nearly the same length."""
    hip, kn, an = (.22, .02, .58), (.27, -.10, .34), (.25, .02, .09)
    l = m.part("leg_L", hip)
    l.add(k.limb([hip, kn, an], .055, .86, "putty", "graphite", "brass", ("box", "piston"), last=True), k.foot(.19, .27, .09, "oxblood", "bone").at(.25, .02, 0))
    l.add(k.Geo.join(k.box(.09, .012, .012, .003, 1, "bone").rot(x=20).at(.25, -.045 - i * .03, .092 - i * .004) for i in range(2)))
    hip = (-.22, .02, .58)
    r = m.part("leg_R", hip)
    r.add(k.cyl(.040, .08, .008, 14, "graphite").at(-.22, .02, .52), k.cyl(.024, .34, .003, 12, "steel").at(-.22, .02, .20), k.spring(.045, .17, 6, .008, "dark_steel", 10).at(-.22, .02, .35))
    r.add(k.cyl(.050, .02, .004, 14, "dark_steel").at(-.22, .02, .335), k.caster(.22, .085).rot(z=-25).at(-.22, .02, 0), k.tape_strip(.052, .06, "magenta", 7).at(-.22, -.005, .27), k.box(.054, .054, .06, .01, 1, "magenta").at(-.22, .02, .27))


def _tag(m):
    """Goods-inward tag, still tied on."""
    piv = (-.335, -.0, .60)
    p = m.part("cable_tag", piv, "body", pose=LEAN)
    p.add(k.tube([piv, (-.37, -.05, .54), (-.375, -.06, .47)], .004, 5, "bone", 4))
    o = [(-.055, -.10), (.055, -.10), (.055, .045), (.025, .075), (-.025, .075), (-.055, .045)]
    tag = k.slab(o, .004, .001, [k.circle2(.009, 8, 0, .052)], 1, "card_stock") + k.print_text("NOT", .038, "oxblood").at(0, -.004, .005) + k.print_text("FOR SALE", .021, "oxblood").at(0, -.004, -.035)
    p.add(tag.rot(y=7).at(-.375, -.058, .42))
