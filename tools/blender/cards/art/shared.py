"""Shared cards, first half: the stationery cupboard, armed."""
import math

from cardkit import card, creature, k

from art._office import arm, envelope, mug, sheet, spokes, staple, tie, tower_block


@card("heavy_stapler", back="burst", az=-42, el=7, fit=1.0, lens=32, light="drama")
def heavy_stapler():
    """Jaws open, mid-lunge, staples already in the air."""
    base = k.box(1.9, .4, .1, .03, mat="graphite").at(0, 0, .05) + k.box(.3, .3, .03, .01, mat="steel").at(-.78, 0, .115)
    base += k.box(.34, .34, .36, .05, mat="dark_steel", taper=(.7, .9)).at(.72, 0, .26)
    shell = k.slab([(-.98, .1), (.86, .1), (.95, .3), (.72, .5), (-.3, .44), (-.98, .3)], .42, .05, seg=3, mat="putty").at(0, .21, 0)
    magazine = k.box(1.76, .27, .13, .015, mat="steel").at(-.08, 0, .06)
    badge = k.label(.66, .15, "40 SHEETS", bar=None, lines=0).at(-.1, -.212, .28)
    jaw = (shell + magazine + badge).rot(y=27, about=(.72, 0, .12)).at(0, 0, .18)
    shots = [staple(.26, .2, .024).rot(x=a, y=b, z=c).at(*p) for a, b, c, p in
             ((80, 20, -30, (-1.28, -.18, .52)), (120, -40, 10, (-1.5, .1, .86)), (40, 70, 40, (-1.42, -.3, .2)))]
    return [base, jaw, k.Geo.join(*shots)]


@card("hole_punch", back="split", az=-50, el=17, fit=1.06, lens=36, light="drama")
def hole_punch():
    """It has been practising on a disk."""
    body = k.box(1.3, 1.0, .14, .04, mat="graphite").at(0, .3, .07) + k.box(1.16, .34, .34, .05, mat="graphite").at(0, .5, .34)
    for s in (-1, 1):
        body += k.cyl(.12, .5, .02, 20, "steel").at(s * .34, .12, .16) + k.torus(.15, .035, 20, 8, "dark_steel").at(s * .34, .12, .42)
    jaw = k.slab(k.round2([(-.72, .46), (-.1, .56), (.42, .86), (.86, 1.3), (.8, 1.42), (.62, 1.4), (.1, 1.02), (-.6, .86)], .05), 1.24, .05, seg=3, mat="putty")
    holes = [k.circle2(.11, 20, x, z) for x, z in ((-.34, .06), (.34, .06), (-.3, -.34), (.24, -.42))]
    disk = k.slab(k.round2([(-.6, -.6), (.6, -.6), (.6, .5), (.5, .6), (-.6, .6)], .03), .06, .01, holes, mat="bone").face("top").at(0, -.42, .16)
    disk += k.box(.5, .24, .03, .006, mat="steel").at(0, -.92, .24)
    chads = [k.cyl(.11, .035, .004, 18, m).rot(x=a, y=a * 2).at(*p) for m, a, p in
             (("orange", 40, (-.95, -.9, .5)), ("bone", 70, (-1.02, -.5, .95)), ("bone", 5, (-1.05, -1.1, .02)), ("orange", 0, (.3, -1.35, .02)))]
    return [body, jaw.rz(-90).at(.62, 0, 0), disk, k.Geo.join(*chads)]


@card("loose_staple", back="burst", az=-12, el=5, lens=50, light="drama", target=(.2, 0, .74), dist=2.35)
def loose_staple():
    """Right through the fingertip."""
    hand = arm(.7, "point", "bone", .3, "graphite", "oxblood")
    pin = staple(.17, .7, .036).rot(y=-90).at(.36, 0, 0).rot(y=-13).at(.25, -.03, .84)
    ouch = spokes(9, .4, .74, .04, "oxblood", -28, 236).at(.25, .16, .84)
    return [hand, pin, ouch]


