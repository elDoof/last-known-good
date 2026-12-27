"""Anomaly cards: things that should not work, photographed while working."""
import math

import numpy as np

from cardkit import card, k

from art._office import arm, bold, chair, envelope, mouse, spokes


def draped(geo, edge, top, r=.1, stretch=1.35):
    """Lets flat geometry lying at height top hang over the edge at y=edge, like cheese."""
    def fn(c):
        lift, past = c[:, 2] - top, np.maximum(0, edge + r - c[:, 1])
        turn = np.minimum(past / r, math.pi / 2)
        fall = np.maximum(0, past - r * math.pi / 2) * stretch
        y = np.where(past > 0, edge + r - (r + lift) * np.sin(turn), c[:, 1])
        z = np.where(past > 0, top - r + (r + lift) * np.cos(turn) - fall, c[:, 2])
        x = c[:, 0] * (1 + .22 * np.sin(np.clip(fall / .7, 0, 1) * math.pi) - .1 * np.clip(fall, 0, 1))
        return np.stack([x + .06 * np.sin(fall * 4), y, z], 1)
    return geo.warp(fn)


@card("while_true", back="rings", az=7, el=3, fit=.9, light="drama")
def while_true():
    """A monitor showing a monitor showing a monitor."""
    out, depth = [], 0.0
    for n, mat in enumerate(("putty", "teal", "bone", "teal", "putty")):
        size = .68 ** n
        shell = k.crt(1.5, 1.22, 1.2, mat, bezel="putty_dark" if n % 2 == 0 else "graphite", controls=False, chin=.02).without("screen")
        out.append(shell.scale(size).rot(y=n * 10).at(0, depth, 0))
        depth += .06 * size
    core = k.crt(1.5, 1.22, 1.2, "graphite", "led_white", "graphite", controls=False, chin=.02).scale(.68 ** 5).rot(y=50).at(0, depth, 0)
    return [*out, core]


@card("factory_reset", back="split", az=-26, el=11, lens=34, fit=.95)
def factory_reset():
    """One button on the roof and everything goes back to how it was."""
    hall = k.box(2.2, 1.0, .74, .03, mat="putty").at(0, 0, .37) + k.box(2.26, 1.06, .08, .02, mat="graphite").at(0, 0, .04)
    hall += k.row(k.quad(.2, .22, "black_glass"), 4, (.29, 0, 0)).at(-.5, -.502, .42) + k.quad(.3, .42, "black_glass", .7, .29).at(0, -.502, 0)
    roof = k.slab([(0, 0), (.44, 0), (.44, .36)], 1.0, .01, mat="bone").at(0, .5, 0)
    hall += k.Geo.join(*[roof.at(-1.08 + n * .44, 0, .74) for n in range(3)])
    for x, h in ((-.88, .95), (-.5, .75)):
        hall += k.cyl(.12, h, .02, 20, "graphite", r2=.095).at(x, .34, .74) + k.torus(.1, .025, 20, 8, "orange").at(x, .34, .7 + h)
    smoke = k.blob([((-.86, .34, 1.85), .15), ((-.7, .34, 2.02), .2), ((-.42, .34, 2.1), .17), ((-.47, .34, 1.62), .1)], .04, "frost")
    button = k.cyl(.44, .12, .03, 36, "steel").at(.68, 0, .74) + k.cyl(.35, .2, .07, 36, "orange").at(.68, 0, .84)
    finger = arm(.74, "point", "bone", .5, "graphite", "teal").rot(x=180).at(-.27, 0, 1.03).rot(y=20, x=-6).at(.68, 0, 1.05)
    return [hall, smoke, button, finger]


