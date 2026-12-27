"""AFTERIMAGE card scenes, second half: borrowed logins, patience, and things that are still there."""
import math
import random

from art.afterimage import dart, glove, monitor, window
from cardkit import card, creature, k


def sector(r, a, b, steps=30):
    """Pie slice outline between two angles in degrees, counter-clockwise."""
    arc = [math.radians(a + (b - a) * n / steps) for n in range(steps + 1)]
    return [(0, 0)] + [(math.cos(t) * r, math.sin(t) * r) for t in arc]


def star(r, inner=.45):
    """Five-pointed star outline, first point up."""
    turns = [math.pi / 2 + n * math.pi / 5 for n in range(10)]
    return [(math.cos(t) * r * (inner if n % 2 else 1), math.sin(t) * r * (inner if n % 2 else 1)) for n, t in enumerate(turns)]


def bone(a, b, r=.04):
    """One dry finger bone from a to b."""
    ends = k.sphere(r * 1.25, 14, 8, "bone").at(*a) + k.sphere(r * 1.15, 14, 8, "bone").at(*b)
    return k.segment(a, b, r * .8, r * .7, "bone") + ends


@card("session_hijacking", back="stripes", az=-14, el=5, lens=50, fit=.60, light="catalogue", target=(.10, 0, .02))
def session_hijacking():
    """Your badge, with somebody else's idea of your face."""
    badge = k.slab(k.rect2(1.25, 1.6, .09, 4), .05, .015, [k.rect2(.34, .08, .035, 3, 0, .69)], mat="paper")
    shoulders = [(math.cos(a) * .42, -.46 + math.sin(a) * .26) for a in [n * math.pi / 14 for n in range(15)]]
    print_ = k.quad(1.25, .21, "graphite", 0, .485) + k.print_text("LOGGED IN", .15, "label", lift=.003).at(0, 0, .49)
    print_ = print_ + k.quad(.98, .84, "graphite", 0, -.05, .002) + k.poly(shoulders, "led_white", .004) + k.disc(.33, "led_white", 36, .005).at(0, 0, .03)
    print_ = print_ + k.quad(.66, .045, "graphite", -.16, -.58) + k.quad(.44, .045, "graphite", -.27, -.67)
    specs = k.Geo.join(*[k.torus(.125, .030, 28, 8, "toner").rx(90).at(x, -.05, .08) for x in (-.155, .155)]) + k.box(.08, .04, .04, .01, 1, "toner").at(0, -.05, .09)
    specs = specs + k.Geo.join(*[k.disc(.105, "led_white", 26).at(x, -.055, .08) + k.disc(.040, "toner", 18).at(x + .02, -.060, .07) for x in (-.155, .155)])
    brows = k.Geo.join(*[k.box(.24, .05, .06, .02, 2, "toner").ry(s * 14).at(s * .16, -.05, .27) for s in (-1, 1)])
    nose = k.sphere(.095, 20, 12, "orange", 1.35).at(0, -.11, -.01)
    tache = k.blob([((s * x, -.08, -.155 - x * x * .9), .062 - x * .12) for s in (-1, 1) for x in (.03, .09, .15, .21, .26)], .02, "toner")
    strap = k.Geo.join(*[k.box(.17, .02, .9, .004, 1, "teal").at(0, 0, .45).ry(s * 14).at(s * .03, -.02 - s * .03, .70) for s in (-1, 1)])
    face = (print_ + specs + brows + nose + tache).at(0, -.05, 0)
    hand = glove(.44, "grip", cuff=1.6).rz(180).rot(y=-58).at(.86, -.20, -.62)
    return [(badge + face + strap).ry(6), hand]