@card("standing_meeting", back="sun", az=0, el=-9, lens=24, light="drama", target=(0, -.1, .93), dist=2.0)
def standing_meeting():
    """Three managers in ties, seen from where your chair used to be."""
    def boss(tilt, slit, colour, mat):
        g = k.tower(.6, .7, 1.4, mat, bays=("blank",), floppy=False, power=False)
        g += k.eye_lamps(.3, .085, "led_amber", tilt=16, slit=slit).at(0, -.36, 1.2)
        return (g + tie(.8, colour).at(0, -.37, .93)).rot(x=10, y=tilt)
    return [boss(7, .45, "oxblood", "putty").rz(32).at(-.88, -.12, 0), boss(-3, .6, "orange", "bone").scale(1.14).at(0, .42, 0),
            boss(-8, .35, "graphite", "putty").rz(-32).at(.88, -.14, 0)]


@card("mail_merge", back="flat", az=0, el=4, lens=28, light="drama", target=(0, 0, 1.0), dist=3.0)
def mail_merge():
    """The same letter to everybody, at speed."""
    out = []
    flock = ((-.21, -.10, 1.95, -9), (.30, -.10, 2.75, 14), (.385, .17, 3.7, 38), (.17, .27, 4.8, -14), (-.05, .285, 6.0, 10), (-.22, .26, 7.4, -18), (-.35, .20, 9.0, -34))
    for n, (u, v, far, tilt) in enumerate(flock):  # u, v: place in the picture; far: distance from the camera
        letter = envelope(1.22, back=n % 2 == 1, mat="paper" if n % 2 == 0 else "sepia").rot(x=8 * (-1) ** n, y=tilt, z=-20 + 9 * n)
        out.append(letter.at(u * 1.286 * far, far - 3.0, 1.05 + v * 1.286 * far))
    return out


@card("overhead_projector", back="flat", az=10, el=5, lens=32, light="drama", target=(-.42, 0, 1.0), dist=2.75)
def overhead_projector():
    """Next slide: you."""
    body = k.box(.95, .95, .42, .06, 3, "putty").at(0, 0, .25) + k.box(.8, .8, .03, .01, mat="led_white").at(0, 0, .47)
    body += k.vents(.5, .18, 5).at(.12, -.475, .25) + k.rocker(.09, .14).at(-.32, -.475, .25)
    post = k.box(.1, .1, 1.1, .02, mat="dark_steel").at(.4, .3, .98) + k.knob(.08, .1).at(.4, .24, 1.0)
    head = k.box(.5, .44, .3, .06, mat="graphite").at(.12, 0, 1.52) + k.box(.36, .1, .1, .02, mat="dark_steel").at(.3, .26, 1.52)
    head += k.lens(.15).face("left").rot(z=180).at(-.13, 0, 1.52)
    beam = k.hull([(-.28, y, z) for y in (-.04, .04) for z in (1.42, 1.62)] + [(-2.7, y, z) for y in (-.2, .5) for z in (.1, 2.75)], 0, mat="led_white")
    return [(body + post + head).at(.62, 0, 0), beam.at(.62, 0, 0), creature("popup", -1.12, -.72, 42, .82)]


@card("laminator", back="stripes", az=-20, el=30, lens=40, fit=1.0)
def laminator():
    """One floppy disk, preserved for policy reasons."""
    body = k.box(1.7, .5, .42, .08, 3, "graphite").at(0, .4, .24) + k.box(1.5, .06, .1, .02, mat="black_glass").at(0, .14, .2)
    body += k.cyl(.06, 1.44, .01, 16, "rubber").stand("left").at(-.72, .1, .26) + k.led(.035, "led_amber").at(.7, .14, .34)
    body += k.label(.4, .12, "HOT", bar=None, lines=0).at(-.55, .15, .37)
    film = k.slab(k.rect2(1.3, 1.25, .1, 4), .02, .006, [k.rect2(1.14, 1.08, .05, 3)], mat="frost")
    page = k.slab(k.rect2(1.14, 1.08, .05, 3), .012, 0, mat="paper")
    disk = k.floppy(.9, "graphite").scale(1, .3, 1) + k.quad(.64, .3, "label", 0, .19).at(0, -.02, 0) + k.print_text("POLICY", .16).at(0, -.022, .19)
    return [body, (film + page + disk.at(0, -.012, .0)).face("top").rot(x=9).at(0, -.56, .13)]


