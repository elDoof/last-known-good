"""AFTERIMAGE card scenes: screens, burn-in, absence and the light left behind."""
import math

from cardkit import card, creature, k

CURSOR = ((0, 0), (0, -.95), (.22, -.74), (.37, -1.08), (.52, -1.01), (.37, -.68), (.68, -.68))


def poly_at(pts, size=1.0, x=0.0, z=0.0):
    return [(px * size + x, pz * size + z) for px, pz in pts]


def monitor(glass="black_glass", w=1.2, h=1.0, d=.95, mat="putty", **kw):
    """Monitor standing on its bottom edge at z=0, front of the frame at y=0."""
    return k.crt(w, h, d, mat, glass, **kw).at(0, 0, h / 2)


def glove(s=.3, pose="fist", mat="bone", cuff=1.4):
    """Gloved hand with a dark sleeve, wrist at the origin, fingers up, palm to the front."""
    sleeve = k.cyl(s * .40, s * cuff, .01, 18, "graphite").at(0, 0, -s * cuff) + k.cyl(s * .47, s * .22, .02, 18, mat).at(0, 0, -s * .16)
    return k.hand(s, pose, mat, "graphite") + sleeve


def window(w=1.0, h=.74, body="paper", bar="graphite", depth=.05):
    """Dialog window as a moulded slab, centred, front at y=-depth."""
    face = k.quad(w * .92, h * .15, bar, 0, h * .385) + k.quad(w * .92, h * .70, body, 0, -h * .085)
    face = face + k.quad(h * .10, h * .10, "putty", w * .405, h * .385, .003)
    face = face + k.print_text("x", h * .13, "graphite").at(w * .405, -.004, h * .395)
    return k.slab(k.rect2(w, h, .02), depth, .008, mat="putty") + face.at(0, -depth, 0)


def clip_band(pts, lo, hi):
    """Part of an (x, z) polygon between two heights."""
    for limit, sign in ((lo, 1), (hi, -1)):
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            da, db = (a[1] - limit) * sign, (b[1] - limit) * sign
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, limit))
        pts = out
    return pts


def dart(length=1.0, r=.05, fin="orange"):
    """Heavy dart pointing up +Z, tip at the origin's far end."""
    fins = k.ring(k.box(r * 3.4, r * .3, length * .26, .004, 1, fin, taper=(.5, 1)).at(r * 1.8, 0, length * .08), 4)
    return k.cyl(r * .6, length * .8, .004, 12, "graphite") + k.cyl(r, length * .3, .01, 14, "steel").at(0, 0, length * .42) \
        + k.cyl(r * .7, length * .3, .002, 12, "steel", r2=.002).at(0, 0, length * .72) + fins


@card("afterimage_strike", back="stripes", az=32, el=10, lens=45, fit=.96, light="drama")
def scanline():
    """One line of light leaves the glass and goes straight through a capacitor."""
    lines = k.Geo.join(*[k.quad(.90, .034, "led_white", 0, .25 - n * .078) for n in range(4)])
    screen = monitor() + lines.at(0, -.03, .56)
    beam = k.box(.92, 1.10, .040, .004, 1, "led_white").at(0, -.56, .60)
    can = k.cyl(.25, .58, .03, 30, "graphite") + k.box(.15, .02, .46, .004, 1, "label").at(.06, -.245, .29) + k.cyl(.235, .015, .004, 30, "paper").at(0, 0, .58)
    top = k.cyl(.25, .34, .02, 30, "graphite") + k.cyl(.225, .04, .015, 30, "steel").at(0, 0, .33) + k.box(.15, .02, .28, .004, 1, "label").at(.06, -.245, .15)
    bits = k.Geo.join(*[k.box(s, s, s * .4, .004, 1, "paper").rot(a, a * 2, a * 3).at(x, y, z) for s, a, x, y, z in ((.09, 20, -.42, -1.30, .72), (.07, 50, -.52, -1.15, .94), (.05, 80, .24, -1.42, .80), (.06, 35, -.36, -1.35, .52))])
    return [screen, beam, can.at(-.10, -1.10, 0), top.rot(x=12, y=-20).at(-.15, -1.16, .665), bits]


