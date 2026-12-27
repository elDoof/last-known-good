"""SPOOL card scenes, second half: machines that copy, keep and destroy."""
import math

from art.rs_props import ball_paper, book, cart, shards, sheet, smoke, streak, turn_arrow
from cardkit import card, k


@card("autoloader", back="grid", az=-20, el=3, fit=.93, lens=40, light="drama")
def autoloader():
    """The arm does not check for fingers. It has a glove to show for it."""
    rack = k.box(1.34, .56, .10, .02, 2, "graphite").at(.0, .05, .05)
    rack += k.Geo.join(cart(.17, .46, .40 + .05 * (i % 2), ("graphite", "putty_dark")[i % 2], ("label", "yellowed", "label")[i % 3]).at(x, .05, .10) for i, x in enumerate((-.54, -.34, .34, .54)))
    arm = k.segment((1.02, .16, 1.30), (.66, .06, 1.80), .15, .13, "bone", "box") + k.joint(.17, .34, "graphite", "steel", "y").at(.66, .06, 1.80)
    arm += k.segment((.66, .06, 1.80), (.06, -.04, 1.80), .13, .11, "bone", "box") + k.joint(.14, .28, "graphite", "steel", "y").at(.06, -.04, 1.80) + k.box(.50, .26, .13, .03, 2, "graphite").at(.06, -.04, 1.62)
    jaw = k.box(.08, .20, .40, .02, 2, "steel").at(.20, 0, -.20) + k.box(.12, .22, .13, .02, 1, "rubber").at(.135, 0, -.36)
    arm += jaw.both().at(.06, -.04, 1.57) + k.cable((.98, .24, 1.50), (.12, .10, 1.92), .026, -.30, mat="rubber")
    glove = k.hand(.62, "point", "orange", "graphite") + k.lathe([(.25, -.26), (.28, -.23), (.23, .05)], 22, "graphite")
    glove = glove.at(-.22, 0, -1.02).rot(y=9).at(.09, -.06, 1.50)
    drops = k.Geo.join(streak((x, -.1, z), (x * 1.9, -.1, z + .16), .02) for x, z in ((-.40, 1.44), (-.44, 1.24), (.46, 1.20)))
    return [rack, arm, glove, drops]