@card("here_be_dragons", back="sun", az=-16, el=9, lens=30, light="drama", target=(-.1, -.1, .74), dist=2.7)
def here_be_dragons():
    """A serpent lives in the listing. Somebody put up a sign in 1987."""
    swell = [(0, -1.5 + n * .22, .08 * math.sin(n * 1.9)) for n in range(14)]
    sea = k.paper_strip(swell, 3.4, rows=2, sub=3, seed=3, t=.01).at(.15, 0, .08)

    def coil(pts, r):
        return k.gooseneck(pts, r, "teal")
    neck = coil([(.05, .2, -.05), (.12, .2, .5), (-.02, .16, .95), (-.32, .1, 1.18), (-.6, 0, 1.15)], .17)
    humps = coil([(.5, .2, -.05), (.62, .2, .44), (.86, .2, .62), (1.1, .2, .44), (1.22, .2, -.05)], .15) + coil([(1.4, .1, -.05), (1.47, .1, .24), (1.6, .1, .34), (1.73, .1, .22), (1.8, .1, -.05)], .1)
    fin = k.slab([(-.1, 0), (.1, 0), (.03, .24)], .04, 0, mat="orange")
    fins = [fin.rot(y=a).at(x, y, z) for x, y, z, a in ((.3, .2, .62, 68), (.2, .18, .98, 40), (-.12, .13, 1.27, 14), (.62, .2, .58, -36), (.86, .2, .76, 0), (1.1, .2, .58, 36), (1.6, .1, .43, 0))]
    skull = k.hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((.2, .3, .0), (.22, .3, .3), (.12, -.62, .0), (.11, -.62, .15), (.2, -.12, .34))], .035, 3, "teal")
    chin = k.hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((.17, .28, .0), (.17, .28, -.12), (.09, -.5, .0), (.09, -.5, -.08))], .025, 2, "teal").rot(x=24, about=(0, .28, 0)).at(0, 0, -.05)
    fangs = k.Geo.join(*[k.cyl(.034, .15, .002, 8, "bone", r2=.004).rot(x=180).at(s * (.17 - .02 * i), -.0 - i * .15, .02) for s in (-1, 1) for i in range(4)])
    eyes = k.Geo.join(*[k.sphere(.085, 16, 10, "led_amber").at(s * .19, -.1, .3) for s in (-1, 1)])
    horns = k.Geo.join(*[k.claw(.42, .06, 30, "bone").rot(x=-60).at(s * .13, .2, .3) for s in (-1, 1)])
    head = (skull + chin + fangs + eyes + horns).rot(z=-62).at(-.74, -.02, 1.14)
    sign = k.box(.07, .05, .5, .01, mat="card_stock").at(0, 0, .2) + k.slab(k.rect2(.84, .42, .02), .05, .01, mat="orange").at(0, -.02, .4)
    sign += k.print_text("DO NOT", .175, "bone").at(0, -.072, .49) + k.print_text("TOUCH", .175, "bone").at(0, -.072, .31)
    return [sea, neck, humps, *fins, head, sign.rot(y=8, z=-10).at(-.52, -.95, .06)]


@card("perpetual_motion", back="flat", az=-24, el=5, lens=32, fit=.96)
def perpetual_motion():
    """The mouse powers the wheel. The wheel powers the mouse."""
    r = .92
    rim = k.torus(r, .045, 48, 10, "steel").rx(90)
    wheel = rim.at(0, -.36, 0) + rim.at(0, .36, 0) + k.ring(k.cyl(.022, .72, 0, 8, "bone").stand("front").at(0, .36, -r), 22, "y")
    wheel += k.ring(k.box(.05, .04, r, .01, mat="steel").at(0, .37, r / 2), 6, "y", 14) + k.cyl(.16, .2, .03, 24, "orange").stand("front").at(0, .46, 0)
    stand = k.box(1.5, .9, .1, .03, mat="graphite").at(0, .1, .05)
    for s in (-1, 1):
        stand += k.tube([(s * .62, .52, .1), (0, .52, 1.08)], .05, 10, "graphite", 1)
    runner = mouse(1.02, "putty", [(0, -.62, .3), (.05, -.7, .6), (.12, -.5, .85), (.1, 0, .83)]).rz(-90).rot(y=16).at(-.05, -.02, -.8)
    blur = [k.sweep(k.rect2(.03, .1, 0, 1), [(1.12 * math.cos(a / 14), -.36, 1.12 * math.sin(a / 14)) for a in range(s, s + 11)], "bone", up=(0, 1, 0)) for s in (3, 25, 47)]
    return [stand, *[g.at(0, 0, 1.08) for g in (wheel, runner, *blur)]]


@card("final_final_v2", back="burst", az=10, el=5, lens=40, fit=.94)
def final_final_v2():
    """Not that one. The other this one."""
    out = []
    for n, (mat, lines, size) in enumerate((("graphite", ("FINAL",), .24), ("orange", ("FINAL 2",), .19), ("teal", ("FINAL OK",), .17), ("graphite", ("final_", "FINAL_v2"), .17))):
        disk = k.floppy(1.0, mat, ink="graphite") + k.quad(.7, .38, "label", 0, .17).at(0, -.043, 0)
        for i, words in enumerate(lines):
            disk += k.print_text(words, size).at(0, -.045, .25 if len(lines) == 1 else .27 - i * .19)
        out.append(disk.rot(y=(-9, 5, -4, 3)[n], z=(8, -4, 6, 0)[n]).at(-.78 + n * .5, .5 - n * .36, 1.52 - n * .33))
    return out