@card("advanced_persistent_threat", back="flat", az=-20, el=9, lens=34, fit=.72, light="dusk", target=(.0, 0, 1.24))
def advanced_persistent_threat():
    """Eleven years in the network. It has a parking space."""
    lines = k.Geo.join(*[k.box(.13, 3.0, .02, .004, 1, "paper").at(x, 0, .01) for x in (-1.35, 1.35)]) + k.box(2.83, .13, .02, .004, 1, "paper").at(0, 1.5, .01)
    plate = k.slab(k.rect2(1.75, .74, .06, 4), .05, .012, mat="paper") + k.slab(k.rect2(1.66, .65, .04, 4), .006, 0, [k.rect2(1.58, .57, .03, 4)], mat="graphite").at(0, -.05, 0)
    words = k.print_text("RESERVED", .29, "graphite").at(0, -.052, .10) + k.print_text("11 YEARS", .20, "graphite").at(0, -.052, -.19)
    sign = (plate + words).scale(1.20).ry(-4).at(-.12, 1.05, 2.22) + k.cyl(.06, 1.9, .01, 14, "steel").at(-.12, 1.14, 0)
    return [creature("drive_spider", 0, -.25, 12, 1.05), lines, sign]


@card("print_screen", back="grid", az=20, el=6, lens=42, fit=.90, light="daylight")
def print_screen():
    """The printer is silent. The clipboard has a whole screen clamped to it, looking surprised."""
    board = k.slab(k.rect2(1.45, 1.75, .09, 4), .06, .015, mat="graphite") + k.slab(k.rect2(1.24, 1.44, .01, 1), .012, .002, mat="paper").at(.02, -.06, -.08)
    eyes = k.Geo.join(*[k.disc(.095, "led_white", 28, .004).at(x, 0, .04) for x in (-.21, .21)]) + k.disc(.05, "led_white", 20, .004).at(0, 0, -.21)
    shot = window(1.12, .92, "black_glass", "graphite", .07) + eyes.at(0, -.07, 0)
    clip = k.box(.62, .15, .20, .03, 3, "steel") + k.box(.74, .05, .12, .015, 2, "steel").at(0, -.05, -.13)
    clip = clip + k.torus(.13, .030, 28, 10, "steel").rx(90).at(0, 0, .17)
    key = (k.keycap(None, .56, 1.6) + k.print_text("PRINT", .22, "toner").face("top").at(0, .03, .351)).rot(x=52, z=-6).at(.60, -.62, .16)
    return [(board + shot.ry(-5).at(0, -.075, .0) + clip.at(0, -.09, .78)).rot(x=-12, y=7).at(0, 0, .92), key]


def pigeon():
    """City pigeon facing -Y, feet at z=0, with the white collar tabs of a prosecutor."""
    trunk = k.blob([((0, 0, .46), .29), ((0, -.15, .55), .26), ((0, .20, .40), .23), ((0, .40, .33), .14), ((0, -.24, .74), .17), ((0, -.27, .90), .14)], .028, "graphite", 3)
    head = k.sphere(.155, 24, 14, "graphite").at(0, -.30, 1.02) + k.cyl(.05, .17, .004, 12, "bone", r2=.012).aim((0, -1, -.35)).at(0, -.43, 1.00)
    head = head + k.sphere(.04, 12, 8, "bone", .7).at(0, -.45, 1.045)
    eye = k.disc(.066, "label", 24, .004) + k.disc(.034, "toner", 18, .008)
    eyes = eye.face("left").at(.150, -.33, 1.06) + eye.face("right").at(-.150, -.33, 1.06)
    feather = k.slab(k.round2([(-.26, .10), (.10, -.16), (.62, -.20), (.66, -.12), (.18, .16)], .03), .05, .015, mat="putty")
    bars = k.poly([(.16, -.17), (.24, -.175), (.28, .10), (.20, .14)], "toner", .052) + k.poly([(.34, -.18), (.42, -.185), (.42, .03), (.35, .07)], "toner", .052)
    wings = (feather + bars).face("left").at(.25, 0, .48) + (feather + bars).mirror().face("right").at(-.25, 0, .48)
    tail = k.box(.22, .52, .05, .02, 2, "graphite", taper=(1, 1)).rx(16).at(0, .62, .24)
    tabs = k.Geo.join(*[k.box(.085, .03, .30, .008, 1, "paper").rot(x=10, y=s * 9).at(s * .055, -.425, .68) for s in (-1, 1)]) + k.torus(.155, .035, 24, 8, "paper").rx(18).at(0, -.27, .84)
    feet = k.Geo.join(*[k.tube([(x, 0, .26), (x, .02, .03)], .022, 8, "orange", 0) + k.Geo.join(*[k.tube([(x, .02, .03), (x + dx, dy, .018)], .018, 8, "orange", 0) for dx, dy in ((-.08, -.12), (0, -.16), (.08, -.12), (0, .10))]) for x in (-.11, .11)])
    return trunk + head + eyes + wings + tail + tabs + feet