@card("coffee_break", back="rings", az=30, el=52, lens=50, fit=1.02, light="dusk")
def coffee_break():
    """Empty. Still off limits."""
    sink = k.heatsink(1.15, 1.15, .3, 11, "steel")
    cup = mug(.36, .6).rz(-24).at(0, 0, .3)
    dregs = k.disc(.3, "cloth_dark", 28).face("top").at(0, 0, .37)
    stains = k.ringcyl(.4, .35, .006, .001, 40, "sepia").at(-1.0, -.35, 0) + k.ringcyl(.4, .36, .006, .001, 40, "sepia").at(-.74, -.7, 0)
    spoon = k.box(.05, .8, .025, .01, mat="steel").at(0, .4, .03) + k.sphere(.12, 16, 8, "steel", .3).scale(.8, 1.2, 1).at(0, -.05, .04)
    return [sink, cup + dregs, stains, spoon.rz(38).at(.86, -.55, 0)]


@card("filing_cabinet", back="flat", az=34, el=4, lens=22, fit=.8, light="drama", target=(.02, -.35, 1.1))
def filing_cabinet():
    """Everything in it is under F."""
    w, d, h = .9, .8, 2.1
    g = [k.box(w, d, h, .03, mat="teal").at(0, .2, h / 2)]
    for i, out in enumerate((.06, .16, .95, .5)):
        z, y = .28 + i * .5, -.2 - out
        g.append(k.box(w * .92, .06, .46, .02, mat="putty").at(0, y, z) + k.handle(.3, .07, .02, "dark_steel").at(0, y - .03, z - .06)
                 + k.label(.26, .13, "F", lines=0).at(0, y - .031, z + .12))
        if out > .3:
            tray = k.box(w * .84, out, .3, .01, mat="graphite").at(0, y + out / 2, z - .06)
            files = [k.box(w * .76, .02, .4, .008, mat=("card_stock", "paper", "bone")[n % 3]).rot(x=-6 + n % 4 * 5).at(0, y + .1 + n * .07, z + .11 + .04 * (n % 2))
                     for n in range(int(out / .075))]
            g += [tray, k.Geo.join(*files)]
    return g


@card("sticky_note", back="grid", az=-16, el=5, fit=.9, lens=55)
def sticky_note():
    """Remember."""
    screen = k.crt(1.3, 1.08, .8, "graphite", "black_glass", "graphite").at(0, 0, .6)
    path = [(0, 0, .34), (0, -.012, .1), (0, -.02, -.1), (0, -.05, -.22), (0, -.16, -.31), (0, -.27, -.29)]
    note = k.paper_strip(path, .72, "yellowed", rows=0, holes=False, up=(0, -1, 0), sub=4, t=.006)
    note += k.text("REMEMBER", .125, .004).at(0, -.02, .15) + k.quad(.5, .02, "graphite", 0, .03).at(0, -.026, 0)
    return [screen, note.rot(y=-7).at(.02, -.06, .72)]


@card("cable_cover", back="stripes", az=-34, el=21, lens=32, fit=.98)
def cable_cover():
    """A small hill for office chairs."""
    shape = k.round2([(-1.0, 0), (1.0, 0), (.5, .46), (-.5, .46)], .05)
    bores = [k.circle2(.13, 18, x, .2) for x in (-.42, -.14, .14, .42)]
    ramp = k.slab(shape, 2.0, .02, bores, mat="rubber").at(0, 1.3, 0)
    for n in range(6):
        ramp += k.box(.96, .17, .02, .006, mat="orange" if n % 2 else "bone").at(0, -.55 + n * .33, .465)
    wires = [k.tube([(x, -.6, .2), (x, -1.1, .2), (x * 1.7, -1.5, .15), (x * 2.7, -1.9 + .15 * (n % 2), .12)], .1, 12, m)
             for n, (x, m) in enumerate(((-.42, "bone"), (-.14, "teal"), (.14, "bone"), (.42, "teal")))]
    wheel = k.caster(1.0, mat="steel").rz(90).at(-.06, .42, .47) + k.box(1.0, .2, .16, .04, mat="graphite").at(.36, .42, 1.53)
    return [ramp, *wires, wheel]