@card("race_condition", back="split", az=0, el=17, lens=26, fit=.95, light="drama")
def race_condition():
    """Both came first. Nobody asked from which side."""
    floor = [k.box(.22, .22, .02, 0, 1, "graphite" if (i + j) % 2 else "bone").at(-.33 + i * .22, -1.0 + j * .22, .01) for i in range(4) for j in range(12)]

    def racer(turn, mat):
        badge = k.cyl(.17, .02, .004, 24, "bone") + k.print_text("1", .26, lift=.022).face("top")
        return (mouse(1.15, mat, [(0, -.6, .3), (.1, -.5, .75), (0, 0, .8), (-.3, .5, .55), (-.1, 1.0, .1)]) + badge.rz(-turn).at(0, .22, .385)).rot(x=-13, about=(0, .5, 0)).rz(turn)
    crash = spokes(11, .16, .5, .045, "orange", 0, 330).at(0, -.12, .42)
    poles = [k.cyl(.035, 1.5, .01, 12, "steel").at(x, .95, 0) for x in (-1.1, 1.1)]
    banner = [k.box(.2, .03, .2, 0, 1, "graphite" if (i + j) % 2 else "bone").at(-1.0 + i * .2, .95, 1.2 + j * .2) for i in range(11) for j in range(2)]
    return [k.Geo.join(*floor), racer(90, "putty").at(-.68, -.1, 0), racer(-90, "teal").at(.68, -.1, 0), crash, *poles, k.Geo.join(*banner)]


@card("exit_interview", back="flat", az=-20, el=5, lens=28, light="drama", target=(.1, -.2, 1.22), dist=3.1)
def exit_interview():
    """A door, a chair, and nothing on the other side."""
    frame = k.box(.14, .2, 2.2, .02, mat="bone").at(-.68, 0, 1.1) + k.box(.14, .2, 2.2, .02, mat="bone").at(.68, 0, 1.1) + k.box(1.5, .2, .14, .02, mat="bone").at(0, 0, 2.14)
    glow = k.box(1.22, .02, 2.07, 0, 1, "led_white").at(0, .08, 1.035)
    spill = k.hull([(-.6, -.08, 0), (.6, -.08, 0), (-1.5, -1.9, 0), (.7, -1.9, 0), (-.6, -.08, .006), (.6, -.08, .006), (-1.5, -1.9, .006), (.7, -1.9, .006)], 0, mat="led_white")
    leaf = k.box(1.16, .07, 2.04, .015, mat="teal").at(.58, 0, 1.03) + k.box(.8, .02, .7, .01, mat="putty").at(.58, -.04, 1.5) + k.box(.8, .02, .7, .01, mat="putty").at(.58, -.04, .58)
    leaf += k.sphere(.06, 16, 10, "brass").at(1.05, -.1, 1.0)
    sign = k.box(.96, .16, .34, .03, mat="graphite").at(0, -.04, 2.42) + k.text("EXIT", .28, .02, "led_white").at(0, -.12, 2.42)
    seat = chair("graphite").scale(1.08).rz(18).at(-.2, -.75, 0)
    return [frame + sign, glow, spill, leaf.rz(-58).at(.62, -.1, 0), seat]


@card("forward_to_ten", back="sun", az=0, el=2, lens=45, fit=.95)
def forward_to_ten():
    """It has ten friends already. It made them."""
    body = k.slab(k.rect2(1.3, .92, .02, 2), .05, .01, mat="paper")
    flap = k.slab([(-.63, .455), (0, .02), (.63, .455)], .05, .008, mat="label").at(0, -.05, 0)
    maw = k.slab(k.round2([(-.5, -.02), (-.4, -.34), (.4, -.34), (.5, -.02), (0, -.12)], .03), .02, 0, mat="black_glass").at(0, -.05, 0)
    upper = [k.slab([(-.062, .03), (.062, .03), (0, -.15)], .03, 0, mat="bone").at(x, -.075, -.115 + abs(x) * .2) for x in (-.38, -.25, -.125, 0, .125, .25, .38)]
    lower = [k.slab([(-.058, -.03), (.058, -.03), (0, .11)], .03, 0, mat="bone").at(x, -.07, -.33) for x in (-.31, -.19, -.063, .063, .19, .31)]
    eyes = k.eye_lamps(.42, .1, "led_amber", tilt=20, slit=.4).at(0, -.11, .25)
    ring = []
    for n in range(10):
        a = math.radians(n * 36 + 18)
        ring.append(envelope(.5, "FWD", back=n % 2 == 0).rot(y=-n * 36 + 72 + 8 * (n % 3), x=10, z=8 * (-1) ** n).at(1.14 * math.cos(a), .08 * (-1) ** n, .88 * math.sin(a)))
    return [body + flap + maw + eyes, *upper, *lower, *ring]


