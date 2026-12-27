"""SPOOL card scenes: tape, paper and overdue books."""
import math

from art.rs_props import bendable, bolt, book, cassette, pencil, shards, sheet, streak, turn_arrow
from cardkit import card, creature, k


@card("spool_strike", back="burst", az=-24, el=13, fit=.92, lens=40, light="drama")
def date_stamp():
    """A date stamp coming down on somebody's record card."""
    record = k.slab(k.rect2(1.5, 1.0, .03, 2), .03, .004, mat="paper").face("top").at(0, 0, 0)
    record += (k.print_text("LATE", .34, "oxblood").at(-.38, 0, -.28) + k.Geo.join(k.quad(1.3, .012, "graphite", 0, z) for z in (.36, .24, .12))).face("top").at(0, 0, .03)
    knob = k.lathe([(.10, 0), (.085, .10), (.075, .28), (.12, .42), (.17, .54), (.17, .66), (.10, .75), (0, .77)], 28, "oxblood")
    frame = k.box(.80, .40, .10, .02, 2, "graphite").at(0, 0, .70) + k.Geo.join(k.box(.07, .36, .60, .015, 2, "steel").at(s * .36, 0, .40) for s in (1, -1))
    bands = k.Geo.join(k.cyl(.185, .115, .006, 28, "bone").stand("left").at(-.32 + i * .128, 0, .36) for i in range(5))
    bands += k.Geo.join(k.print_text(c, .20, "graphite", lift=.004).at(-.262 + i * .128, -.185, .36) for i, c in enumerate("24DEC"))
    foot = k.box(.86, .44, .07, .015, 2, "putty_dark").at(0, 0, .13) + k.box(.78, .38, .08, .01, 1, "rubber").at(0, 0, .06)
    stamp = (knob.at(0, 0, .74) + frame + bands + foot).rot(x=-6, y=13).at(.22, .04, .26)
    lines = k.Geo.join(streak((x, .1, 1.05 + q), (x - .10, .1, 1.62 + q), .022) for x, q in ((-.40, .0), (-.22, .15), (.92, -.25)))
    return [record, stamp, lines, shards((.2, -.1, .08), .8, 9, .06, 4, "oxblood", .8, .75)]


@card("spool_block", back="split", az=-18, el=3, fit=.92, lens=45, light="catalogue")
def dust_jacket():
    """A large book in a good tweed jacket."""
    d, f = .36, -.18
    tome = k.box(1.06, d * .8, 1.24, .02, 1, "paper").at(0, .01, .68) + k.box(1.12, .04, 1.32, .015, 2, "bone").at(0, f + .02, .68) + k.box(1.12, .04, 1.32, .015, 2, "bone").at(0, -f - .02, .68)
    tome += k.print_text("VOL. 3", .16).at(.0, f, 1.20)
    y = f - .012
    coat = k.slab([(-.62, 0), (.62, 0), (.64, .98), (.34, 1.12), (.0, .42), (-.34, 1.12), (-.64, .98)], .07, .02, mat="teal").at(0, y, .02)
    coat += k.box(.08, d + .1, .98, .03, 2, "teal").at(.61, 0, .50) + k.box(.08, d + .1, .98, .03, 2, "teal").at(-.61, 0, .50)
    lapel = k.slab([(.0, .42), (.10, .40), (.36, .74), (.26, .80), (.44, .92), (.34, 1.13)], .035, .01, mat="graphite")
    coat += lapel.both().at(0, y - .07, .02) + k.quad(.012, .42, "graphite", 0, .22, .002).at(0, y - .07, .02)
    coat += k.Geo.join(k.dome(.045, .03, 16, 4, "brass").stand("front").at(.07, y - .07, z) for z in (.33, .14))
    coat += k.slab(k.rect2(.24, .05, .01, 1), .02, .004, mat="graphite").at(.38, y - .07, .60) + k.slab([(-.08, 0), (.08, 0), (.05, .13), (.0, .06), (-.05, .12)], .012, .002, mat="orange").at(.38, y - .065, .62)
    tie = k.slab([(-.05, 0), (.05, 0), (.04, -.08), (.09, -.40), (0, -.50), (-.09, -.40), (-.04, -.08)], .03, .008, mat="oxblood").at(0, f, .98)
    sleeve = k.limb([(-.64, -.02, .92), (-.92, -.10, .60), (-.60, -.30, .42)], .10, .9, "teal", "teal", "teal") + k.hand(.20, "fist", "bone", "graphite").aim((.9, -.3, -.25)).at(-.60, -.30, .42)
    sleeve += k.limb([(.64, -.02, .92), (.92, -.10, .60), (.60, -.30, .42)], .10, .9, "teal", "teal", "teal") + k.hand(.20, "fist", "bone", "graphite").mirror().aim((-.9, -.3, -.25)).at(.60, -.30, .42)
    return [tome + tie, coat, sleeve]