@card("full_backup", back="flat", az=22, el=-6, fit=.95, lens=26, light="drama")
def full_backup():
    """Started in March. Nobody has been able to stop it since."""
    layers, x, y, z = [], 0.0, 0.0, 0.0
    names = ("MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
    for i, name in enumerate(names):
        h, w = .17 + .03 * (i % 3), .86 - .03 * (i % 4)
        mat = ("putty_dark", "graphite", "bone", "oxblood", "putty")[i % 5]
        tag = k.quad(.46, h * .66, "label", 0, 0, .003) + k.print_text(name, h * .52, lift=.005)
        box = k.box(w, .62, h, .025, 2, mat) + tag.at(-.08, -.31, 0) + k.disc(h * .24, "steel", 14, .006).at(.30, -.31, 0) + tag.face("left").at(w / 2, 0, 0)
        lean = max(i - 4, 0)
        x += .035 * math.sin(i * 2.1) + .020 * lean
        y -= .012 * lean
        layers.append(box.rot(y=lean * 2.6, z=7 * math.sin(i * 1.7)).at(x, y, z + h / 2))
        z += h
    top = k.tape_reel(.27, .12, .8, "bone", "oxblood").rot(x=62, y=24).at(x + .22, y - .10, z + .24)
    loose = k.Geo.join(cart(.12, .30, .34, m).rot(*r).at(*p) for m, r, p in (("graphite", (30, 40, 0), (x + .72, y - .2, z - .34)), ("putty_dark", (-20, 70, 20), (x + .60, y - .1, z - 1.0))))
    return [k.Geo.join(layers), top, loose]


@card("shred_bin", back="stripes", az=-22, el=6, fit=.95, lens=42, light="drama")
def shred_bin():
    """Confidential. Also delicious."""
    head = k.box(1.16, .72, .30, .06, 3, "bone").at(0, 0, 1.12) + k.box(1.10, .70, .16, .04, 2, "bone").at(0, 0, .66)
    maw = k.box(1.02, .50, .34, .02, 1, "toner").at(0, .06, .87)
    fangs = k.teeth(.98, 9, .13, .09, "steel", .25, 3).rot(x=180).at(0, -.30, .985) + k.teeth(.98, 9, .11, .09, "steel", .25, 5).at(0, -.30, .735)
    rolls = k.Geo.join(k.cyl(.06, 1.0, .004, 14, "dark_steel").stand("left").at(-.5, -.10, z) for z in (.93, .80))
    eyes = k.eye_lamps(.40, .105, "led_amber", tilt=20, slit=.35).at(0, -.36, 1.16)
    body = k.box(1.0, .60, .60, .04, 2, "graphite", taper=(1.06, 1.06)).at(0, 0, .30)
    memo = sheet(.66, .74, "paper", "SECRET", 4).rot(x=14, y=-7).at(.04, .06, 1.52)
    meal = []
    for i in range(12):
        x0 = -.42 + i * .076
        drop = .30 + .16 * ((i * 5) % 4) / 3
        path = [(x0, -.16, .85), (x0 + .01, -.38, .84), (x0 + .02 * math.sin(i), -.45, .72), (x0 + .04 * math.sin(i * 2), -.42 - .03 * (i % 2), .84 - drop), (x0 + .05 * math.sin(i * 3), -.46, .72 - drop)]
        meal.append(k.sweep(k.rect2(.045, .008), k.curve_pts(path, 5), "paper", up=(1, 0, 0)))
    crumbs = k.Geo.join(k.sweep(k.rect2(.045, .008), k.curve_pts([(x, -.62, .01), (x + .12, -.66, .07), (x + .22, -.60, .01), (x + .34, -.70, .03)], 5), "paper", up=(0, 1, 0)) for x in (-.62, -.1, .34))
    return [head + body, maw + rolls, fangs + eyes, memo, k.Geo.join(meal) + crumbs]


@card("data_recovery", back="rings", az=16, el=9, fit=.95, lens=45, light="catalogue")
def data_recovery():
    """Something fished out of the bin. Most of it is still legible."""
    disk = k.floppy(.92, "graphite", "label", None).rot(x=-6, y=-13).at(.06, 0, 1.24)
    name = k.quad(.62, .34, "label", 0, 0, .003) + k.print_text("?ILE", .27, "graphite", lift=.006)
    lift = name.at(0, -.034, .19).rot(x=-6, y=-13).at(.06, 0, 1.24)
    hook = k.tube([(-.29, -.02, 2.14), (-.27, -.02, 1.92), (-.26, -.03, 1.78), (-.16, -.07, 1.58), (-.24, -.09, 1.48), (-.36, -.07, 1.56), (-.35, -.05, 1.66)], .024, 10, "steel", 5)
    hook += k.sphere(.075, 16, 10, "orange").at(-.28, -.02, 2.02)
    rim, foot = .60, .43
    basket = k.torus(rim, .035, 40, 8, "graphite").at(0, 0, .72) + k.torus(foot, .025, 36, 6, "graphite").at(0, 0, .03) + k.torus(.52, .012, 36, 5, "graphite").at(0, 0, .38)
    basket += k.Geo.join(k.tube([(foot * math.cos(a), foot * math.sin(a), .02), (rim * math.cos(a), rim * math.sin(a), .72)], .012, 5, "graphite", 0) for a in (math.radians(12 * i) for i in range(30)))
    trash = k.Geo.join(ball_paper(r, n, m).at(x, y, z) for n, (x, y, z, r, m) in enumerate(((-.30, -.22, .62, .19, "paper"), (.02, -.30, .66, .20, "bone"), (.34, -.16, .64, .18, "paper"), (.16, .20, .70, .20, "paper"), (-.22, .20, .70, .19, "bone"),
                                                                                         (0, 0, .36, .30, "paper"), (.18, -.12, .22, .22, "bone"), (-.2, -.1, .24, .22, "paper"), (.66, -.42, .13, .13, "paper"))))
    fall = k.Geo.join(ball_paper(.075, 20 + n).at(x, -.15, z) for n, (x, z) in enumerate(((-.46, 1.06), (.60, .98), (.50, 1.40))))
    return [disk + lift, hook, basket, trash + fall]


@card("photocopier", back="split", az=-26, el=12, fit=.92, lens=36, light="drama")
def photocopier():
    """Each one a little greyer than the last."""
    base = k.box(1.30, .90, .62, .05, 3, "putty").at(0, 0, .31) + k.box(1.34, .94, .12, .03, 2, "bone").at(0, 0, .68)
    base += k.quad(1.02, .66, "led_white").face("top").at(-.08, .02, .74) + k.quad(.34, .18, "graphite").face("top").at(.46, -.36, .745)
    base += k.slab(k.rect2(.80, .10, .02, 2), .012, .003, mat="black_glass", back=False).at(-.10, -.45, .40) + k.vents(.4, .16, 4).at(.34, -.45, .16)
    lid = (k.box(1.24, .84, .09, .03, 2, "graphite").at(0, -.42, .045) + k.quad(1.10, .72, "bone").face("bottom").at(0, -.42, -.002)).rot(x=-58).at(-.02, .42, .78)
    copies = []
    for i, (mat, x, y, z, r) in enumerate((("label", -.62, -.72, .34, (-26, 14, 8)), ("dust", -.10, -.98, .30, (-34, -5, 0)), ("putty_dark", .42, -1.04, .34, (-30, -12, -4)), ("cloth_dark", .90, -.90, .46, (-22, -22, -10)))):
        page = k.slab(k.rect2(.54, .62, .01, 1), .010, 0, mat=mat)
        ink = "graphite" if i < 3 else "dust"
        page += k.disc(.055, ink, 16, .013).at(-.09, 0, .10) + k.disc(.055, ink, 16, .013).at(.09, 0, .10)
        smile = 1 - i * .66
        page += k.tube([(-.15, -.014, -.06 + .05 * smile), (0, -.014, -.10 - .03 * smile), (.15, -.014, -.06 + .05 * smile)], .017, 6, ink, 4)
        copies.append(page.rot(*r).at(x, y, z))
    return [base, lid, k.Geo.join(copies)]


def ear(h=.34, mat="bone"):
    """Listening ear on the right side of something, root at the origin, standing in the XZ plane."""
    rim = [(.03, 0, -.14), (.09, 0, -.20), (.17, 0, -.12), (.22, 0, .02), (.24, 0, .16), (.18, 0, .27), (.07, 0, .27), (.01, 0, .17)]
    s = h / .5
    shell = k.blob([((x * s, y * s, z * s), .052 * s) for x, y, z in k.curve_pts(rim, 3)] + [((.09 * s, .035 * s, z * s), .085 * s) for z in (-.08, .02, .12, .19)], .012, mat, 3)
    return shell + k.tube([(.05 * s, -.06 * s, .10 * s), (.12 * s, -.075 * s, .17 * s), (.17 * s, -.07 * s, .10 * s), (.12 * s, -.075 * s, -.02 * s)], .022 * s, 8, mat, 4)


@card("reading_room", back="sun", az=-16, el=4, fit=.95, lens=45, light="sodium")
def reading_room():
    """Quiet, please. The books are listening."""
    table = k.box(2.0, .9, .09, .02, 2, "sepia").at(0, 0, .045)
    big = book(.40, .62, 1.02, "teal", "HUSH").at(-.28, -.05, .09)
    big += ear(.44).at(-.09, -.24, .74) + ear(.44).mirror().at(-.47, -.24, .74)
    small = book(.28, .50, .70, "oxblood", "SHH").rot(y=6).at(.30, -.12, .09)
    small += (ear(.32).at(.13, -.16, .46) + ear(.32).mirror().at(-.13, -.16, .46)).rot(y=6).at(.30, -.12, .09)
    flat = book(.13, .52, .66, "graphite", None).rot(y=90).at(-1.02, -.05, .155)
    lamp = k.cyl(.17, .05, .015, 28, "brass").at(.78, .10, .09) + k.tube([(.78, .10, .12), (.80, .12, .70), (.72, .10, 1.18), (.52, .0, 1.32)], .024, 10, "brass", 5)
    hood = k.lathe([(.20, 0), (.205, .02), (.16, .13), (.07, .19), (0, .20)], 28, "pcb_green").scale(1.75, .95, 1).rot(y=5).at(.44, -.04, 1.24)
    glow = k.sphere(.10, 16, 10, "led_amber").scale(1.6, .8, .7).at(.44, -.04, 1.23)
    chain = k.tube([(.64, -.14, 1.26), (.645, -.14, 1.06)], .007, 5, "brass", 0) + k.sphere(.022, 10, 6, "brass").at(.645, -.14, 1.05)
    return [table + flat, big, small, lamp + hood + glow + chain]


@card("end_of_tape", back="rings", az=-24, el=3, fit=.93, lens=38, light="drama")
def end_of_tape():
    """The reel is still turning. The tape is not on it any more."""
    reel = k.tape_reel(.64, .20, .30, "bone", "oxblood").rot(y=20).at(-.30, 0, .92)
    deck = k.box(1.7, .5, .26, .05, 3, "graphite").at(.05, .10, .13) + k.cyl(.10, .3, .02, 20, "steel").stand("back").at(-.30, 0, .92) + k.box(.24, .16, .80, .03, 2, "graphite").at(-.30, .24, .55)
    deck += k.Geo.join(k.button(.12, .09, .04, m, .015).at(-.45 + i * .17, -.15, .14) for i, m in enumerate(("putty", "putty", "orange", "putty", "putty")))
    path = [(-.38, -.02, .58), (-.02, -.02, .52), (.30, -.05, .74), (.46, -.12, 1.10), (.74, -.20, 1.22), (.92, -.26, 1.00), (1.12, -.34, .92), (1.36, -.42, 1.16), (1.42, -.46, 1.44)]
    tail = k.sweep(k.rect2(.014, .19), k.curve_pts(path, 8), "oxblood", up=(0, 1, 0))
    snap = k.Geo.join(streak((1.42 + .10 * math.cos(a), -.46, 1.52 + .10 * math.sin(a)), (1.42 + .36 * math.cos(a), -.46, 1.52 + .36 * math.sin(a)), .024) for a in (.3, 1.0, 1.7, 2.4))
    spin = turn_arrow(.78, 158, -96, .032, "bone", .04).at(-.30, -.05, .92)
    return [deck, reel, tail, snap, spin]


@card("playback", back="stripes", az=26, el=5, fit=.93, lens=42, light="catalogue")
def playback():
    """A brave speech, played back through a slightly ashamed horn."""
    box = k.box(1.0, .72, .34, .05, 3, "putty").at(0, .06, .17) + k.box(1.04, .76, .06, .02, 2, "graphite").at(0, .06, .03)
    box += k.Geo.join(k.button(.11, .10, .05, m, .015).at(-.30 + i * .15, -.30, .16) for i, m in enumerate(("bone", "orange", "bone", "bone")))
    box += k.led(.03, "led_red").at(.38, -.30, .16)
    reels = k.Geo.join(k.tape_reel(.23, .08, f, "bone", "oxblood").rot(x=-90).at(x, .02, .40) for x, f in ((-.25, .9), (.25, .4)))
    neck = [(.0, .34, .30), (.0, .42, .72), (-.02, .34, 1.12), (-.04, .10, 1.30)]
    pipe = k.tube(neck, .055, 14, "graphite", 6)
    outer = [(.055, 0), (.07, .12), (.11, .26), (.18, .40), (.30, .52), (.47, .60), (.60, .62)]
    inner = [(.60, .64), (.47, .63), (.28, .56), (.15, .43), (.08, .28), (.0, .10)]
    petals = 10
    bell = k.Geo.join(k.lathe(outer + inner, 5, ["oxblood"] * 6 + [("bone", "teal")[i % 2]] * 6, arc=360 / petals).rz(i * 360 / petals) for i in range(petals))
    bell += k.torus(.60, .028, 40, 8, "graphite").at(0, 0, .63) + k.sphere(.085, 16, 10, "toner").at(0, 0, .42)
    horn = bell.aim((-.62, -.78, .06)).at(-.02, .14, 1.26)
    notes = k.Geo.join((k.sphere(.075, 16, 10, "graphite").scale(1.25, .6, .9).rot(y=-18) + k.box(.022, .022, .30, .004, 1, "graphite").at(.075, 0, .15) + k.box(.15, .02, .05, .006, 1, "graphite").rot(y=24).at(.14, 0, .27)).rot(y=a).at(x, y, z)
                       for x, y, z, a in ((-1.06, -.66, 1.02, -10), (-.80, -.76, .52, 28)))
    return [box, reels, pipe + horn, notes]


@card("bit_rot", back="grid", az=-16, el=6, fit=.94, lens=48, light="drama")
def bit_rot():
    """The archive is mostly complete."""
    def bite(cx, cz, r, a0, a1, n=7):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    edge = [(-.62, -.62), (.62, -.62), (.62, -.10)] + bite(.66, .02, .13, -110, -250) + bite(.62, .26, .15, -120, -215) + bite(.50, .46, .15, -80, -190) + bite(.30, .62, .14, -40, -175) + [(-.62, .62)]
    holes = [k.circle2(.105, 18, -.34, -.12), k.circle2(.07, 16, .16, -.02), k.circle2(.05, 14, -.08, .12), k.circle2(.085, 16, .36, -.36)]
    disk = k.slab(edge, .10, .015, holes, mat="graphite")
    tag = [(-.46, .06), (-.22, .05), (.02, .20), (.08, .06), (.40, .08), (.33, .30), (.14, .44), (.10, .56), (-.46, .56)]
    disk += k.slab(tag, .010, .002, mat="label", back=False).at(0, -.10, 0) + k.print_text("ARCHI", .13, lift=.013).at(-.17, -.10, .42) + k.Geo.join(k.quad(q, .022, "graphite", -.42 + q / 2, .30 - i * .07, .013) for i, q in enumerate((.44, .34, .22))).at(0, -.10, 0)
    disk += k.slab(k.rect2(.56, .30, .02, 2), .02, .006, [k.rect2(.11, .20, .01, 1, cx=.15)], mat="steel", back=False).at(-.12, -.10, -.47)
    worm = [(-.34, .30, -.10), (-.34, .05, -.12), (-.33, -.22, -.14), (-.20, -.36, -.02), (.02, -.40, .02), (.14, -.42, .16), (.22, -.46, .32)]
    crawl = k.gooseneck(worm, .078, "bone", 26) + k.sphere(.13, 22, 14, "bone").at(.24, -.48, .38)
    crawl += k.eye_lamps(.12, .042, "led_amber", tilt=-10, slit=.1).rot(z=-12).at(.22, -.605, .41) + k.poly(k.circle2(.028, 10), "graphite").rot(z=-12).at(.225, -.612, .325)
    crumbs = shards((.62, -.1, .28), .34, 12, .07, 9, "graphite", .6, .3)
    return [(disk + crawl + crumbs).rot(x=-7, y=8).at(0, 0, .74)]


@card("tape_carousel", back="stripes", az=14, el=7, fit=.94, lens=38, light="dusk")
def tape_carousel():
    """Round and round. It thinks it is a holiday."""
    base = k.cyl(.82, .12, .03, 44, "graphite") + k.cyl(.74, .06, .015, 44, "yellowed").at(0, 0, .12) + k.cyl(.14, 1.1, .01, 24, "bone").at(0, 0, .16)
    base += k.Geo.join(k.led(.03, "led_amber").at(0, -.82, .06).rz(i * 24) for i in range(15))
    n, roof = 12, []
    for i in range(n):
        roof.append(k.lathe([(.90, 0), (.60, .17), (.28, .33), (.03, .50)], 5, ("bone", "oxblood")[i % 2], arc=360 / n).rz(i * 360 / n))
        flap = k.slab([(-.23, .0), (.23, .0), (.23, -.08), (.0, -.17), (-.23, -.08)], .02, .004, mat=("bone", "oxblood")[i % 2]).at(0, -.875, 0)
        roof.append(flap.rz(i * 360 / n + 90 + 180 / n))
    top = k.Geo.join(roof).at(0, 0, 1.24) + k.sphere(.075, 16, 10, "yellowed").at(0, 0, 1.78) + k.cyl(.85, .03, .005, 44, "graphite").at(0, 0, 1.21)
    rides = []
    for i in range(6):
        up = .30 + .16 * (i % 2)
        pole = k.cyl(.020, 1.06, .002, 10, "brass").at(0, 0, .16)
        horse = cart(.17, .34, .40, ("graphite", "oxblood", "putty_dark")[i % 3], "label", "orange").rot(x=(-10, 10)[i % 2]).at(0, 0, up)
        horse += k.Geo.join(k.capsule(.026, .17, 8, 3, "bone").rot(x=a).at(x, y, up - .10) for x in (-.06, .06) for y, a in ((-.13, 34), (.13, -34)))
        rides.append((pole + horse).rz(90).at(0, -.60, 0).rz(i * 60 + 22))
    return [base, top, k.Geo.join(rides)]


@card("grandfather_father_son", back="sun", az=-8, el=3, fit=1.02, lens=50, light="catalogue")
def grandfather_father_son():
    """Three generations of backups, avoiding each other's gaze."""
    old = k.slab(k.rect2(1.02, 1.02, .02, 2), .06, .01, [k.circle2(.10, 24, 0, -.10)], mat="graphite") + k.ringcyl(.14, .10, .012, .003, 28, "bone").stand("front").at(0, -.06, -.10)
    old += k.quad(.56, .20, "label", -.14, .36, .002).at(0, -.06, 0)
    beard = k.blob([((x, 0, z), r) for x, z, r in ((-.26, -.10, .09), (.26, -.10, .09), (-.20, -.24, .13), (.20, -.24, .13), (0, -.30, .17), (-.10, -.42, .12), (.10, -.42, .12), (0, -.54, .10), (-.12, -.14, .07), (.12, -.14, .07))], .02, "bone", 3).scale(1, .55, 1).at(0, -.12, .0)
    specs = k.Geo.join(k.torus(.12, .016, 24, 6, "brass").stand("front").at(s * .16, -.09, .14) + k.disc(.05, "led_amber", 16, .012).at(s * .16, -.065, .10) + k.box(.24, .03, .06, .01, 1, "bone").rot(y=s * 14).at(s * .17, -.08, .29) for s in (1, -1)) + k.box(.10, .02, .02, 0, 1, "brass").at(0, -.09, .15)
    old = (old + beard + specs).rz(-24).at(-.62, .16, .54)
    dad = k.slab(k.rect2(.78, .78, .015, 2), .05, .008, [k.circle2(.07, 20, 0, -.04)], mat="oxblood") + k.ringcyl(.10, .07, .01, .003, 24, "bone").stand("front").at(0, -.05, -.04)
    dad += k.quad(.40, .15, "label", -.12, .28, .002).at(0, -.05, 0) + k.eye_lamps(.24, .075, "led_amber", tilt=8, slit=.45).at(0, -.05, .12)
    dad += k.blob([((s * x, 0, z), r) for s in (1, -1) for x, z, r in ((.04, -.13, .05), (.10, -.14, .055), (.17, -.12, .042), (.225, -.075, .028))], .012, "graphite", 3).at(0, -.09, .01)
    dad += k.slab([(-.05, 0), (.05, 0), (.04, -.05), (.07, -.20), (0, -.26), (-.07, -.20), (-.04, -.05)], .03, .006, mat="yellowed").at(0, -.05, -.19)
    dad = dad.rz(24).at(.26, .02, .42)
    kid = k.floppy(.50, "teal", "label", None) + k.eye_lamps(.18, .062, "led_amber", tilt=-14, slit=.0).at(0, -.04, .06) + k.ringcyl(.055, .03, .03, .006, 16, "bone").stand("front").at(0, -.05, -.07)
    cap = k.dome(.17, .12, 20, 5, "orange") + k.slab(k.circle2(.15, 18), .02, .005, mat="orange").face("top").at(.10, -.10, .0)
    kid = (kid + cap.at(0, -.01, .24)).rz(-34).at(.84, -.24, .27)
    return [old, dad, kid]


@card("retention_policy", back="split", az=-24, el=1, fit=.95, lens=34, light="drama")
def retention_policy():
    """Nothing has ever left this cabinet. It would like you to know how that feels."""
    def bulge(co):
        out = co.copy()
        swell = 1 + .22 * (1 - ((co[:, 2] - .74) / .85) ** 2).clip(0, 1)
        out[:, 0] = co[:, 0] * swell
        out[:, 1] = co[:, 1] * swell
        return out
    case = k.box(.94, .74, 1.48, .04, 2, "yellowed").at(0, 0, .74)
    fronts = k.Geo.join(k.box(.84, .05, .42, .025, 2, "yellowed").at(0, -.39, z) for z in (.27, .74, 1.21))
    fronts += k.Geo.join(k.box(.86, .02, .018, 0, 1, "graphite").at(0, -.372, z) for z in (.505, .975))
    fronts += k.handle(.30, .06, .018, "graphite").at(0, -.415, .24)
    body = (case + fronts).subdivide(3).warp(bulge)
    y = -.52
    face = k.Geo.join(k.slab(k.circle2(.115, 26), .03, .006, mat="label").at(s * .22, y + .02, 1.20) + k.disc(.05, "graphite", 16, .034).at(s * .20, y + .02, 1.17)
                      + k.slab([(-.13, .0), (.13, .0), (.12, .10), (.0, .145), (-.12, .10)], .05, .008, mat="yellowed").rot(y=s * 14).at(s * .22, y + .015, 1.205) for s in (1, -1))
    face += k.tube([(-.20, y - .02, .68), (-.10, y - .04, .76), (.0, y - .045, .785), (.10, y - .04, .76), (.20, y - .02, .68)], .026, 8, "graphite", 4)
    out = k.Geo.join(sheet(.44, .40, m, rows=4, seed=i).rot(*r).at(*p) for i, (m, r, p) in enumerate((("paper", (24, -24, 0), (-.34, -.1, 1.62)), ("bone", (10, 14, 0), (.10, -.14, 1.66)), ("paper", (-14, 38, 10), (.42, -.1, 1.60)), ("paper", (70, 10, 20), (-.52, -.50, .52)), ("bone", (60, -16, -20), (.50, -.52, .50)))))
    out += k.Geo.join(ball_paper(.12, i).at(x, -.62, .12) for i, x in enumerate((-.62, .70)))
    strap = k.sweep(k.rect2(.09, .02), k.curve_pts([(-.58, -.48, 1.0), (0, -.53, .985), (.58, -.48, 1.0), (.62, 0, 1.0), (.58, .48, 1.0), (-.58, .48, 1.0), (-.62, 0, 1.0)], 5, True), "graphite", True, up=(0, 0, 1))
    return [body, face, out, strap]


@card("point_in_time_recovery", back="burst", az=20, el=9, fit=.94, lens=42, light="drama")
def point_in_time_recovery():
    """Restored to 14:59. You know what happens at 15:00."""
    stick = k.cyl(.155, 1.30, .02, 24, "oxblood").stand("left") + k.cyl(.157, .09, .003, 24, "bone").stand("left").at(.14, 0, 0) + k.cyl(.157, .09, .003, 24, "bone").stand("left").at(1.07, 0, 0) + k.cyl(.10, .02, .004, 20, "bone").stand("left").at(1.29, 0, 0)
    pack = k.Geo.join(stick.at(-.65, y, z) for y, z in ((-.16, .16), (.16, .16), (.48, .16), (0, .44), (.32, .44)))
    pack += k.Geo.join(k.box(.10, 1.0, .64, .05, 3, "graphite").at(x, .16, .32) for x in (-.38, .38))
    clock = k.box(.98, .22, .44, .04, 3, "putty").at(0, 0, 0) + k.sevenseg("14 59", .24, "led_red", "toner", "toner", pad=.22).at(0, -.11, 0)
    clock += k.Geo.join(k.disc(.020, "led_red", 10, .058).at(0, -.11, z) for z in (.05, -.05)) + k.led(.03, "led_amber").at(.42, -.11, .17)
    clock = clock.rot(x=-24).at(-.02, -.24, .80)
    wires = k.Geo.join(k.tube([(a, -.10, .98), (a * 1.3, .10, 1.28), (b, .24, 1.14), (b, .20, .62)], .022, 8, m, 6) for a, b, m in ((-.34, -.54, "bone"), (.30, .52, "orange"), (.40, .60, "graphite")))
    back = turn_arrow(.60, 4, 146, .06, "bone", .06).rot(x=-8).at(-.02, .30, 1.06)
    return [pack, clock, wires, back]


@card("low_level_format", back="stripes", az=32, el=3, fit=.90, lens=32, light="drama")
def low_level_format():
    """A road roller, a row of disks, and no further questions."""
    r = .62
    drum = k.cyl(r, 1.30, .04, 48, "steel").stand("left").at(-.65, 0, r) + k.cyl(.16, 1.42, .02, 24, "graphite").stand("left").at(-.71, 0, r)
    yoke = k.Geo.join(k.box(.09, 1.15, .16, .03, 2, "orange").at(s * .76, .42, r) for s in (1, -1)) + k.box(1.62, .16, .24, .04, 2, "orange").at(0, .92, r + .06)
    cab = k.box(1.10, .90, 1.10, .08, 3, "orange").at(0, 1.30, 1.10) + k.box(.96, .05, .34, .02, 2, "graphite").at(0, .85, 1.42) + k.eye_lamps(.56, .13, "led_amber", tilt=20, slit=.35).at(0, .82, 1.42)
    cab += k.cyl(.06, .34, .01, 14, "graphite").at(.36, 1.2, 1.62)
    fumes = smoke([(.36, 1.2, 2.00), (.42, 1.25, 2.12), (.38, 1.3, 2.26)], .07, .12, 4, 4, "bone", .5)
    flat = k.Geo.join(k.floppy(.44, m, "label", None).face("top").scale(1.15, 1.2, .35).rz(a).at(x, y, .005) for m, a, x, y in (("graphite", 14, -.36, -.36), ("teal", -20, .28, -.44)))
    doomed = k.Geo.join(k.floppy(.46, m, "label", None).rot(x=x0, z=z0).at(x, y, .23) for m, x0, z0, x, y in (("graphite", -12, 10, -.46, -1.02), ("bone", -16, -4, .06, -1.10), ("graphite", -10, -16, .56, -.98)))
    looks = k.Geo.join(k.eye_lamps(.15, .05, "led_amber", tilt=-18, slit=.0).rot(x=x0, z=z0).at(x, y - .045, .30) for x0, z0, x, y in ((-12, 10, -.46, -1.02), (-16, -4, .06, -1.10), (-10, -16, .56, -.98)))
    return [drum, yoke + cab, fumes, flat, doomed + looks]


@card("mirrored_volume", back="flat", az=46, el=7, fit=.94, lens=42, light="catalogue")
def mirrored_volume():
    """Two of everything, including the coffee ring and the plaster."""
    tome = book(.24, .66, .98, "pcb_green", None)
    cover = k.quad(.40, .30, "label", 0, .66, .003) + k.print_text("VOL. 1", .11, lift=.005).at(0, 0, .70) + k.quad(.28, .025, "graphite", 0, .60, .005)
    plaster = k.slab(k.rect2(.38, .11, .05, 4), .014, .004, mat="bone") + k.quad(.12, .10, "dust", 0, 0, .016)
    cover += plaster.rot(y=38).at(-.10, -.002, .26) + plaster.rot(y=-38).at(-.10, -.012, .26)
    ring = k.slab(k.circle2(.115, 30), .004, 0, [k.circle2(.085, 30)], mat="oxblood").at(.16, -.002, .42)
    tome += (cover + ring).face("left").at(.12, .0, 0)
    bent = k.slab([(0, 0), (.16, 0), (0, -.16)], .03, .004, mat="bone").face("left").at(.125, -.33, .98)
    real = (tome + bent).rz(6).at(-.34, -.47, 0)
    ghost = real.mirror("y")
    out_, in_ = k.rect2(1.36, 1.50, .16, 5), k.rect2(1.10, 1.24, .10, 5)
    frame = k.slab(out_, .10, .03, [in_], 3, "yellowed").at(0, .05, .76)
    pearls = k.Geo.join(k.sphere(.030, 10, 6, "brass").at(x, -.055, z + .76) for x, z in [(s * .615, -.5 + i * .2) for s in (1, -1) for i in range(6)])
    shine = k.Geo.join(k.quad(w, .30, "bone").rot(y=32).at(x, -.02, 1.19) for x, w in ((.10, .06), (.24, .03)))
    return [real, ghost, frame + pearls, shine]