@card("possessed_printer", back="rings", az=-24, el=2, lens=28, light="drama", target=(.02, -.2, .98), dist=2.35)
def possessed_printer():
    """Unplugged. In the air. Improving your name."""
    body = k.box(1.6, .95, .58, .09, 3, "putty") + k.box(1.3, .1, .1, .02, mat="black_glass").at(0, -.45, -.12) + k.box(1.2, .5, .1, .03, mat="graphite").at(0, .1, .3)
    body += k.eye_lamps(.62, .12, "led_amber", tilt=20, slit=.45).at(0, -.47, .12) + k.row(k.button(.1, .05, .02), 2, (.14, 0, 0)).at(.58, -.475, -.02)
    page = k.paper_strip([(0, .42, .3), (0, .5, .7), (0, .62, 1.0)], 1.0, rows=0, holes=True, t=.01)
    tongue = k.paper_strip([(0, -.4, -.12), (0, -.6, -.13), (0, -.7, -.26), (0, -.72, -.5), (0, -.72, -.72), (0, -.8, -.92), (0, -1.0, -.98)], .95, rows=0, t=.01)
    tongue += k.print_text("DIAG", .2).at(0, -.735, -.38) + k.box(.66, .01, .035, 0, 1, "orange").rot(y=6).at(0, -.745, -.38) + k.print_text("BRENDA", .2).at(0, -.745, -.62)
    cord = k.tube([(.7, .3, -.1), (1.05, .2, -.25), (1.1, -.1, -.6), (.92, -.3, -.42), (.95, -.4, -.72)], .035, 10, "rubber")
    plug = k.box(.17, .13, .2, .03, mat="graphite").at(.95, -.4, -.8) + k.Geo.join(*[k.cyl(.018, .13, .004, 8, "steel").at(.95 + x, -.4, -1.02) for x in (-.045, .045)])
    lift = (body + page + tongue + cord + plug).rot(y=9, x=4).at(0, .1, 1.22)
    candles = [k.cyl(.075, h, .01, 16, "bone").at(x, y, 0) + k.sphere(.05, 12, 8, "led_white").scale(.8, .8, 1.9).at(x, y, h + .11) for x, y, h in ((-1.05, -.35, .34), (-.68, -.72, .2), (.62, -.85, .26))]
    return [lift, *candles]


@card("sell_your_data", back="grid", az=-16, el=9, lens=42, fit=1.0, light="drama")
def sell_your_data():
    """You, by the slice."""
    def slab_of(width, z0, z1):
        zs = [z0 + (z1 - z0) * i / 9 for i in range(10)]
        edge = [(max(width(z), .03), z) for z in zs]
        return k.slab(edge + [(-x, z) for x, z in reversed(edge)], .5, .014, mat="orange", face_mat="bone").at(0, .25, 0)

    def head(z):
        return math.sqrt(max(0, .44 ** 2 - (z - .44) ** 2))

    def bust(z):
        return .92 * math.sqrt(max(0, 1 - (z / .96) ** 3.4))
    out = [slab_of(bust, i * .32, i * .32 + .29).at(dx, 0, .1) for i, dx in enumerate((0, .62, 0))]
    out += [slab_of(head, i * .22, i * .22 + .195).at(dx, 0, 1.09) for i, dx in enumerate((0, 0, .09, 0))]
    board = k.box(2.7, 1.0, .09, .03, mat="graphite").at(.24, 0, .045)
    tag = k.slab(k.round2([(-.46, 0), (-.3, -.24), (.44, -.24), (.44, .24), (-.3, .24)], .03), .03, .006, [k.circle2(.045, 12, -.3, 0)], mat="bone")
    tag = (tag + bold("30", .38).at(.08, -.03, 0)).rot(y=-16, z=-8).at(1.2, -.44, 1.2)
    string = k.tube([(.9, -.44, 1.1), (.94, -.38, .92), (1.12, -.27, .7)], .018, 6, "graphite")
    return [board, *out, tag, string]


@card("divide_by_zero", back="burst", az=16, el=8, lens=38, fit=.95, light="drama")
def divide_by_zero():
    """The answer is no. The calculator took it badly."""
    crack = [(-.62, .02), (-.36, .2), (-.14, -.04), (.12, .24), (.3, .06), (.62, .3)]
    top = k.slab([*crack, (.62, .98), (-.62, .98)], .24, .02, mat="putty") + k.box(1.04, .05, .46, .02, mat="black_glass").at(0, -.24, .66)
    top += k.sevenseg("Err", .3, "led_white", "black_glass").at(0, -.25, .66)
    low = k.slab([(-.62, -1.0), (.62, -1.0), *reversed(crack)], .24, .02, mat="putty")
    for i, row in enumerate(("789", "456", "123", "0.=")):
        for j, c in enumerate(row):
            z = -.12 - i * .24
            if not (i == 0 and j == 1):
                low += k.keycap(c, .25, 1.0, "keycap" if c != "=" else "graphite", "graphite" if c != "=" else "bone", h=.12).stand("front").at(-.36 + j * .3, -.22, z)
            low += k.quad(.2, .18, "black_glass", lift=.242).at(-.36 + j * .3, 0, z)
    bolt = [spokes(4, .12, .62, .05, "graphite", start, 54).at(s * .7, .02, .2) for s, start in ((-1, 153), (1, -27))]
    zero = (k.keycap(None, .6, 1.0, "bone", h=.26).stand("front") + k.text("÷", .46, .02, "graphite").at(0, -.255, .02)).rot(y=16, z=18).at(1.0, -.66, .74)
    shards = [k.hull([(0, 0, 0), (.13, .02, .03), (.04, .02, .14), (.02, -.05, .05)], .004, mat="putty").rot(x=n * 50, y=n * 77).at(-.55 + n * .3, -.36, .16 + .16 * (n % 2)) for n in range(4)]
    return [top.rot(y=-13).at(-.08, 0, 1.36), low.rot(y=7).at(.02, 0, 1.0), *[b.at(0, 0, 1.0) for b in bolt], zero, *[s.at(0, 0, 1.0) for s in shards]]