@card("refresh_rate", back="rings", az=22, el=5, lens=45, fit=.86, light="daylight", target=(-.02, 0, 1.22))
def refresh_rate():
    """The only witness who can see it flicker, and it is about to say so."""
    bands = k.Geo.join(*[k.quad(1.36, .085, "black_glass", 0, .30 - n * .17, .004) for n in range(4)])
    screen = monitor("led_white", 1.75, 1.15, 1.0) + bands.at(0, -.02, .62)
    return [screen, pigeon().rz(-62).at(.18, .26, 1.14)]


@card("double_buffering", back="split", az=-14, el=6, lens=42, fit=.90, light="catalogue")
def double_buffering():
    """The front screen shows a star. Behind it the next one is still being drawn."""
    front = monitor("led_white") + k.poly(star(.36), "black_glass", .006).at(0, -.02, .55)
    pts = star(.36)[:8]
    back = monitor("led_white") + k.tube([(x, 0, z) for x, z in pts], .026, 8, "black_glass", 0).at(0, -.03, .55)
    tip = (pts[-1][0], -.06, pts[-1][1] + .55)
    pencil = k.cyl(.004, .14, 0, 12, "bone", r2=.062) + k.cyl(.062, 1.0, .004, 6, "graphite").at(0, 0, .14) + k.cyl(.002, .055, 0, 10, "toner", r2=.026)
    hold = glove(.36, "grip", cuff=1.8).rot(y=-38).at(tip[0] + .52, -.14, tip[2] + .02)
    stand = k.box(1.15, .8, .80, .02, 2, "graphite").at(.56, .82, .40)
    return [front.rz(8).at(-.46, -.62, 0), (back + pencil.aim((.72, -.40, .42)).at(*tip) + hold).rz(-6).at(.56, .40, .80), stand]


@card("lag_compensation", back="flat", az=-30, el=5, lens=38, fit=.86, light="catalogue", target=(.12, -.15, 0))
def lag_compensation():
    """The arrow missed. The target is being repainted around it."""
    wall = k.slab(k.rect2(2.7, 1.75, .04), .12, .02, mat="putty") + k.screws(2.5, 1.55, .04)
    rings = k.Geo.join(*[k.disc(r, "graphite" if n % 2 == 0 else "paper", 44, .004 + n * .003) for n, r in enumerate((.66, .53, .40, .27, .14))])
    fresh = k.Geo.join(*[k.slab(k.circle2(r, 40), .008, 0, [k.circle2(r - .085, 40)], mat="pcb_green") for r in (.17, .36)])
    drips = k.Geo.join(*[k.capsule(.030, h, 10, 3, "pcb_green").at(x, -.012, z - h) for x, z, h in ((-.19, -.24, .24), (.02, -.31, .38), (.20, -.20, .18))])
    spot, aim = (.70, -.12, -.02), (-.34, 1, -.12)
    size = math.sqrt(sum(a * a for a in aim))
    arrow = dart(1.0, .060, "yellowed").aim(aim).at(*[spot[i] - aim[i] / size * .96 for i in range(3)])
    brush = k.cyl(.075, .16, .02, 14, "pcb_green", r2=.085) + k.cyl(.07, .12, .01, 14, "steel").at(0, 0, .15) + k.cyl(.040, .70, .01, 12, "graphite").at(0, 0, .26)
    hand = glove(.36, "grip", cuff=1.6).rz(190).rot(y=-40).at(.42, -.46, .62)
    return [wall, rings.at(-.62, -.12, .06), (fresh + drips).at(.70, -.12, -.02), arrow, brush.aim((.40, -.42, .72)).at(.92, -.15, .20), hand.at(.62, -.02, -.12)]