@card("spool_sig1", back="stripes", az=20, el=6, fit=1.0, lens=45, light="drama")
def antistatic_sleeve():
    """The bag protects the board. Nothing protects the finger."""
    board = k.pcb(.86, .9, .03, traces=12, parts=3, seed=8).at(0, .015, .86) + k.chip_qfp(.26, 8, .05).stand("front").at(-.14, -.015, 1.10) + k.capacitor(.05, .14, "teal").stand("front").at(.24, -.015, 1.16)
    board += k.capacitor(.05, .14, "teal").stand("front").at(.24, -.015, 1.02)
    bag = k.loft([([(x, y) for x, y in k.rect2(w, d, d * .49, 4)], (0, 0, z)) for z, w, d in ((0, 1.02, .05), (.05, 1.06, .10), (.25, 1.06, .20), (.55, 1.08, .20), (.80, 1.10, .16), (.92, 1.14, .19))], "steel").subdivide(2)
    bag = k.lumpy(bag, .022, 5, 3) + k.box(1.10, .06, .05, .01, 1, "steel").at(0, 0, .01)
    mark = k.slab([(-.23, -.18), (.23, -.18), (0, .22)], .008, .002, mat="yellowed") + k.print_text("!", .24, "graphite", lift=.010).at(0, 0, -.04)
    pouch = (board + bag + mark.at(-.10, -.125, .42)).rot(y=-10).at(-.28, 0, .06)
    hand = k.hand(.44, "point", "bone", "graphite") + k.cyl(.19, .12, .03, 18, "graphite").at(0, 0, -.12) + k.cyl(.13, .5, .02, 16, "teal").at(0, 0, -.58)
    hand = hand.mirror().rz(-90).aim((-.95, 0, -.22)).at(1.30, -.14, .84)
    zap = bolt(.60, .52, .07, "led_amber").rot(y=66).at(.16, -.22, .54)
    return [pouch, hand, zap, shards((.32, -.2, .62), .34, 7, .05, 6, "bone", .4, .6)]


@card("spool_sig2", back="rings", az=-18, el=8, fit=.94, lens=45, light="drama")
def rewind():
    """A cassette, a pencil, and some patience."""
    w = 1.3
    tape = cassette(w, "bone", "")
    stick = pencil(1.5, .066, "orange").at(0, 0, -.42).aim((.62, -1, .50)).at(w * .21, 0, w * .02)
    arrow = turn_arrow(.30, 60, 236, .040, "oxblood", .04).at(w * .21, -.14, w * .02)
    loop = [(-.36, 0, -.40), (-.44, -.05, -.66), (-.10, -.22, -.72), (.12, -.30, -.52), (.42, -.24, -.66), (.80, -.1, -.52), (.98, -.05, -.70)]
    ribbon = k.sweep(k.rect2(.012, .12), k.curve_pts(loop, 7), "oxblood", up=(0, 1, 0))
    return [(tape + stick + arrow + ribbon).rot(y=11, x=-8).at(0, 0, .95)]


@card("read_head", back="sun", az=20, el=-6, fit=.30, lens=42, light="drama", target=(.04, -.1, 1.43))
def read_head():
    """SPOOL, looking at you over the top of the glasses."""
    return [creature("spool")]