@card("afterimage_block", back="flat", az=-18, el=14, lens=45, fit=.67, light="dusk", target=(.02, -.2, .76))
def standby_light():
    """A monitor tucked up in bed. The little amber light is still on."""
    lids = k.Geo.join(*[k.tube([(x - .15, 0, .05), (x, 0, -.05), (x + .15, 0, .05)], .024, mat="led_white") for x in (-.22, .22)])
    lamp = k.disc(.085, "graphite", 24, .004) + k.dome(.055, .04, 18, 5, "led_amber").stand("front")
    lamp = lamp + k.ring(k.quad(.016, .055, "graphite", 0, .125, .004), 10, "y")
    head = (monitor(controls=False, chin=.24) + lids.at(0, -.03, .66) + lamp.at(.36, -.005, .155)).rx(-20).at(0, .1, .60)
    pillow = k.lumpy(k.box(1.9, .8, .46, .20, 5, "paper").subdivide(1), .05, 3).rx(-20).at(0, .60, .42)
    cover = k.lumpy(k.box(1.9, 1.5, .5, .16, 5, "graphite").subdivide(1), .045, 3.2, 4).at(0, -.78, .26)
    patch = k.Geo.join(*[k.box(.40, .38, .07, .02, 2, "paper").at(-.66 + i * .44, -.46 - j * .42, .485) for i in range(4) for j in range(3) if (i + j) % 2])
    fold = k.lumpy(k.box(1.95, .30, .20, .085, 4, "paper").subdivide(1), .02, 4, 2).at(0, -.16, .54)
    return [head, pillow, cover + patch, fold]


@card("afterimage_sig1", back="split", az=22, el=5, lens=40, fit=.80, light="drama", target=(.10, 0, .80))
def vertical_blank():
    """The picture is gone for a moment and there is a door in it. Someone is already leaving."""
    shell = k.slab(k.rect2(1.75, 1.55, .08, 4, 0, .775), .34, .03, [k.rect2(1.42, 1.26, .10, 5, 0, .80)], mat="putty").at(0, .34, 0)
    void = k.quad(1.5, 1.34, "black_glass", 0, .80) + k.quad(.66, 1.16, "led_white", .16, .76, .01)
    leaf = k.box(.62, .05, 1.12, .012, mat="paper").at(-.31, 0, 0)
    leaf = leaf + k.Geo.join(*[k.box(.42, .07, .40, .02, mat="putty").at(-.31, 0, z) for z in (-.27, .27)]) + k.sphere(.05, mat="graphite").at(-.55, -.06, 0)
    return [shell + void.at(0, .30, 0), leaf.rz(38).at(-.17, .16, .76), creature("afterimage", .34, -.42, -14, .62)]


@card("afterimage_sig2", back="rings", az=-16, el=9, fit=.84, light="catalogue")
def dead_pixel():
    """The one black square, found, and impossible to stop looking at."""
    field = k.quad(1.10, .82, "label").at(0, -.03, .66)
    rows = k.Geo.join(*[k.quad(1.10, .006, "putty_dark", 0, n * .082, .0012) for n in range(-4, 5)])
    cols = k.Geo.join(*[k.quad(.006, .82, "putty_dark", n * .082, 0, .0012) for n in range(-6, 7)])
    panel = monitor("label", 1.55, 1.30, .8) + field + (rows + cols).at(0, -.031, .66)
    big = k.disc(.40, "paper", 40) + k.Geo.join(*[k.quad(.010, .72, "graphite", x, 0, .002) + k.quad(.72, .010, "graphite", 0, x, .002) for x in (-.13, .13)])
    big = big + k.box(.26, .06, .26, .004, 1, "toner").at(0, -.03, 0) + k.quad(.252, .252, "toner").at(0, -.061, 0)
    rim = k.torus(.43, .055, 40, 10, "steel").rx(90)
    grip = k.cyl(.075, .62, .02, 18, "graphite") + k.cyl(.09, .10, .015, 18, "steel").at(0, 0, .60)
    glass = big + rim + grip.at(0, 0, -.68).at(0, 0, -.46)
    return [panel, glass.ry(-38).at(.16, -.34, .72)]