@card("bufferbloat", back="rings", az=10, el=4, lens=40, fit=.92, light="drama", target=(.20, 0, 1.10))
def bufferbloat():
    """The old waiting cursor, filled with post. Express: one letter per century gets through."""
    def girth(u):
        return .07 + .60 * math.sin(math.pi * .62 * u)

    def letter(x, y, z, turn, back=True, w=.50, h=.34):
        g = k.slab(k.rect2(w + .055, h + .055, .01, 1), .012, .002, mat="toner").at(0, .012, 0) + k.slab(k.rect2(w, h, .008, 1), .014, .003, mat="paper")
        if back:
            g = g + k.tube([(-w * .48, -.016, h * .46), (0, -.016, -.03), (w * .48, -.016, h * .46)], .012, 6, "toner", 0) + k.disc(.045, "oxblood", 16, .006).at(0, -.022, -.02)
        else:
            g = g + (k.quad(.09, .10, "toner", w * .34, h * .22) + k.quad(.22, .028, "toner", -.04, -.03) + k.quad(.16, .028, "toner", -.07, -.10)).at(0, -.015, 0)
        return g.rot(y=turn).at(x, y, z)
    neck, tall = 1.16, .84
    side = [(girth(1 - n / 12), neck - tall * (1 - n / 12)) for n in range(13)] + [(girth(n / 12), neck + tall * n / 12) for n in range(1, 13)]
    glass = k.lathe(side, 44, "graphite", 180) + k.Geo.join(*[k.tube([(s * r, 0, z) for r, z in side], .034, 10, "paper", 0) for s in (-1, 1)])
    glass = glass + k.tube([(-.70 * girth(u), -.68 * girth(u), neck - tall * u) for u in (.50, .60, .70, .80, .90)], .018, 8, "led_white", 0)
    stand = k.cyl(.86, .07, .02, 48, "graphite") + k.cyl(.80, .27, .03, 48, "putty").at(0, 0, .05) + k.cyl(.80, .18, .03, 48, "putty").at(0, 0, 1.99) + k.cyl(.70, .07, .02, 44, "graphite").at(0, 0, 2.16)
    stand = stand + k.Geo.join(*[k.cyl(.045, 1.74, .01, 16, "putty").at(x, .28, .28) + k.sphere(.085, 16, 10, "putty").at(x, .28, neck) for x in (-.72, .72)])
    plate = k.box(1.04, .24, .22, .012, 1, "toner").at(0, -.73, .19) + k.print_text("EXPRESS", .19, "led_white", lift=.003).at(0, -.85, .19)
    queue = [letter(*spot) for spot in ((-.16, -.04, 1.85, 24), (.22, -.04, 1.88, -20, False), (0, -.10, 1.40, 58), (-.37, -.12, 1.76, -12, False), (.37, -.14, 1.78, 19), (-.22, -.18, 1.57, -36), (.24, -.22, 1.57, 32, False), (.02, -.28, 1.75, 7))]
    through = k.cyl(.052, .34, .008, 16, "paper").at(0, -.08, 1.02) + k.cyl(.056, .05, .004, 16, "toner").at(0, -.08, 1.12) + letter(-.06, -.20, .54, -14)
    timer = k.Geo.join(glass, stand, plate, *queue, through).rot(y=-6, about=(-.86, 0, 0))
    wobble = [k.box(.022, .02, h, .004, 1, "toner").ry(-6).at(x, 0, z) for x, z, h in ((-1.13, 1.86, .34), (-1.22, 1.84, .20))]
    return [timer, *wobble, glove(.60, "point", cuff=1.3).rot(y=-78).at(1.19, -.30, 1.30)]