@card("heisenbug", back="grid", az=-16, el=42, lens=42, fit=.96)
def heisenbug():
    """Only there while the glass is over it."""
    board = k.box(2.3, 1.7, .08, .03, mat="putty").at(0, .05, .04)
    empty = k.slab(k.rect2(.56, .24, .02), .01, 0, mat="paper").face("top").at(-.76, -.5, .08) + bold("BUG", .17).face("top").at(-.76, -.5, .09)
    empty += k.cyl(.014, .36, 0, 8, "graphite").at(-.78, .02, .08) + k.sphere(.06, 14, 8, "orange").at(-.78, .02, .46)
    lens = k.cyl(.62, .02, .004, 48, "led_white").at(0, 0, .3) + k.torus(.67, .08, 48, 12, "graphite").at(0, 0, .32) + k.torus(.605, .02, 48, 8, "steel").at(0, 0, .37)
    grip = k.cyl(.07, .16, .02, 20, "steel") + k.cyl(.095, .62, .04, 20, "graphite", r2=.115).at(0, 0, .14)
    lens += grip.stand("left").at(.7, 0, .32).rot(z=-40)
    bug = k.sphere(.29, 28, 16, "orange", .55).scale(.95, 1.25, 1).at(0, .08, .42) + k.box(.03, .66, .03, 0, 1, "graphite").at(0, .1, .575) + k.sphere(.16, 18, 10, "graphite", .7).at(0, -.33, .4)
    bug += k.Geo.join(*[k.disc(.062, "graphite", 14).face("top").rot(y=s * 28).at(s * .15, y, .56) for s in (-1, 1) for y in (-.05, .2)])
    for s in (-1, 1):
        for a, b in ((-.12, -40), (.08, 4), (.26, 44)):
            end = (s * .57 * math.cos(math.radians(b)), .57 * math.sin(math.radians(b)), .36)
            bug += k.tube([(s * .2, a, .42), (s * .38, a + (end[1] - a) * .4, .52), end], .03, 8, "graphite", 3)
        bug += k.tube([(s * .05, -.44, .42), (s * .13, -.53, .47), (s * .22, -.54, .42)], .016, 6, "graphite", 3) + k.sphere(.045, 12, 8, "bone").at(s * .085, -.43, .46)
    return [board, empty, (lens + bug).at(.22, .16, 0)]


@card("leap_second", back="rings", az=-24, el=3, lens=28, light="drama", target=(0, -.1, 1.06), dist=2.45)
def leap_second():
    """23:59:60, caught in the act."""
    case = k.box(1.7, .55, .78, .12, 3, "putty") + k.box(1.5, .05, .56, .04, mat="black_glass").at(0, -.27, 0)
    case += k.sevenseg("59", .36, "led_white", "black_glass").at(-.39, -.28, 0) + k.sevenseg("60", .36, "led_white", "black_glass").at(.39, -.28, 0)
    case += k.Geo.join(*[k.disc(.035, "led_white", 14).at(0, -.3, z) for z in (-.09, .09)])
    for s in (-1, 1):
        case += k.dome(.27, .24, 24, 8, "orange").rot(y=s * 24).at(s * .42, 0, .4) + k.cyl(.03, .1, .01, 10, "steel").rot(y=s * 24).at(s * .5, 0, .6)
    case += k.cyl(.025, .3, .005, 10, "steel").at(0, 0, .38) + k.sphere(.07, 14, 8, "graphite").at(0, 0, .7)
    legs = [k.spring(.13, 1.0, 6, .034, "steel", 12).aim((dx, dy, 1)).at(x, 0, .1) + k.foot(.28, .44, .15, "graphite").rz(14).at(x, 0, 0) for x, dx, dy in ((-.62, .2, 0), (.28, .16, .06))]
    puffs = [k.sphere(r, 14, 8, "frost", .7).at(x, y, r * .6) for x, y, r in ((-1.02, -.1, .13), (-.92, -.36, .09), (.74, -.2, .12), (.9, .1, .08))]
    return [case.rot(y=11, x=-4).at(.02, 0, 1.46), *legs, *puffs]