@card("carbon_copy", back="split", az=22, el=25, fit=1.0, lens=42, light="drama")
def carbon_copy():
    """Press hard. Harder than that."""
    def dent(co):
        out = co.copy()
        far = ((co[:, 0] / .16) ** 2 + (co[:, 1] / .16) ** 2)
        out[:, 2] = co[:, 2] - .15 / (1 + far) + .10 * co[:, 0] ** 2
        return out
    pages = []
    for i, (mat, z) in enumerate((("paper", .92), ("orange", .62), ("yellowed", .32))):
        rows = k.Geo.join(k.quad(.5, .035, "graphite", -.32, -.38 + r * .11, .004) for r in range(7)) + k.quad(1.2, .10, "oxblood", 0, .44, .004)
        page = bendable(1.36, 1.04, mat, .012, 5) + rows.subdivide(3)
        pages.append(page.face("top").warp(dent).rz(-7 * i + 4).at(.03 * i, 0, z))
    pen = k.cyl(.010, .14, 0, 14, "steel", .034) + k.cyl(.036, .18, 0, 20, "brass", .074).at(0, 0, .14) + k.cyl(.075, .62, .01, 20, "graphite").at(0, 0, .32) + k.cyl(.080, .07, .006, 20, "brass").at(0, 0, .52)
    pen += k.cyl(.03, .10, .01, 12, "steel").at(0, 0, .94) + k.box(.035, .02, .40, .006, 1, "steel").at(0, -.095, .72)
    pen = pen.scale(1.25).rot(x=6, y=17).at(-.03, 0, .06)
    rips = k.Geo.join(shards((0, 0, z - .06), .22, 6, .06, n, m, .9, .6) for n, (z, m) in enumerate(((.90, "paper"), (.60, "orange"), (.30, "yellowed"))))
    return pages + [pen, rips]


@card("card_catalogue", back="flat", az=-28, el=19, fit=.84, lens=28, light="drama")
def card_catalogue():
    """One drawer, pulled out further than a drawer should go."""
    front = k.box(1.7, .5, 1.3, .03, 2, "card_stock").at(0, .25, .65)
    plate = k.slab(k.rect2(.50, .36, .02, 2), .035, .010, mat="sepia", back=False)
    tag = k.slab(k.rect2(.26, .13, .01, 1), .012, .003, mat="brass", back=False).at(0, -.035, .06) + k.quad(.22, .09, "label", 0, .06, .050) + k.dome(.035, .04, 14, 4, "brass").stand("front").at(0, -.035, -.08)
    for c in range(3):
        for r in range(3):
            if (c, r) != (1, 1):
                front += (plate + tag).at((c - 1) * .55, 0, .23 + r * .42)
    front += k.quad(.48, .34, "toner", 0, .65, .002)
    l = 1.35
    tray = k.box(.46, l, .03, .008, 1, "card_stock").at(0, -l / 2, .50) + k.Geo.join(k.box(.03, l, .24, .008, 1, "card_stock").at(s * .225, -l / 2, .61) for s in (1, -1))
    tray += (plate + tag + k.print_text("REGRET", .055, lift=.052).at(0, 0, .06)).at(0, -l, .65)
    cards = []
    for i in range(17):
        tab = i % 4 == 1
        c = k.slab([(-.19, 0), (.19, 0), (.19, .30), (.05 + .04 * (i % 3), .30), (.05 + .04 * (i % 3), .37 if tab else .30), (-.12, .37 if tab else .30), (-.12, .30), (-.19, .30)], .014, 0, mat="orange" if tab else ("paper", "bone")[i % 2])
        cards.append(c.rx(-10 + 5 * (i % 3)).at(0, -l + .10 + i * .073, .52 + .02 * (i % 2)))
    loose = k.Geo.join(sheet(.40, .28, rows=3, seed=n).rot(*r).at(*p) for n, (r, p) in enumerate((((-30, 20, 24), (-.26, -.95, 1.22)), ((-14, -32, -10), (.30, -.62, 1.36)))))
    return [front, tray, k.Geo.join(cards), loose]