@card("rootkit", back="flat", az=-24, el=2, lens=36, fit=.92, light="drama")
def rootkit():
    """The system says no, in your voice. The system is mostly underneath."""
    rng, out = random.Random(5), []
    for n in range(15):
        a = math.tau * n / 15 + rng.uniform(-.15, .15)
        reach, low = rng.uniform(.65, 1.15), rng.uniform(.02, .16)
        c, s = math.cos(a), math.sin(a)
        pts = [(c * .16, s * .16 + .25, 1.22), (c * .30, s * .30 + .15, .92), (c * reach * .55, s * reach * .5 + .05, .66), (c * reach * .75, s * reach * .7, .34), (c * reach * 1.12, s * reach, low)]
        out.append(k.tube(pts, .115, 9, "graphite", 7, size=lambda t: 1.0 - .90 * t))
        if n % 2:
            tip = pts[3]
            out.append(k.tube([pts[2], (tip[0] * .8 + rng.uniform(-.2, .2), tip[1], .30), (tip[0] * .7 + rng.uniform(-.3, .3), tip[1] - .1, .03)], .055, 7, "graphite", 6, size=lambda t: 1.0 - .85 * t))
    core = k.lumpy(k.sphere(.44, 24, 14, "graphite", .9), .07, 5, 2).at(0, .18, .92)
    eyes = [k.eye_lamps(g, r, "led_white", tilt=16, slit=.35).rz(z).at(x, y, h) for g, r, x, y, h, z in ((.30, .100, -.04, -.36, .84, -10), (.19, .062, -.50, -.30, .56, -24), (.18, .058, .40, -.32, .50, 8))]
    top = monitor("led_white", 1.25, 1.0, .85) + k.print_text("NO.", .42, "black_glass").at(0, -.03, .54)
    return [*out, core, *eyes, top.rot(x=3, y=7).at(0, -.14, 1.16)]


@card("motion_blur", back="burst", az=20, el=9, lens=26, fit=.86, light="drama")
def motion_blur():
    """Where the fist was, five times, and where it is now."""
    out = []
    for n in range(6):
        t = n / 5
        x, y, z, s = .92 - 1.10 * t, 1.9 - 2.5 * t ** .9, 1.22 - .52 * t + .14 * math.sin(t * 3), .50 + .08 * t
        fist = k.hand(s, "fist", "bone" if n == 5 else "putty", "graphite")
        out.append(fist.aim((-.32, -1, -.14)).at(x, y, z))
    rods = [k.cyl(.020, 2.6, .001, 8, "toner", r2=.004).aim((.40, 1, .20)).at(-.18 + dx, -.35, .70 + dz) for dx, dz in ((-.34, .10), (-.26, .46), (.22, -.12), (.42, .10), (.0, .58), (-.10, -.20))]
    return [*out, *rods]