@card("halting_problem", back="stripes", az=-16, el=2, lens=28, light="drama", target=(-.02, 0, .98), dist=2.45)
def halting_problem():
    """Will it stop? It is running to find out."""
    sign = k.slab(k.circle2(.7, 8, start=22.5), .08, .02, mat="bone") + k.slab(k.circle2(.62, 8, start=22.5), .03, .004, mat="orange").at(0, -.075, 0)
    sign = sign + k.text("HALT", .42, .02, "bone").at(0, -.105, 0)
    sign = sign.rot(y=-13).at(-.08, 0, 1.45)
    limbs = []
    for pts, turn in (([(-.1, .02, .82), (-.52, -.06, .66), (-.42, -.02, .2)], -30), ([(.1, .02, .82), (.26, .08, .42), (.74, .12, .42)], 62)):
        limbs.append(k.limb(pts, .07, .85, "graphite", "graphite", last=False) + k.foot(.24, .46, .15, "bone").rz(-78).rot(y=turn).at(*pts[-1]).at(0, 0, -.14))
    for pts, turn in (([(-.6, -.02, 1.42), (-.98, -.12, 1.16), (-1.12, -.2, 1.52)], -10), ([(.58, .02, 1.36), (.88, .1, 1.04), (1.2, .06, 1.26)], 46)):
        limbs.append(k.limb(pts, .055, .85, "graphite", "graphite") + k.hand(.3, "fist", "bone", "graphite").rot(y=turn).at(*pts[-1]))
    road = [k.box(.5, .16, .015, 0, 1, "bone").at(x, .1, .008) for x in (-1.1, -.2, .7)]
    dust = [k.sphere(r, 14, 8, "frost", .75).at(x, .15, z) for x, z, r in ((.98, .12, .12), (1.22, .2, .16), (1.45, .12, .1))]
    return [sign, *limbs, *road, *dust]


@card("homemade_certificate", back="split", az=12, el=40, lens=38, fit=.96)
def homemade_certificate():
    """I vouch for me. Signed, me."""
    page = k.slab(k.rect2(2.2, 1.5, .02), .02, .004, mat="paper") + k.slab(k.rect2(2.06, 1.36, .02), .014, 0, [k.rect2(1.92, 1.22, .02)], 1, "orange").at(0, -.018, 0)
    page += bold("I VOUCH", .27).at(-.36, -.02, .4) + bold("FOR ME", .27).at(-.4, -.02, .08) + k.box(.86, .01, .025, 0, 1, "graphite").at(.06, -.022, -.46)
    scrawl = [(-.3 + i * .05, -.03, -.36 + .1 * math.sin(i * 1.9) * (1 - i / 18)) for i in range(12)]
    star = [((.25 if i % 2 else .18) * math.cos(math.pi * i / 12), (.25 if i % 2 else .18) * math.sin(math.pi * i / 12)) for i in range(24)]
    tails = [k.slab([(x - .06, -.1), (x + .06, -.1), (x + .08 + x * .5, -.4), (x + x * .5, -.33), (x - .08 + x * .5, -.4)], .02, 0, mat="orange") for x in (-.08, .08)]
    seal = k.slab(star, .04, .004, mat="orange") + bold("OK", .16, "bone").at(0, -.04, 0) + k.Geo.join(*tails).at(0, .015, 0)
    page = (page + k.tube(scrawl, .016, 6, "graphite", 4) + seal.at(-.72, -.02, -.26)).face("top").at(0, 0, .02)
    sleeve = k.tube([(.78, .3, .0), (.84, .34, .36), (.8, .22, .62), (.66, .02, .68), (.56, -.1, .6)], .17, 18, "graphite", 7)
    rim = k.ring(k.hull([(.17, -.06, 0), (.17, .06, 0), (.38, 0, .16), (.2, 0, 0)], 0, mat="paper"), 9).at(.78, .3, .04)
    fist = (k.hand(.38, "fist", "bone", "graphite").rot(z=180) + k.cyl(.19, .1, .02, 18, "teal").at(0, 0, -.06)).aim((-.5, -.62, -.52), 0).at(.54, -.13, .58)
    pen = k.cyl(.006, .14, .001, 14, "brass", r2=.045) + k.cyl(.05, .8, .01, 14, "orange").at(0, 0, .13)
    return [page, sleeve, rim, fist, pen.aim((.16, .3, .86)).at(.27, -.38, .05)]