@card("interlibrary_loan", back="sun", az=14, el=5, fit=1.02, lens=45, light="daylight")
def interlibrary_loan():
    """Post by snail, with a tape reel for a shell."""
    body = [((-.95 + i * .14, 0, .07 + .018 * i), .07 + .011 * i) for i in range(8)] + [((.18, 0, .17), .16), ((.38, 0, .19), .165), ((.56, 0, .28), .15), ((.68, 0, .42), .135), ((.76, 0, .56), .14), ((.82, -.01, .66), .15)]
    snail = k.blob(body, .022, "bone", 3)
    eyes = k.Geo()
    for y, x, z in ((-.09, .98, 1.02), (.08, .80, 1.06)):
        eyes += k.gooseneck([(.80, y, .74), (.84 if y < 0 else .78, y, .88), (x, y, z - .06)], .026, "bone", 8)
        eyes += k.sphere(.085, 18, 12, "graphite").at(x, y, z) + k.disc(.045, "led_amber", 14, .087).rot(z=18).at(x, y, z)
    smile = k.tube([(.86, -.145, .60), (.90, -.135, .57), (.95, -.09, .585)], .012, 6, "graphite", 3)
    shell = k.tape_reel(.52, .24, .8, "putty", "oxblood").at(-.08, .12, .66)
    parcel = book(.20, .78, .56, "teal", None).rot(y=90).rz(90).rot(y=-9).at(-.38, 0, 1.24)
    string = k.Geo.join(k.box(.024, .60, .24, .006, 1, "bone").rot(y=-9).at(x, 0, z) for x, z in ((-.28, 1.27), (.18, 1.33)))
    slip = (k.label(.36, .20, "6-8 WKS", lines=0) + k.quad(.36, .20, "label").face("back")).rot(y=10).at(.50, -.42, 1.10) + k.tube([(.18, -.32, 1.22), (.30, -.42, 1.26), (.37, -.42, 1.17)], .008, 5, "graphite", 3)
    trail = k.sweep(k.rect2(.24, .012), k.curve_pts([(-.9, 0, .012), (-1.10, .02, .012), (-1.35, .10, .012)], 4), "oxblood", up=(0, 0, 1))
    return [snail, eyes + smile, shell, parcel + string + slip, trail]


@card("overdue_notice", back="stripes", az=-24, el=1, fit=.93, lens=32, light="drama")
def overdue_notice():
    """The fine is now larger than the building."""
    lib = k.Geo.join(k.box(1.02 - .07 * i, .66 - .07 * i, .05, .008, 1, "bone").at(0, 0, .025 + .05 * i) for i in range(3))
    lib += k.box(.72, .40, .40, .01, 1, "putty").at(0, .03, .34) + k.quad(.14, .26, "toner", 0, .28).at(0, -.17, 0)
    column = k.cyl(.038, .34, .006, 14, "bone") + k.box(.10, .10, .035, .006, 1, "bone").at(0, 0, .36)
    lib += k.Geo.join(column.at(x, -.22, .15) for x in (-.33, -.13, .13, .33)) + k.box(.86, .54, .07, .008, 1, "bone").at(0, 0, .56)
    lib += k.slab([(-.47, 0), (.47, 0), (0, .22)], .54, .01, mat="bone").at(0, .27, .59) + k.print_text("LIBRARY", .06).at(0, -.27, .56)
    page = bendable(1.7, 1.55, "paper", .03, 8)
    page += k.quad(1.68, .42, "oxblood", 0, .53, .022).subdivide(8) + k.print_text("OVERDUE", .31, "paper", lift=.040).at(0, 0, .53)
    page += k.Geo.join(k.quad(q, .045, "graphite", -.72 + q / 2, .20 - .13 * i, .022) + k.quad(.24, .045, "graphite", .58, .20 - .13 * i, .022) for i, q in enumerate((.8, .6)))
    page += k.print_text("$ 9,999,999", .25, "oxblood", lift=.022).at(0, 0, -.20)

    def curl(co):
        out = co.copy()
        t = ((co[:, 2] + .1) / .9).clip(0, 1)
        out[:, 1] = co[:, 1] - .42 * t ** 2
        return out
    page = page.warp(curl).rot(x=7).at(0, .62, 1.10)
    return [lib.scale(1.05).at(.10, -.35, 0), page]