@card("kill_screen", back="grid", az=-20, el=9, lens=40, fit=.94, light="drama")
def kill_screen():
    """The left half is level 256. The right half has started to come out."""
    rng = random.Random(3)
    walls = ((0, 0, 5, 1), (0, 0, 1, 7), (0, 6, 5, 1), (2, 2, 2, 1), (2, 2, 1, 3), (4, 4, 1, 2))
    maze = [k.quad(w * .115 - .035, h * .115 - .035, "led_white", -.60 + (i + w / 2) * .115, 1.06 - (j + h / 2) * .115, .012) for i, j, w, h in walls]
    maze += [k.disc(.020, "led_white", 12, .012).at(-.60 + (i + .5) * .115, 0, 1.06 - (j + .5) * .115) for i, j in ((1, 1), (2, 1), (3, 1), (1, 3), (1, 4), (1, 5), (3, 3), (3, 5))]
    screen = monitor("black_glass", 1.6, 1.3, .9) + k.Geo.join(*maze).at(0, -.03, 0)

    def tile(size, dark):
        glyph = k.print_text(rng.choice("9F4K7XZ3E8H2R6"), size * .92, "led_white" if dark else "toner")
        return k.box(size, size * .34, size, size * .05, 1, "toner" if dark else "paper") + glyph.at(0, -size * .172, 0)
    out = [screen]
    for i in range(4):
        for j in range(5):
            t = rng.uniform(0, 1) * (i + 1) / 4
            out.append(tile(.155, (i + j) % 3 == 0).rot(rng.uniform(-30, 30) * t, rng.uniform(-30, 30) * t, rng.uniform(-30, 30) * t).at(.08 + i * .165 + t * .10, -.05 - t * .30, 1.02 - j * .165 - t * .10))
    for n in range(34):
        x, y = .95 + rng.gauss(0, .30), -.42 + rng.gauss(0, .20)
        high = max(0, .62 - abs(x - .92) * .95 - abs(y + .40) * .6)
        s = rng.uniform(.17, .25)
        out.append(tile(s, n % 3 == 0).rot(rng.uniform(-70, 20), rng.uniform(-60, 60), rng.uniform(-40, 40)).at(x, y, s * .5 + rng.random() * high))
    return out


@card("frame_skip", back="burst", az=-18, el=5, lens=48, fit=.90, light="daylight")
def frame_skip():
    """A stopwatch with ten seconds missing. The hand has already jumped the gap."""
    a, b = 18, 74
    body = k.slab(sector(.86, b, a + 360, 60), .24, .03, mat="steel") + k.slab(sector(.74, b + 1, a + 359, 60), .012, 0, mat="paper").at(0, -.24, 0)
    marks = [k.quad(.045 if n % 3 == 0 else .025, .16 if n % 3 == 0 else .09, "graphite", 0, .62, .004).ry(n * 30) for n in range(12) if n not in (1, 2)]
    digits = [k.print_text(s, .19, "graphite").at(x, -.002, z) for s, x, z in (("60", 0, .42), ("30", 0, -.42), ("45", -.42, 0))]
    hand = k.poly([(-.045, -.16), (.045, -.16), (.018, .58), (-.018, .58)], "toner", .03).ry(84) + k.cyl(.075, .05, .01, 20, "toner").stand("front")
    crown = k.cyl(.09, .16, .01, 16, "steel").at(0, .12, .84) + k.cyl(.14, .13, .02, 18, "steel").at(0, .12, .98) + k.torus(.19, .035, 24, 8, "steel").rx(90).at(0, .12, 1.20)
    watch = body + (k.Geo.join(*marks, *digits) + hand).at(0, -.252, 0) + crown
    mid = math.radians((a + b) / 2)
    piece = k.slab(sector(.86, a + 1, b - 1, 14), .24, .03, mat="steel") + k.slab(sector(.74, a + 3, b - 3, 14), .012, 0, mat="paper").at(0, -.24, 0)
    piece = piece + k.Geo.join(*[k.quad(.025, .09, "graphite", 0, .62, .256).ry(n * 30) for n in (1, 2)])
    slip = piece.at(-math.cos(mid) * .5, 0, -math.sin(mid) * .5).rot(x=14, y=22).at(math.cos(mid) * .98, -.20, math.sin(mid) * .90)
    return [watch.at(0, 0, .9), slip.at(0, 0, .9)]


@card("remote_desktop", back="sun", az=12, el=5, lens=45, fit=.84, light="drama", target=(0, 0, 1.36))
def remote_desktop():
    """The pop-up waves. The pop-up would like it known that it is not the one waving."""
    bar = k.box(1.70, .11, .11, .02, 2, "graphite").at(0, 0, 2.10) + k.box(.11, .90, .11, .02, 2, "graphite").at(0, 0, 2.15)
    ends = (((-.78, 0, 2.08), (-.68, -.44, 1.02)), ((.78, 0, 2.08), (.76, -.30, 1.26)), ((-.34, 0, 2.08), (-.40, -.22, 1.32)), ((.34, 0, 2.08), (.40, -.22, 1.32)))
    strings = k.Geo.join(*[k.tube([a, b], .017, 6, "toner", 0) for a, b in ends])
    hand = glove(.62, "grip", cuff=1.0).rot(y=180).at(0, .20, 2.60)
    return [creature("popup", 0, 0, 6, 1.0), bar, strings, hand]