@card("desk_fan", back="rings", az=-34, el=4, lens=30, fit=.98)
def desk_fan():
    """Looking at somebody just behind you."""
    head = k.fan(1.25, .2, 4, blade="teal", shroud=False).only("rotor").rot(y=20) + k.fan_guard(.66, 6, .012).at(0, -.2, 0)
    head += k.torus(.66, .04, 40, 10, "bone").stand("front").at(0, .1, 0) + k.cyl(.22, .4, .06, 24, "putty").stand("back").at(0, .02, 0)
    head += k.Geo.join(*[k.box(.016, .3, .016, 0, 1, "steel").at(.66 * math.cos(a), -.05, .66 * math.sin(a)) for a in (.8, 2.4, 3.9, 5.5)])
    stand = k.cyl(.44, .1, .04, 32, "putty") + k.cyl(.06, .5, .01, 16, "steel").at(0, .1, .08) + k.button(.12, .06, .03).face("top").at(0, -.26, .1)
    ribbons = [k.paper_strip([(x, -.22, z), (x + .18, -.5, z + .06), (x + .3, -.8, z - .05), (x + .55, -1.05, z + .07), (x + .7, -1.4, z - .02)], .13, m,
                             rows=0, holes=False, up=(-1, -.4, 0), t=.008) for x, z, m in ((.22, .5, "bone"), (.42, .12, "orange"), (.2, -.36, "bone"))]
    return [stand, (head + k.Geo.join(*ribbons)).rot(x=-6).at(0, 0, 1.2)]


@card("lock_screen", back="grid", az=14, el=3, fit=1.0, lens=45, light="drama")
def lock_screen():
    """The monitor is the padlock."""
    case = k.crt(1.4, 1.1, .7, "putty", "screen_amber", controls=False, chin=.02).at(0, 0, .56)
    hole = k.disc(.15, "black_glass", 24, .02) + k.poly([(-.07, 0), (-.13, -.38), (.13, -.38), (.07, 0)], "black_glass", .02)
    legs = k.cyl(.1, .34, .01, 20, "steel").at(-.42, .3, 1.06) + k.cyl(.1, .34, .01, 20, "steel").at(.42, .3, 1.06)
    bow = k.torus(.42, .1, 28, 14, "steel", 180).rx(90).at(0, .3, 1.38)
    return [case, hole.at(0, -.02, .66), legs + bow]


@card("tape_dispenser", back="burst", az=-12, el=9, fit=1.04, lens=38)
def tape_dispenser():
    """It throws overarm."""
    side = k.round2([(-1.0, 0), (.8, 0), (.95, .3), (.8, .8), (.4, .98), (.02, .8), (-.2, .42), (-.72, .4), (-.9, .72), (-1.02, .66)], .06)
    body = k.slab(side, .56, .05, [k.circle2(.3, 24, .4, .52)], 3, "graphite").at(0, .28, 0)
    roll = k.ringcyl(.44, .24, .3, .01, 36, "bone").stand("front").at(.4, -.0, .56) + k.ringcyl(.25, .19, .34, .01, 28, "orange").stand("front").at(.4, .02, .56)
    cutter = k.teeth(.5, 9, .1, .03, "steel", .1).rz(90).at(-.96, 0, .69)
    tape = k.paper_strip([(.36, 0, 1.0), (-.1, 0, 1.12), (-.7, 0, .92), (-.98, 0, .82), (-1.25, -.2, 1.2), (-.95, -.4, 1.62), (-1.45, -.7, 1.55), (-1.75, -1.0, .95)],
                         .3, "bone", rows=0, holes=False, sub=8, t=.012)
    prey = k.floppy(.5, "oxblood", title="MINE").rot(x=20, y=28, z=-20).at(-1.8, -1.08, .66)
    return [body, roll.at(0, -.16, 0), cutter, tape, prey]