@card("degausser", back="rings", az=12, el=7, fit=.93, lens=45, light="drama")
def degausser():
    """A horseshoe magnet with no respect for anybody's memories."""
    arc = [(.44 * math.cos(math.radians(a)), 0, .44 * math.sin(math.radians(a))) for a in range(90, 271, 12)]
    magnet = k.sweep(k.rect2(.27, .30, .04, 2), [(.42, 0, .44), (.2, 0, .44)] + arc + [(.2, 0, -.44), (.42, 0, -.44)], "oxblood", up=(0, 1, 0))
    magnet += k.Geo.join(k.box(.26, .31, .28, .02, 2, "bone").at(.54, 0, s * .44) for s in (1, -1))
    magnet = magnet.mirror().rot(y=14).at(.62, 0, .82)
    tape = cassette(.86, "bone", "1987").rot(x=-10, y=-20, z=12).at(-.52, -.12, 1.16)
    tail = k.sweep(k.rect2(.010, .07), k.curve_pts([(-.36, -.14, .92), (-.22, -.2, .80), (-.10, -.16, .94), (.04, -.14, .80), (.22, -.1, .88)], 7), "oxblood", up=(0, 1, 0))
    watch = k.cyl(.15, .06, .015, 24, "steel").stand("front") + k.disc(.12, "label", 24, .062) + (k.quad(.018, .09, "graphite", 0, .04, .066) + k.quad(.016, .07, "graphite", 0, .03, .066).ry(110))
    strap = k.sweep(k.rect2(.14, .02), k.curve_pts([(0, -.02, .14), (.02, .02, .30), (-.02, .10, .44)], 5), "graphite", up=(1, 0, 0)) + k.sweep(k.rect2(.14, .02), k.curve_pts([(0, -.02, -.14), (-.02, .04, -.30), (.03, .14, -.42)], 5), "graphite", up=(1, 0, 0))
    toy = k.wheel(.075, .05).rz(90)
    car = k.hull([(-.24, y, z) for y in (-.11, .11) for z in (0, .11)] + [(.24, y, z) for y in (-.11, .11) for z in (0, .10)], .02, 2, "orange") + k.hull([(-.13, y, .11) for y in (-.09, .09)] + [(.13, y, .11) for y in (-.09, .09)] + [(-.08, y, .23) for y in (-.08, .08)] + [(.07, y, .23) for y in (-.08, .08)], .015, 2, "bone")
    car += k.Geo.join(toy.at(x, y, 0) for x in (-.14, .14) for y in (-.12, .12))
    return [magnet, tape + tail, (watch + strap).scale(1.45).rot(y=62, x=-14).at(-.34, -.20, .30), car.scale(1.35).rot(y=-24, z=-14).at(-1.02, -.1, .52)]


def bit(value, s=.25):
    """One bit, as a building block."""
    return k.box(s, s, s, s * .12, 3, "bone").at(0, 0, s / 2) + k.print_text(value, s * .8, "graphite", lift=.004).at(0, -s / 2, s / 2)


@card("parity_check", back="split", az=-20, el=5, fit=1.0, lens=45, light="catalogue")
def parity_check():
    """The same two bits on both sides. The scale disagrees."""
    post = k.cyl(.36, .07, .02, 32, "graphite") + k.cyl(.27, .05, .015, 32, "teal").at(0, 0, .07) + k.cyl(.05, 1.16, .008, 18, "brass").at(0, 0, .1) + k.sphere(.08, 18, 12, "brass").at(0, 0, 1.30)
    tilt = 15
    beam = k.slab([(-.80, -.02), (-.74, -.045), (0, -.07), (.74, -.045), (.80, -.02), (.74, .02), (0, .07), (-.74, .02)], .07, .01, mat="bone").at(0, -.02, 0)
    beam += k.cyl(.10, .16, .01, 24, "steel").stand("front").at(0, .05, 0) + k.slab([(-.02, 0), (.02, 0), (0, .34)], .02, .003, mat="oxblood").at(0, -.09, .02)
    scale = beam.rot(y=tilt).at(0, 0, 1.20)
    pans = k.Geo()
    for s in (1, -1):
        x, z = s * .77 * math.cos(math.radians(tilt)), 1.20 - s * .77 * math.sin(math.radians(tilt))
        pans += k.lathe([(0, -.05), (.20, -.045), (.36, .02), (.37, .035), (.34, .035), (.19, -.02), (0, -.025)], 32, "teal").at(x, 0, z - .62)
        pans += k.Geo.join(k.tube([(x, 0, z), (x + .34 * math.cos(a), .34 * math.sin(a), z - .59)], .009, 5, "graphite", 0) for a in (math.radians(q) for q in (200, 320, 90)))
        pans += bit("1").rz(8).at(x - .13, -.04, z - .64) + bit("0").rz(-6).at(x + .14, -.03, z - .64)
    return [post, scale, pans]