@card("unsigned_driver", back="flat", az=-9, el=4, lens=34, fit=1.0, light="drama")
def unsigned_driver():
    """Nobody is driving. He has excellent posture."""
    dash = k.box(2.1, .6, .42, .1, 3, "putty").at(0, .1, .22) + k.gauge(.17, title="", needle=.95).at(-.72, -.21, .24) + k.gauge(.17, title="", needle=.9).at(.72, -.21, .24)
    tri = k.slab(k.round2([(-.17, -.13), (.17, -.13), (0, .17)], .03), .02, .004, mat="orange") + k.print_text("!", .2, "graphite", lift=.022)
    rim = k.torus(.62, .065, 44, 12, "graphite").rx(90) + k.cyl(.17, .1, .03, 28, "graphite").stand("front").at(0, .03, 0) + k.disc(.09, "orange", 20, .08)
    rim += k.Geo.join(*[k.box(.55, .05, .1, .02, mat="steel").at(.34, 0, 0).ry(a) for a in (0, 90, 180)])
    wheel = rim.rot(x=-12).at(0, -.38, .84)
    hands = []
    for s in (-1, 1):
        glove = k.hand(.36, "grip", "bone", "graphite") + k.ringcyl(.19, .15, .2, .01, 24, "bone").at(0, 0, -.18) + k.cyl(.15, .02, 0, 20, "black_glass").at(0, 0, -.17)
        hands.append((glove if s > 0 else glove.mirror()).rot(y=-s * 38).at(s * .72, -.34, .8))
    shades = k.Geo.join(*[k.slab(k.rect2(.34, .24, [.12, .12, .05, .05], 4, s * .21), .05, .012, mat="black_glass") for s in (-1, 1)]) + k.box(.14, .04, .05, .01, mat="black_glass").at(0, -.02, .06)
    shades += k.Geo.join(*[k.tube([(s * .37, 0, .07), (s * .41, .2, .08), (s * .4, .42, .0)], .018, 8, "black_glass") for s in (-1, 1)])
    hat = k.lathe([(.42, 0), (.44, .1), (.56, .24), (.54, .3), (.3, .36), (0, .37)], 32, ["graphite", "teal", "teal", "teal", "teal"]) + k.hull([(-.36, -.2, .02), (.36, -.2, .02), (-.24, -.62, -.08), (.24, -.62, -.08), (0, -.68, -.09), (-.36, -.2, .05), (.36, -.2, .05), (0, -.68, -.06)], .01, 2, "graphite")
    hat += k.disc(.07, "orange", 16).at(0, -.5, .17)
    return [dash + tri.at(0, -.21, .24), wheel, *hands, shades.at(.02, -.3, 1.72), hat.rot(x=-6, y=6).at(.02, 0, 1.92)]


@card("integer_overflow", back="grid", az=-18, el=7, lens=34, fit=1.0, light="drama")
def integer_overflow():
    """Nine, nine, nine, nine, somebody else's problem."""
    r, out = .44, []
    case = k.box(2.5, .8, .16, .04, mat="putty").at(0, .1, 1.18) + k.box(2.5, .8, .22, .04, mat="putty").at(0, .1, .11) + k.box(.14, .8, 1.2, .03, mat="putty").at(1.2, .1, .64)
    case += k.box(2.4, .06, 1.0, 0, mat="graphite").at(0, .46, .64) + k.cyl(.05, 2.5, .01, 14, "steel").stand("left").at(-1.3, .06, .64) + k.screws(2.2, .02, .045).at(0, -.3, .11)
    for i, roll in enumerate((-8, -14, -21, -29)):
        drum = k.cyl(r, .5, .015, 40, "graphite").stand("left").at(-.25, 0, 0)
        for d in range(3):
            digit = k.text("90 "[d] if d < 2 else "8", .5, .012, "bone").at(0, -r - .002, 0)
            drum += digit.rot(x=(d if d < 2 else -1) * 52 + roll)
        out.append(drum.at(-.72 + i * .53, .06, .64))
    one = k.text("1", 1.5, .3, "orange", res=3).rot(y=-24, z=14).at(-1.5, -.3, .72)
    bits = [k.hull([(0, 0, 0), (.2, .02, .04), (.06, .02, .2), (.03, -.07, .06)], .006, mat="putty").rot(x=n * 63, y=n * 41).at(*p)
            for n, p in enumerate(((-1.2, -.2, 1.5), (-1.95, -.2, 1.25), (-1.02, -.45, .1), (-2.05, -.1, .2), (-1.68, -.6, 1.55)))]
    return [case, *out, one, *bits]