@card("ghosting", back="flat", az=20, el=12, fit=.94, light="catalogue")
def ghosting():
    """A closed window that keeps arriving in every place it has ever been."""
    out = []
    for n in range(9):
        t = n / 8
        x, z, y = -.95 + 1.55 * t, 1.05 + .62 * math.sin(t * 2.6) - .75 * t, -.16 * n
        body = "graphite" if n == 8 else "paper"
        out.append(window(.98, .74, body, "oxblood" if n == 8 else "graphite").ry(-10 + 14 * t).at(x, y, z))
    front = k.eye_lamps(.34, .085, "led_white", tilt=16, slit=.4).at(.60, -1.36, .55)
    return [*out, front]


@card("screen_tear", back="burst", az=20, el=7, lens=42, fit=.94, light="drama")
def screen_tear():
    """One screen in three slices, each with its own opinion of where you are."""
    dome = [(math.cos(a) * .44, -.20 + math.sin(a) * .36) for a in [n * math.pi / 12 for n in range(13)]]
    marks = ([k.poly([(-.44, -.55), (.44, -.55), (.44, -.21), (-.44, -.21)], "led_white", .006)],
             [k.poly(clip_band(dome, -.20, .20), "led_white", .006)], [k.disc(.155, "led_white", 28, .006).at(0, 0, .375)])
    out, tall = [], .42
    for n, (dx, dy, turn) in enumerate(((.20, -.10, -6), (-.20, .02, 5), (.16, -.14, -5))):
        lo = -.63 + n * tall
        gap = (.10 if n == 0 else .012, .10 if n == 2 else .012)
        shell = k.box(1.55, .8, tall * .97, .03, 2, "putty").at(0, .4, lo + tall / 2)
        glass = k.quad(1.26, tall - gap[0] - gap[1], "black_glass", 0, lo + tall / 2 + (gap[0] - gap[1]) / 2, .002)
        out.append((shell + glass + k.Geo.join(*marks[n])).rz(turn).at(dx, dy, .66 + n * .045))
    return out


@card("packet_loss", back="stripes", az=-24, el=3, lens=38, fit=.92, light="daylight")
def packet_loss():
    """A parcel with no bottom. The joke is halfway to the floor and the last letter has gone."""
    side = k.box(1.10, .05, .78, .01, mat="putty")
    walls = side.at(0, -.42, 0) + side.at(0, .42, 0) + k.box(.05, .84, .78, .01, mat="putty").at(-.53, 0, 0) + k.box(.05, .84, .78, .01, mat="putty").at(.53, 0, 0)
    lid = k.box(1.10, .88, .05, .01, mat="putty").at(0, 0, .38) + k.box(.20, .90, .06, .01, mat="graphite").at(0, 0, .385)
    tape = k.box(.20, .02, .30, .004, mat="graphite").at(0, -.447, .26) + k.quad(1.0, .70, "graphite").face("top").at(0, 0, .30)
    stick = k.label(.50, .32, "FRAGILE", bar="oxblood").at(.24, -.446, -.14)
    flaps = k.box(1.06, .04, .34, .01, mat="putty").at(0, 0, -.17).rx(-38).at(0, -.42, -.38)
    flaps = flaps + k.box(.04, .80, .34, .01, mat="putty").at(0, 0, -.17).ry(48).at(-.53, 0, -.38) + k.box(.04, .80, .34, .01, mat="putty").at(0, 0, -.17).ry(-40).at(.53, 0, -.38)
    box = (walls + lid + tape + stick + flaps).rot(x=-4, y=-30).at(-.35, 0, 1.72)
    keys = (("J", .22, .98, -24, 58), ("O", .56, .60, 20, 74), ("K", .18, .30, -14, 66), ("E", 1.12, .06, 40, 20))
    fallen = [k.keycap(c, .40).rot(x=rx, y=ry).at(x, -.30, z) for c, x, z, ry, rx in keys]
    return [box, *fallen]