@card("paper_shredder", back="stripes", az=-12, el=2, lens=30, fit=1.04, light="drama")
def paper_shredder():
    """Cross-cut, and cross."""
    head = k.box(1.7, .6, .5, .09, 3, "putty", taper=(.92, .8)).at(0, 0, 1.2) + k.box(1.5, .3, .05, .01, mat="black_glass").at(0, 0, 1.45)
    head += k.eye_lamps(.6, .11, "led_amber", tilt=20, slit=.55).at(0, -.29, 1.28) + k.box(1.52, .5, .1, .02, mat="graphite").at(0, 0, .94)
    fangs = k.teeth(1.5, 17, .15, .05, "steel", .25).rot(x=180).at(0, -.23, .95)
    page = sheet(1.1, .9, "PERSONAL", 7, "oxblood").rot(x=-8, y=4).at(0, .04, 1.86)
    strips = []
    for n in range(17):
        x, sway = -.68 + n * .085, .12 * math.sin(n * 2.1)
        strips.append(k.paper_strip([(x, -.1, .92), (x + sway * .4, -.16, .6), (x - sway * .5, -.08, .32), (x + sway, -.2 - .1 * (n % 3), .02)], .058, rows=0, holes=False))
    return [head, fangs, page, k.Geo.join(*strips)]


@card("performance_review", back="split", az=24, el=9, lens=38, light="drama", target=(.1, 0, .84), dist=2.15)
def performance_review():
    """The pen is a formality."""
    board = k.slab(k.rect2(1.3, 1.7, .06, 3), .05, .012, mat="cloth_dark") + sheet(1.14, 1.42, None, 0).at(0, -.05, -.06)
    board += k.slab(k.rect2(.5, .16, .04, 3), .1, .02, mat="steel").at(0, -.04, .78) + k.print_text("REVIEW", .2).at(-.14, -.066, .5)
    bars = ((-.42, .84), (-.22, .62), (-.02, .42), (.18, .2), (.38, .07))
    board += k.Geo.join(*[k.quad(.15, h, "oxblood", x, -.62 + h / 2) for x, h in bars]).at(0, -.066, 0)
    cracks = spokes(8, .07, .3, .026, "black_glass", 10).at(.24, -.07, .06)
    pen = k.cyl(.095, 1.0, .02, 20, "graphite").at(0, 0, .34) + k.cyl(.012, .36, .002, 20, "brass", r2=.095) + k.cyl(.1, .08, .01, 20, "brass").at(0, 0, .34)
    pen += k.box(.035, .05, .5, .01, mat="brass").at(0, -.12, 1.04)
    return [(board + cracks + pen.at(0, 0, -.1).aim((.8, -.72, .5)).at(.24, -.05, .06)).rot(x=-12).at(0, 0, .85)]


@card("expense_report", back="burst", az=-10, el=9, lens=34, light="drama", target=(.16, 0, 1.0), dist=2.8)
def expense_report():
    """Receipts, attached with force."""
    s = .6
    spike = k.cyl(.004, .4, .002, 16, "bone", r2=.055) + k.cyl(.055, 1.75, .002, 16, "bone").at(0, 0, .39) + k.cyl(.36, .14, .04, 32, "graphite").at(0, 0, 2.12)
    fist = arm(s, "grip", "bone", .9, "graphite", "oxblood").rot(y=90).at(-.75 * s, .4 * s, 0).mirror().rot(y=-20).at(0, 0, 1.8)
    slips = []
    for z, spin, lean, mat, n in ((.84, 40, 24, "paper", 1), (1.14, -38, 22, "sepia", 2), (1.42, 30, 20, "paper", 3)):
        path = [(0, .42, -.14), (0, .2, .0), (0, 0, 0), (0, -.2, -.01), (0, -.42, .12 if n % 2 else -.12)]
        slips.append(k.paper_strip(path, .74, mat, rows=2, holes=False, seed=n, t=.008).rot(x=lean).rot(y=(-16, 14, -12)[n - 1], z=spin).at(0, 0, z))
    cracks = spokes(9, .06, .6, .045, "black_glass", 8).rx(-90).at(0, 0, .012)
    return [(spike + fist + k.Geo.join(*slips)).rot(y=11), cracks]


@card("tip_the_rack", back="burst", az=14, el=-6, lens=22, light="drama", target=(-.28, -.1, 1.14), dist=2.15)
def tip_the_rack():
    """Forty-two units, one direction, one bystander."""
    rack = tower_block(2.3, .85, .8, 9).rot(y=-33, about=(-.42, 0, 0)).at(.42, 0, 0)
    cords = [k.cable((.95 + .05 * n, .3, .6), (1.35 + .15 * n, .1, .03), .035, .1, mat=m) for n, m in enumerate(("orange", "bone", "rubber"))]
    return [rack, *cords, creature("popup", -1.1, -.45, 30, .62)]