@card("big_red_button", back="burst", az=-20, el=17, lens=32, light="drama", target=(0, -.02, .66), dist=2.6)
def big_red_button():
    """It was the mouse."""
    base = k.box(1.9, 1.6, .42, .06, 3, "putty").at(0, 0, .21) + k.hazard(1.8, .24, .16).at(0, -.8, .21)
    base += k.cyl(.74, .1, .03, 48, "graphite").at(0, 0, .42) + k.cyl(.64, .24, .08, 48, "orange").at(0, 0, .5)
    cage = k.Geo.join(*[k.tube([(x, 0, 0), (x, 0, .42), (x, -.12, .56), (x, -1.08, .56), (x, -1.2, .42), (x, -1.2, 0)], .034, 8, "steel", 3) for x in (-.62, -.21, .21, .62)])
    cage += k.Geo.join(*[k.tube([(-.62, y, z), (.62, y, z)], .034, 8, "steel", 1) for y, z in ((0, 0), (0, .42), (-.6, .56), (-1.2, .42), (-1.2, 0))])
    culprit = mouse(.72, "bone", [(0, -.44, .16), (.06, -.6, .14), (.2, -.8, -.06), (.3, -.92, -.6)]).rz(-74).at(.14, .12, .74)
    press = spokes(7, .9, 1.16, .035, "graphite", 18, 144).at(0, .3, .62)
    return [base, cage.rot(x=-104).at(0, .78, .44), culprit, press]


@card("solar_flare", back="rings", az=0, el=5, lens=32, light="drama", target=(-.02, 0, 1.0), dist=2.75)
def solar_flare():
    """Ninety-three million miles, one bit."""
    at = (-.72, .6, 1.32)
    tongue = [(-.2, .0), (.2, .0), (.17, .16), (.06, .3), (.1, .5), (-.05, .34), (-.16, .18)]
    rays = [k.slab([(x * s, z * s) for x, z in tongue], .06, 0, mat="orange").at(0, .1, .66).rot(y=n * 25.7 + 8) for n, s in enumerate((1, .74, .95, .7, 1.05, .8, 1, .72, .96, .76, 1.04, .7, .9, .8))]
    sun = k.lumpy(k.sphere(.74, 48, 28, "led_white"), .02, 5.0, 2) + k.torus(.755, .03, 60, 8, "graphite").rx(90).at(0, .06, 0)
    bolt = k.slab([(-.62, .5), (-.16, .16), (-.3, .1), (.34, -.34), (-.02, .02), (.1, .1), (-.42, .56)], .05, 0, mat="led_white")
    pc = k.crt(1.0, .84, .6, "putty", "black_glass", "graphite", controls=False).at(0, 0, .44)
    pc += bold("1", .52, "led_white").rot(y=62).at(-.04, -.02, .46) + k.box(.5, .4, .06, .02, mat="graphite").at(0, .3, .03)
    sparks = spokes(8, .1, .3, .035, "graphite", 0, 315).at(.42, -.62, .92)
    return [k.Geo.join(sun, *rays).at(*at), bolt.at(.06, -.5, 1.22), pc.rot(y=12, about=(.4, 0, 0)).rz(-14).at(.78, -.3, 0), sparks]


@card("time_zone_error", back="flat", az=-30, el=15, lens=36, light="drama", target=(-.02, -.5, 1.02), dist=2.6)
def time_zone_error():
    """It is already tomorrow in the server room, and very warm."""
    top, edge = 1.3, -.5
    server = k.box(1.7, 1.2, 1.3, .05, 3, "graphite").at(0, .1, .65) + k.vents(.5, .5, 7, "graphite").at(-.52, edge, .4)
    server += k.Geo.join(*[k.led(.03, "led_white").at(.35 + i * .13, edge, .16) for i in range(4)])
    r = .66
    face = k.lathe([(0, .0), *[(r * i / 14, .0) for i in range(1, 15)], (r, .05), *[(r * i / 14, .05) for i in range(13, 0, -1)], (0, .05)], 60, "bone")
    rim = k.torus(r, .055, 72, 10, "orange").at(0, 0, .035)
    marks = [k.text(s, .22, .008, "graphite").subdivide(1).face("top").at(.48 * math.sin(math.radians(a)), .48 * math.cos(math.radians(a)), .055) for s, a in (("12", 0), ("3", 90), ("6", 180), ("9", 270))]
    marks += [k.box(.02, .07, .008, 0, 1, "graphite").at(0, .57, .056).rz(a) for a in range(0, 360, 30) if a % 90]
    hands = [k.box(w, n, .016, 0, 1, "graphite").subdivide(8).at(0, n / 2 - .06, .066).rz(a) for w, n, a in ((.06, .42, 128), (.04, .58, 200))]
    clock = draped((face + rim + k.Geo.join(*marks, *hands)).rz(-14).at(.12, edge + .16, top), edge, top)
    drip = k.sphere(.055, 14, 10, "bone").scale(1, 1, 1.7).at(.2, edge - .06, .16) + k.sphere(.16, 18, 8, "bone", .2).at(.18, edge - .22, .02)
    return [server, clock, drip]