@card("boss_key", back="grid", az=12, el=7, fit=.98, light="catalogue")
def boss_key():
    """It has always been a spreadsheet. The spreadsheet has fingers."""
    sheet = k.slab(k.rect2(1.7, 1.05, .02), .04, .008, mat="paper")
    marks = k.quad(1.62, .12, "graphite", 0, .435) + k.quad(.18, .98, "putty_dark", -.72, 0)
    for n in range(5):
        marks = marks + k.quad(1.62, .012, "graphite", 0, .24 - n * .16, .002)
    for x in (-.63, -.24, .15, .54):
        marks = marks + k.quad(.012, .98, "graphite", x, 0, .002)
    for i, j, wide in ((0, 0, .24), (1, 1, .20), (2, 0, .26), (0, 3, .28), (1, 4, .16), (2, 2, .22)):
        marks = marks + k.quad(wide, .05, "graphite", -.435 + i * .39, .16 - j * .16, .002)
    board = (sheet + marks.at(0, -.04, 0)).rx(-5).at(0, -.35, .56)
    hider = monitor("black_glass", 1.25, 1.0, .8).at(0, .05, .52) + k.eye_lamps(.42, .12, "led_white", tilt=-10, slit=.35).at(0, .02, 1.26)
    hands = [glove(.30, "grip", cuff=1.0).rz(180).rot(y=-s * 64).at(s * 1.04, -.46, .52) for s in (-1, 1)]
    return [board, hider, *hands]


@card("phosphor_burn", back="burst", az=-30, el=4, fit=.90, light="drama")
def phosphor_burn():
    """Nine years of staring. The tube has learned to do it back."""
    lid = [(math.cos(a) * .44, math.sin(a) * .235) for a in [n * math.pi / 16 for n in range(32)]]
    eye = [(x, z * (1 - .55 * (abs(x) / .44) ** 2.5)) for x, z in lid]
    mark = k.poly(eye, "black_glass", .004) + k.disc(.185, "led_white", 28, .008) + k.disc(.115, "black_glass", 24, .012)
    lash = k.Geo.join(*[k.quad(.03, .13, "black_glass", 0, .33, .004).ry(a) for a in (-52, -26, 0, 26, 52)])
    tube = monitor("led_white", 1.4, 1.15, 1.0) + (mark + lash).at(0, -.02, .62)
    puffs = [((.10, .55, 1.25), .13), ((.02, .52, 1.42), .17), ((.18, .5, 1.60), .20), ((-.02, .5, 1.78), .15), ((.34, .55, 1.72), .13)]
    return [tube.rot(x=-6, y=4), k.blob(puffs, .035, "graphite")]


@card("reordered_packets", back="rings", az=-8, el=9, lens=45, fit=.90, light="daylight")
def reordered_packets():
    """A hand of post, held with confidence, in the wrong order."""
    out = []
    for n, digit in enumerate("3142"):
        shape = k.slab(k.rect2(.70, 1.05, .03), .03, .008, mat="paper") + k.box(.10, .012, 1.05, .002, 1, "graphite").at(.29, -.028, 0)
        number = k.print_text(digit, .40, "graphite").at(-.14, 0, .28) + k.quad(.20, .025, "graphite", -.15, .04) + k.quad(.26, .025, "graphite", -.12, -.04)
        out.append((shape + number.at(0, -.031, 0)).at(0, -.05 * n, .98).ry(-42 + n * 28))
    hand = glove(.62, "fist", cuff=1.0).at(0, -.36, -.30)
    return [k.Geo.join(*out), hand]


@card("dropped_frame", back="split", az=8, el=8, fit=.86, light="drama")
def dropped_frame():
    """Five frames of film. The dart goes through the one nobody drew."""
    out, size, step = [], .74, 17
    for n in range(-2, 3):
        holes = [k.rect2(.07, .09, .015, 2, x, z) for x in (-.27, -.09, .09, .27) for z in (-.49, .49)]
        if n == 0:
            holes = [k.rect2(.62, .74, .03, 2), *holes]
        cell = k.slab(k.rect2(size * .99, 1.16, .004), .03, .003, holes, mat="graphite")
        if n:
            spot = (n + 2) * .09 - .18
            cell = cell + (k.quad(.62, .74, "paper") + k.poly(poly_at(CURSOR, .42, spot - .12, .22), "graphite", .002)).at(0, -.03, 0)
        out.append(cell.at(0, 0, 0).at(0, 2.4, 0).rz(-n * step).at(0, -2.4, .75))
    shaft = dart(1.9, .10, "teal").aim((.35, .92, -.10)).at(-.38, -1.0, .84)
    return [*out, shaft]