@card("microfilm", back="grid", az=-14, el=8, fit=.95, lens=45, light="daylight")
def microfilm():
    """A whole century, and a lens that makes it bigger but not clearer."""
    def strip(path, width=.34, step=.30):
        pts = k.curve_pts(path, 10)
        g = k.sweep(k.rect2(.012, width), pts, "graphite", up=(0, 1, 0))
        out, run = [g], 0.0
        for a, b in zip(pts, pts[1:]):
            run += math.dist(a, b)
            if run < step * .5:
                continue
            run -= step * .5
            d = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
            turn = math.degrees(math.atan2(d[2], d[0]))
            flat = k.quad(step * .34, width * .60, "label", 0, 0, .009).face("top") + k.Geo.join(k.quad(.035, .035, "label", 0, s * width * .41, .009).face("top") for s in (1, -1))
            out.append((flat + flat.rot(x=180)).rot(y=-turn).at(*a))
        return k.Geo.join(out)
    film = strip([(-1.15, .1, .12), (-.8, .1, .05), (-.45, .1, .22), (-.42, .1, .66), (-.8, .1, .86), (-1.05, .1, .56), (-.72, .1, .30), (-.1, .1, .16), (.6, .1, .10), (1.15, .1, .32)])
    can = k.cyl(.27, .44, .02, 30, "teal").stand("front").at(-.76, .32, .58)
    glass = k.ringcyl(.50, .43, .10, .02, 44, "bone").stand("front") + k.disc(.44, "frost", 44, .03)
    glass += (k.quad(.62, .50, "graphite", 0, 0, .036) + k.quad(.54, .42, "label", 0, 0, .040)).at(0, 0, 0)
    glass += k.Geo.join(k.quad(w, h, "graphite", x, -.21 + h / 2, .044) for x, w, h in ((-.20, .10, .16), (-.09, .08, .28), (.02, .11, .20), (.13, .07, .34), (.22, .08, .12)))
    glass += k.cyl(.05, .10, .008, 16, "brass").rot(x=180).at(0, -.05, -.50) + k.cyl(.075, .62, .03, 20, "graphite").rot(x=180).at(0, -.05, -.58)
    return [film, glass.rot(y=-38, x=-6).at(.40, -.42, .96)]


@card("reshelving", back="burst", az=18, el=5, fit=.95, lens=38, light="drama")
def reshelving():
    """Everything has a place, including the small monitor that was in the way."""
    shelf = k.box(2.3, .74, .10, .015, 2, "sepia").at(0, .05, .05) + k.box(.10, .74, 1.42, .015, 2, "sepia").at(-1.10, .05, .74)
    squash = k.crt(1.0, .86, .5, "putty", controls=False).scale(.54, .8, 1.04)
    face = k.Geo.join(k.quad(.10, .18, "led_amber", s * .10, .09) for s in (1, -1)) + k.Geo.join(k.quad(.055, .035, "led_amber", -.11 + .055 * i, -.13 + .035 * (i % 2)) for i in range(5))
    victim = (squash + face.at(0, -.034, .03)).at(-.13, -.30, .56)
    left = book(.26, .62, 1.12, "oxblood", "A-D").at(-.92, 0, .10) + book(.30, .66, .98, "graphite", "E-H").at(-.63, 0, .10)
    right = book(.28, .66, 1.16, "bone", "J-M").at(.30, -.02, .10) + book(.24, .62, 1.0, "oxblood", "N-P").rot(y=-3).at(.59, 0, .11)
    push = k.hand(.52, "fist", "teal", "graphite") + k.cyl(.23, .16, .03, 20, "graphite").at(0, 0, -.16) + k.cyl(.15, .6, .02, 18, "steel").at(0, 0, -.74)
    push = push.rz(90).aim((-1, 0, -.05)).at(1.24, -.05, .68)
    pops = k.Geo.join(streak((-.12 + .30 * math.cos(a), -.4, 1.06 + .14 * math.sin(a)), (-.12 + .62 * math.cos(a), -.45, 1.12 + .50 * math.sin(a)), .024) for a in (.7, 1.2, 1.75, 2.35))
    return [shelf, victim, left + right, push, pops]