@card("hall_of_mirrors", back="flat", az=7, el=3, lens=30, fit=.80, light="drama")
def hall_of_mirrors():
    """A screen in a screen in a screen. The one at the far end is looking back."""
    out = []
    for n in range(10):
        s = .765 ** n
        frame = k.slab(k.rect2(2.1, 1.7, .16, 6), .22, .035, [k.rect2(1.74, 1.34, .13, 6)], mat="putty")
        inner = k.slab(k.rect2(1.80, 1.40, .14, 6), .10, 0, [k.rect2(1.64, 1.24, .12, 6)], mat="toner").at(0, .06, 0)
        out.append((frame + inner).scale(s).ry(-n * 8).at(.03 * n, .30 * n, .02 * n))
    end = k.quad(.5, .4, "toner").at(.28, 2.75, .18) + k.Geo.join(*[k.disc(.026, "led_white", 16, .01).at(.27 + x, 2.74, .19) for x in (-.045, .045)])
    return [*out, end]


@card("idle_timeout", back="sun", az=48, el=9, lens=42, fit=.74, light="dusk", target=(.02, .25, .36))
def idle_timeout():
    """The user is still at the desk. The user has been at the desk for some time."""
    mouse = k.mouse_body(1.35, "graphite") + k.tube([(0, -.66, .16), (.05, -.95, .05), (-.25, -1.25, .04), (-.7, -1.35, .04)], .030, 8, "graphite")
    wrist, out = (.03, .72, .50), []
    fingers = ((-.27, .16, -.40, .30), (-.10, .10, -.62, .31), (.08, .10, -.60, .31), (.25, .18, -.42, .27))
    for x, y0, y1, z1 in fingers:
        knuckle = (x, y0, .66)
        mid, far = (x * 1.08, y0 - .30, .64), (x * 1.10, (y0 - .30 + y1) / 2 - .02, .51)
        tip = (x * 1.10, y1, z1)
        out += [bone((x * .45, .60, .54), knuckle, .042), bone(knuckle, mid, .046), bone(mid, far, .040), bone(far, tip, .034)]
    out += [bone((-.10, .56, .50), (-.34, .34, .42), .044), bone((-.34, .34, .42), (-.42, .06, .26), .040), bone((-.42, .06, .26), (-.41, -.16, .15), .034)]
    out += [k.sphere(.062, 12, 8, "bone").at(wrist[0] + dx, wrist[1] + dy, wrist[2] + dz) for dx, dy, dz in ((-.08, 0, 0), (.04, .01, .02), (-.02, -.08, .03), (.12, -.05, 0))]
    out += [bone((-.06, .80, .50), (-.10, 1.45, .40), .060), bone((.09, .80, .50), (.10, 1.45, .40), .050)]
    sleeve = k.cyl(.30, .75, .03, 26, "graphite").aim((0, 1, -.12)).at(0, 1.30, .42) + k.cyl(.265, .20, .02, 26, "paper").aim((0, 1, -.12)).at(0, 1.18, .435)
    hub, rim = (.62, .30, .30), [(.98, .30, .02), (.88, .02, .02), (.58, -.16, .02), (.30, -.05, .40), (.22, .30, .58), (.40, .66, .52), (.74, .62, .02)]
    web = [k.tube([hub, p], .006, 5, "bone", 0) for p in rim]
    for f in (.35, .62, .88):
        ring = [tuple(hub[i] + (p[i] - hub[i]) * f for i in range(3)) for p in rim]
        web += [k.tube([a, b], .005, 5, "bone", 0) for a, b in zip(ring, ring[1:])]
    return [mouse, k.Geo.join(*out), sleeve, k.Geo.join(*web)]