@card("interlacing", back="grid", az=15, el=3, lens=45, fit=1.03, light="drama")
def interlacing():
    """Every other line of a man in a hat. They keep aiming at the lines in between."""
    tall, step, miss = .088, .165, .055
    rows = [(.88, "graphite"), (.86, "graphite"), (.76, "graphite"), (.52, "graphite"), (.23, "paper"), (.35, "paper"), (.40, "paper"), (.70, "toner"), (.42, "toner"), (.36, "toner")]
    out = []
    for n, (r, mat) in enumerate(rows):
        z = .02 + n * step + (miss if n > 5 else 0)
        out.append(k.cyl(r, tall, .012, 44, mat).scale(1, .62, 1).at(0, 0, z))
        if n in (1, 2, 3):  # The shirt front, one line at a time.
            out.append(k.box((.10, .20, .30)[n - 1], .05, tall * .98, .004, 1, "paper").at(0, -r * .62 + .010, z + tall / 2))
    face = .02 + 6 * step + miss + tall / 2
    eyes = [k.box(.13, .06, .066, .012, 2, "toner").at(x, -.228, face - .004) for x in (-.15, .15)]
    mouth = k.box(.15, .05, .020, .002, 1, "toner").at(.02, -.205, .02 + 5 * step + tall / 2)
    shaft = dart(2.5, .060, "graphite").aim((1, .06, 0)).at(-1.34, -.06, .02 + 5 * step + tall + (step - tall + miss) / 2)
    return [*out, *eyes, mouth, shaft]


@card("tailgating", back="flat", az=-30, el=4, lens=42, fit=.93, light="dusk")
def tailgating():
    """A box walks up to a locked door. Somebody is kind enough to hold it."""
    box = k.box(1.05, .85, .84, .02, mat="putty") + k.box(.18, .87, .86, .01, mat="putty_dark")
    slot = k.slab(k.rect2(.56, .19, .09), .012, .003, mat="graphite").at(0, -.44, .19) + k.eye_lamps(.24, .068, "led_white", tilt=10, slit=.4).at(0, -.455, .19)
    note = k.label(.36, .22, "THIS WAY UP", bar="graphite").rot(y=180).at(.28, -.437, -.22)
    legs = k.limb([(-.24, 0, .66), (-.40, -.28, .42), (-.34, -.10, .12)], .085, mat="graphite") + k.foot(.24, .40, .13).at(-.34, -.14, 0)
    legs = legs + k.limb([(.24, 0, .66), (.40, -.10, .42), (.56, .26, .26)], .085, mat="graphite") + k.foot(.24, .40, .13).rot(x=-30, z=-20).at(.56, .22, .12)
    walker = (box + slot + note).rot(y=-7, x=4).at(0, 0, 1.08)
    door = k.box(.10, .95, 2.0, .01, mat="putty").at(0, .47, 1.0) + k.box(.12, .34, .46, .01, mat="black_glass").at(0, .50, 1.52)
    lock = k.box(.06, .16, .30, .015, mat="graphite").at(-.06, .12, .98) + k.box(.02, .10, .07, .004, mat="led_green").at(-.095, .12, 1.05)
    hand = glove(.26, "grip", cuff=1.6).rot(y=-90, z=8).at(.34, -.02, 1.36)
    return [walker, legs, (door + lock).rz(-16).at(.98, .02, 0), hand.at(.72, .06, 0)]


@card("dotfile", back="sun", az=18, el=6, fit=.97, light="drama")
def dotfile():
    """A folder standing behind its own full stop."""
    shape = [(-.72, -.55), (.72, -.55), (.72, .46), (.02, .46), (-.06, .62), (-.60, .62), (-.72, .50)]
    folder = k.slab(k.round2(shape, .05), .07, .015, mat="yellowed") + k.slab(k.rect2(1.36, .96, .03), .03, .008, mat="paper").at(.03, .06, .02)
    eyes = k.slab(k.rect2(.62, .24, .11), .012, .003, mat="graphite").at(-.02, -.07, .27) + k.eye_lamps(.26, .08, "led_white", tilt=-14, slit=.3).at(-.02, -.085, .27)
    ball = k.sphere(.50, 40, 24, "black_glass").at(.12, -.62, .50)
    hands = [glove(.24, "grip", cuff=.9).rz(180).rot(y=-s * 60).at(.12 + s * .60, -.84, .50) for s in (-1, 1)]
    feet = [k.foot(.24, .36, .12, "graphite").at(x, -.12, 0) for x in (-.42, .52)]
    return [(folder + eyes).rot(x=-4, y=4).at(0, 0, .74), ball, *hands, *feet]
