"""Shared cards, second half: management, facilities and human resources."""
import math

from cardkit import card, k

from art._office import arm, blaze, chair, keyboard, leaf, mouse, sheet, spokes


@card("spring_cleaning", back="sun", az=-22, el=16, lens=34, fit=1.0)
def spring_cleaning():
    """Three keyboards, a mouse ball and one good memory."""
    bin_ = k.lathe([(.42, 0), (.45, .03), (.6, 1.0), (.64, 1.02), (.64, 1.07), (.57, 1.07), (.42, .06), (0, .05)], 32, "teal", edge=(3,))
    slits = k.ring(k.box(.05, .03, .5, .01, mat="black_glass").rx(-8.5).at(0, -.535, .5), 18, "z")
    boards = [keyboard(1.5, m).stand("left").rot(z=z).rot(x=x, y=y).at(*p) for m, x, y, z, p in
              (("putty", 6, -24, -90, (-.14, .05, 1.1)), ("bone", -10, 4, -100, (.02, .2, 1.25)), ("yellowed", 4, 30, -80, (.2, 0, 1.05)))]
    ball = k.sphere(.17, 24, 14, "rubber").at(-.86, -.5, .17)
    memory = k.floppy(.44, "orange", title="1997").rot(x=-18, z=24).at(.86, -.42, .22)
    return [bin_ + slits, *boards, ball, memory]


@card("water_cooler", back="flat", az=-26, el=3, lens=28, target=(-.2, -.3, 1.03), dist=2.42)
def water_cooler():
    """Where the heat goes to gossip."""
    body = k.box(.8, .7, 1.0, .06, 3, "teal").at(0, 0, .5) + k.box(.52, .06, .42, .03, mat="graphite").at(0, -.34, .66)
    for x, m in ((-.13, "bone"), (.13, "orange")):
        body += k.box(.08, .16, .08, .015, mat=m).at(x, -.42, .78) + k.cyl(.028, .1, .005, 10, "steel").at(x, -.47, .66)
    jug = k.lathe([(.15, 1.0), (.16, 1.1), (.36, 1.22), (.45, 1.34), (.43, 1.48), (.45, 1.54), (.43, 1.6), (.45, 1.66), (.45, 1.98), (.4, 2.06), (0, 2.08)], 32, "frost")
    level = k.torus(.452, .016, 36, 6, "teal").at(0, 0, 1.86)
    bubbles = [k.sphere(r, 16, 10, "teal").at(x, -.4 + abs(x + .1) * .35, z) for x, z, r in ((-.16, 1.44, .075), (.04, 1.6, .11), (-.12, 1.76, .06), (.2, 1.38, .05))]
    cup = k.lathe([(.17, 0), (.25, .56), (.27, .575), (.25, .6), (.225, .575), (.14, .05), (0, .05)], 28, "paper")
    face = k.Geo.join(*[k.disc(.045, "black_glass", 14).at(s * .1, 0, 0) for s in (-1, 1)]).rot(x=9).at(0, -.232, .4)
    cups = (cup + face).rot(y=9).rz(-4).at(-1.16, -.42, .03) + (cup + face).rot(y=-9).rz(-50).at(-.54, -.62, .03)
    return [body, jug + level, *bubbles, cups]


@card("energy_drink", back="burst", az=20, el=6, lens=34, fit=.96, light="drama", target=(0, 0, .82))
def energy_drink():
    """Jump-start, one serving."""
    can = k.lathe([(.27, 0), (.36, .08), (.36, 1.16), (.3, 1.27), (.31, 1.3), (.28, 1.3), (.27, 1.26), (0, 1.26)], 36,
                  ["steel", "graphite", "steel", "steel", "steel", "steel", "steel"])
    bolt = k.slab([(.06, .46), (-.24, -.06), (-.04, -.02), (-.1, -.46), (.24, .1), (.03, .06), (.2, .46)], .05, .01, mat="bone").at(0, -.345, .64)
    can = (can + bolt).rot(y=-9)
    left = k.clamp(.75, "orange").rot(y=62).at(-1.05, -.05, 1.02)
    right = k.clamp(.75, "bone").rot(y=-66).at(.86, -.05, 1.42)
    leads = [k.tube([(-1.02, -.05, 1.02), (-1.35, -.1, .85), (-1.5, -.3, .3), (-1.0, -.6, .05)], .05, 10, "orange"),
             k.tube([(.84, -.05, 1.43), (1.2, -.1, 1.4), (1.35, -.2, .6), (.8, -.5, .05)], .05, 10, "bone")]
    return [can, left, right, *leads, spokes(9, .18, .42, .03, "orange", 20, 140).at(-.2, 0, 1.32)]


@card("help_desk", back="grid", az=-18, el=16, lens=40, fit=.95)
def help_desk():
    """You have always been number one."""
    bell = k.cyl(.66, .1, .03, 36, "graphite") + k.dome(.58, .5, 36, 10, "steel").at(0, 0, .12) + k.cyl(.08, .1, .02, 16, "graphite").at(0, 0, .6)
    finger = arm(.7, "point", "bone", .35, "graphite", "teal").rot(x=180).at(-.25, 0, 1.0).rot(y=-16, x=-8).at(0, .02, .76)
    ticket = k.paper_strip([(0, 0, 0), (0, -.02, .3), (0, .03, .6), (0, .12, .9)], .56, rows=0, holes=False, up=(0, -1, 0))
    ticket += k.text("1", .56, .006, "graphite").rot(x=-3).at(0, -.02, .48) + k.quad(.36, .03, "oxblood", 0, .12).at(0, -.025, 0)
    return [bell, finger, ticket.rot(y=-8, z=-14).at(-.98, .1, 0)]


@card("rubber_stamp", back="stripes", az=28, el=32, lens=36, fit=1.0, light="drama")
def rubber_stamp():
    """Approved. Approved."""
    head = k.box(1.1, .56, .2, .03, mat="graphite").at(0, 0, .16) + k.box(1.04, .5, .07, .01, mat="oxblood").at(0, 0, .035)
    grip = k.lathe([(.16, 0), (.1, .1), (.08, .3), (.14, .5), (.2, .64), (.19, .78), (.1, .88), (0, .9)], 28, "sepia").at(0, 0, .26)
    tool = (head + grip).rot(x=-24, y=-20, z=8).at(.34, .42, .52)
    page = sheet(2.0, 1.5, None, 0).face("top").at(0, 0, 0)

    def mark(x, y, turn):
        frame = k.slab(k.rect2(1.04, .34, .05), .004, 0, [k.rect2(.98, .28, .03)], 1, "graphite")
        return (frame + k.text("APPROVED", .19, .004, "graphite")).face("top").rz(turn).at(x, y, .014)
    return [page, mark(-.32, -.36, 9), mark(-.36, .1, -5), tool]


@card("compliance_training", back="rings", az=-30, el=33, lens=40, fit=.98)
def compliance_training():
    """Slide one of forty."""
    tray = k.cyl(1.0, .16, .04, 48, "graphite") + k.ringcyl(.44, .3, .34, .02, 32, "putty").at(0, 0, .1) + k.cyl(.3, .22, .02, 28, "orange").at(0, 0, .1)
    slide = k.box(.026, .46, .4, .006, mat="bone") + k.box(.03, .26, .22, 0, 1, "graphite")
    ring = [slide.at(0, -.72, .34).rz(n * 9) for n in range(40) if n not in (3, 4, 5)]
    hero = k.slab(k.rect2(.86, .86, .04), .05, .01, mat="bone") + k.quad(.66, .5, "graphite").at(0, -.052, 0) + k.text("1/40", .24, .004, "led_white").at(0, -.054, 0)
    return [tray, k.Geo.join(*ring), hero.rot(x=-14, z=-28).at(-.38, -.56, 1.06)]


@card("mouse_jiggler", back="rings", az=24, el=28, lens=36, fit=.96)
def mouse_jiggler():
    """Always available."""
    base = k.box(1.5, 1.1, .2, .05, 3, "graphite").at(0, .1, .1) + k.led(.05, "led_green").face("top").at(.6, -.3, .2)
    plate = k.gear(.7, 22, .1, "brass", 0).face("top").at(0, .1, .22)
    drive = k.gear(.24, 9, .1, "steel", 0).face("top").at(.88, .34, .22) + k.cyl(.05, .4, .01, 12, "steel").at(.88, .34, .2)
    drive += k.box(.4, .08, .05, .02, mat="orange").at(1.04, .34, .58) + k.capsule(.06, .24, 14, 4, "orange").at(1.22, .34, .58)
    pet = mouse(1.15, "putty", [(0, -.72, .2), (.14, -.95, .3), (.42, -.92, .1), (.62, -1.1, -.2)]).rz(-52).at(.04, .1, .33)
    swish = [k.sweep([(-.014, -.055), (.014, -.055), (.014, .055), (-.014, .055)], [(r * math.cos(a / 20), .1 + r * math.sin(a / 20), .5) for a in range(s, s + 13)], "bone", up=(0, 0, 1))
             for r, s in ((.92, 78), (1.08, 80), (.92, 18), (1.08, 20))]
    return [base, plate, drive, pet, *swish]


@card("executive_pendulum", back="split", az=-34, el=5, lens=28, fit=1.02, light="drama")
def executive_pendulum():
    """Click. Click. The meeting continues."""
    g = k.box(1.9, .9, .1, .03, mat="graphite").at(0, 0, .05)
    for y in (-.38, .38):
        g += k.tube([(-.86, y, .1), (-.86, y, 1.42), (-.78, y, 1.5), (.78, y, 1.5), (.86, y, 1.42), (.86, y, .1)], .035, 10, "steel", 3)
    balls = []
    for i in range(5):
        x = -.56 + i * .28
        ball = k.sphere(.14, 28, 16, "steel").at(x, 0, .46) + k.tube([(x, -.38, 1.5), (x, 0, .58)], .008, 6, "rubber") + k.tube([(x, .38, 1.5), (x, 0, .58)], .008, 6, "rubber")
        balls.append(ball.rot(y=48, about=(x, 0, 1.5)) if i == 0 else ball)
    return [g, *balls]


@card("power_strip", back="sun", az=18, el=48, lens=40, fit=1.0)
def power_strip():
    """Plugged into another power strip. This one."""
    pts = [(math.cos(math.radians(a)), math.sin(math.radians(a)), .13) for a in range(-60, 232, 6)]
    body = k.sweep(k.rect2(.5, .24, .05, 2), pts, "putty", up=(0, 0, 1))
    sockets = []
    for a in range(-36, 220, 34):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        sockets.append(k.mains_inlet(.36, .3).face("top").rz(a + 90).at(x, y, .25))
    x, y = math.cos(math.radians(-60)), math.sin(math.radians(-60))
    switch = k.rocker(.16, .26).face("top").rz(30).at(math.cos(math.radians(-52)), math.sin(math.radians(-52)), .25)
    head = k.box(.34, .3, .5, .06, 3, "orange", taper=(.75, .75)).at(0, 0, .5)
    tail = k.tube([(-.62, -.79, .14), (-.36, -1.02, .16), (0, -1.0, .5), (.1, -.5, 1.0), (.5, -.3, 1.05), (.8, -.42, .75)], .07, 12, "orange", 8)
    return [body, *sockets, switch, head.at(.81, -.59, .03).scale(1), tail.at(.03, -.1, .1)]


@card("tractor_feed", back="stripes", az=-26, el=9, lens=26, target=(0, -.5, .72), dist=1.95)
def tractor_feed():
    """One continuous form, no obvious end."""
    body = k.box(1.7, .8, .55, .08, 3, "putty").at(0, .7, .6) + k.box(1.5, .3, .1, .03, mat="graphite").at(0, .52, .88) + k.box(1.76, .86, .32, .04, mat="graphite").at(0, .7, .16)
    body += k.row(k.button(.12, .06, .02), 3, (.17, 0, 0)).at(.5, .3, .62) + k.led(.03, "led_amber").at(.18, .3, .62)
    for s in (-1, 1):
        body += k.gear(.16, 10, .09, "orange", 0).face("right").at(s * .64, .4, 1.0)
    wave = [(0, .62, .95), (0, .44, 1.18), (0, .1, 1.32), (0, -.3, 1.05), (0, -.55, .5), (0, -.95, .3), (0, -1.3, .62), (0, -1.65, .5), (0, -1.95, .06), (0, -2.4, .02)]
    return [body, k.paper_strip(wave, 1.12, rows=3, sub=5, seed=6, t=.008)]


@card("restructuring", back="burst", az=-16, el=6, lens=34, fit=1.02, light="drama")
def restructuring():
    """The org chart, during."""
    def post(w, colour, name=None):
        g = k.box(w, .14, .3, .03, mat=colour) + k.disc(.07, "graphite", 16).at(-w * .3, -.071, .04) + k.quad(w * .4, .035, "graphite", w * .12, .05).at(0, -.071, 0)
        return g + k.quad(w * .3, .03, "graphite", w * .07, -.04).at(0, -.071, 0)
    rod = lambda a, b: k.tube([a, b], .025, 8, "steel", 1)
    top = post(.72, "bone").at(0, 0, 1.75) + rod((0, 0, 1.6), (0, 0, 1.42)) + rod((-.85, 0, 1.42), (.85, 0, 1.42))
    top += rod((-.85, 0, 1.42), (-.85, 0, 1.2)) + post(.6, "putty").at(-.85, 0, 1.06) + rod((-.85, 0, .92), (-.85, 0, .7)) + post(.6, "putty").at(-.85, 0, .56)
    falls = [post(.6, "putty").rot(y=24, x=10).at(.34, -.1, .98), post(.6, "bone").rot(y=-38, x=-20, z=12).at(.12, -.35, .42), post(.6, "putty").rot(y=80, z=30).at(-.3, -.5, .16)]
    base = k.box(2.2, .5, .04, .01, mat="graphite").at(0, 0, .02) + rod((-.85, 0, .4), (-.85, 0, .02))
    cutter = k.pincer(1.15, .62, "orange", "steel", 44).rot(y=-52).at(1.36, -.04, .84)
    return [top, *falls, base, cutter, rod((.0, 0, 1.42), (.02, 0, 1.24))]


@card("conference_call", back="rings", az=0, el=17, lens=26, fit=1.06, light="drama")
def conference_call():
    """Someone is typing. Someone has a dog."""
    body = k.lathe([(.34, .16), (.5, .2), (.5, .3), (.4, .42), (.26, .48), (0, .5)], 36, "graphite")
    legs = []
    for a in (0, 120, 240):
        leg = k.hull([(-.24, -.3, .14), (.24, -.3, .14), (-.24, -.3, .42), (.24, -.3, .42), (-.13, -1.15, .02), (.13, -1.15, .02), (-.11, -1.12, .12), (.11, -1.12, .12)], .05, 3, "putty")
        leg += k.led(.045, "led_red").face("top").at(0, -1.0, .15) + k.slots(.2, .3, 5).face("top").rx(19).at(0, -.76, .27)
        legs.append(leg.rz(a))
    face = k.grille(.27, 7, "bone", dome_h=.04).face("top").at(0, 0, .5)
    mics = [k.sphere(.13, 18, 10, "rubber").at(x, y, .14) + k.tube([(x, y, .1), (x * .7, y * .8, .03), (x * .3, y * .3, .1)], .025, 8, "rubber") for x, y in ((-1.0, -.7), (1.0, -.7))]
    waves = [k.torus(r, .024, 40, 8, "orange", 90).rz(45).rx(90).at(0, 0, .52) for r in (.42, .6, .78)]
    return [body + face, *legs, *mics, *waves]


@card("severance_package", back="burst", az=-16, el=11, lens=30, fit=.98, light="drama")
def severance_package():
    """A box, a plant, and a very firm handshake."""
    walls = k.box(1.3, .05, .8, .01, mat="card_stock").at(0, -.5, .4) + k.box(1.3, .05, .8, .01, mat="card_stock").at(0, .5, .4)
    walls += (k.box(.05, 1.0, .8, .01, mat="card_stock").at(.63, 0, .4)).both() + k.box(1.25, 1.0, .04, 0, mat="card_stock").at(0, 0, .02)
    walls += k.box(1.26, .4, .03, .006, mat="card_stock").at(0, -.2, 0).rx(42).at(0, -.5, .8) + k.box(.4, .96, .03, .006, mat="card_stock").at(.2, 0, 0).ry(28).at(.64, 0, .8)
    walls += k.label(.8, .3, "THANK YOU", lines=0).at(.1, -.526, .3)
    way = (-.8, -.42, .6)
    coil = k.spring(.17, 1.15, 7, .034, "steel", 12).aim(way).at(.05, .05, .62)
    fist = (k.hand(.66, "fist", "orange", "graphite") + k.cyl(.3, .14, .03, 20, "bone").at(0, 0, -.12)).rot(z=200).aim(way).at(-.8, -.4, 1.27)
    pot = k.cyl(.17, .3, .02, 20, "oxblood", r2=.22).at(.34, .2, .66) + k.Geo.join(*[leaf(.75, .13, .6, "tarp" if a % 2 else "ribbon").rz(a).at(.34, .2, .94) for a in range(20, 360, 51)])
    return [walls, coil, fist, pot]


@card("out_of_office", back="sun", az=-24, el=4, lens=32, light="daylight", target=(-.06, 0, 1.18), dist=3.0)
def out_of_office():
    """Back on Monday."""
    seat = chair("teal").scale(1.18).rz(28).at(.3, -.1, 0)
    pole = k.cyl(.04, 2.35, .005, 12, "steel").at(-.5, .3, 0)

    def rim(degrees, r, z):
        return r * math.cos(math.radians(degrees)), r * math.sin(math.radians(degrees)), z
    wedges = [k.hull([(0, 0, .38), rim(i * 30, .68, .22), rim(i * 30 + 30, .68, .22), rim(i * 30, 1.12, 0), rim(i * 30 + 30, 1.12, 0), (0, 0, .33)], 0,
                     mat="bone" if i % 2 else "orange") for i in range(12)]
    shade = (k.Geo.join(*wedges) + k.sphere(.05, 12, 8, "steel").at(0, 0, .4)).rot(y=12, x=13).at(-.44, .24, 1.98)
    drink = k.lathe([(.12, 0), (.16, .4), (.135, .4), (.1, .03), (0, .03)], 20, "bone").at(-.98, -.4, 0) + k.tube([(-.98, -.4, .05), (-.89, -.4, .62)], .02, 8, "orange", 1)
    slippers = [k.box(.16, .4, .07, .03, mat="orange").rz(a).at(x, y, .04) for a, x, y in ((12, .86, -.72), (-22, 1.12, -.6))]
    return [seat, pole + shade, drink, *slippers]


@card("pivot_table", back="grid", az=-20, el=22, lens=34, fit=1.02)
def pivot_table():
    """The same numbers, sideways."""
    top = k.box(2.1, 1.3, .1, .02, mat="bone")
    for i in range(1, 6):
        top += k.box(.022, 1.26, .012, 0, 1, "graphite").at(-1.05 + i * .35, 0, .05)
    for i in range(1, 4):
        top += k.box(2.06, .022, .012, 0, 1, "graphite").at(0, -.65 + i * .325, .05)
    top += k.box(2.06, .3, .008, 0, 1, "teal").at(0, .48, .052)
    legs = k.Geo.join(*[k.box(.09, .09, .5, .01, mat="putty_dark", taper=(1.3, 1.3)).at(x, y, -.3) for x in (-.9, .9) for y in (-.5, .5)])
    bars = [k.box(.24, .22, h, .015, mat=m).at(x, y, .05 + h / 2) for h, m, x, y in ((.7, "orange", -.5, -.12), (.46, "graphite", -.16, -.12), (.3, "orange", .2, -.12))]
    lean = lambda g: g.rot(y=24, x=0).at(0, 0, 1.0)
    loose = [k.box(.24, .22, .55, .015, mat="graphite").rot(y=62, z=12).at(1.02, -.35, .94), k.box(.22, .22, .3, .015, mat="orange").rot(y=130, x=30).at(1.42, -.45, .3)]
    stand = k.cyl(.5, .9, .02, 4, "graphite", r2=.06) + k.sphere(.1, 18, 10, "steel").at(0, 0, .9)
    return [lean(top + legs), *[lean(b) for b in bars], *loose, stand]


@card("macro_recorder", back="split", az=20, el=30, lens=36, fit=.97)
def macro_recorder():
    """Do it once. Regret it on a schedule."""
    body = k.box(1.9, 1.3, .32, .07, 3, "putty").at(0, 0, .16) + k.box(1.06, .66, .04, .03, mat="black_glass").at(-.32, .22, .33)
    reels = [k.tape_reel(.28, .06, f, "bone", "oxblood").face("top").at(x, .22, .35) for x, f in ((-.6, .85), (-.04, .45))]
    body += k.grille(.24, 6, "putty", dome_h=.03).face("top").at(.62, .26, .32) + k.box(1.7, .4, .05, .02, mat="graphite").at(0, -.38, .32)
    keys = [k.keycap(c, .28, 1.0, m, h=.1 if c == "R" else .2).at(-.66 + i * .33, -.38, .34) for i, (c, m) in enumerate((("R", "orange"), ("<", "keycap"), (">", "keycap"), ("=", "keycap"), ("+", "keycap")))]
    crane = k.limb([(1.3, .62, .1), (1.16, .5, 1.05), (.1, -.05, 1.42), (-.66, -.38, .74)], .085, .85, "bone", "graphite", last=True)
    crane += k.cyl(.26, .12, .03, 24, "graphite").at(1.3, .62, 0) + k.capsule(.1, .34, 16, 5, "rubber").at(-.66, -.38, .44)
    return [body, *reels, *keys, crane]


@card("fireproof_safe", back="sun", az=26, el=5, lens=30, fit=.98, light="drama")
def fireproof_safe():
    """The combination is written on the safe."""
    feet = k.cyl(.1, .13, .02, 16, "steel")
    body = k.box(1.4, 1.1, 1.4, .08, 3, "graphite").at(0, 0, .82) + k.Geo.join(*[feet.at(x, y, 0) for x in (-.5, .5) for y in (-.38, .38)])
    door = k.box(1.14, .1, 1.14, .05, 3, "putty").at(0, -.57, .82) + k.Geo.join(*[k.cyl(.05, .24, .01, 14, "steel").at(.6, -.6, z) for z in (.4, 1.0)])
    dial = k.cyl(.2, .08, .02, 36, "steel").stand("front").at(-.02, -.62, 1.04) + k.knob(.12, .12).at(-.02, -.7, 1.04)
    wheel = k.torus(.17, .026, 28, 10, "steel").stand("front").at(-.02, -.8, .56) + k.ring(k.cyl(.02, .17, 0, 8, "steel"), 3, "y").at(-.02, -.8, .56) + k.cyl(.04, .2, .01, 12, "steel").stand("front").at(-.02, -.62, .56)
    note = (k.quad(.56, .24, "bone") + k.print_text("12-34-56", .11, "graphite", lift=.004)).rot(y=9).at(.26, -.632, 1.28)
    fires = [blaze(h, 26 + a).at(x, y, 0) for x, y, h, a in ((-1.0, -.35, 1.35, 6), (-.72, -.85, .62, 0), (-.98, .5, 1.75, 8), (.98, -.62, .8, -6), (.36, -.95, .36, 0),
                                                             (1.12, .1, 1.3, -8), (.1, .8, 2.05, 0), (.75, .8, 1.8, 0))]
    return [body, door, dial + wheel, note, *fires]


@card("office_plant", back="rings", az=-14, el=5, lens=30, fit=.97)
def office_plant():
    """Plastic. Thriving."""
    pot = k.lathe([(.3, 0), (.42, .52), (.47, .53), (.47, .64), (.4, .64), (.36, .54), (0, .54)], 32, "oxblood", edge=(3,))
    half = [(.02, 0), (.17, .1), (.3, .27), (.19, .33), (.34, .48), (.22, .54), (.28, .7), (.15, .86), (0, 1.0)]
    blade = [(x, z) for x, z in half] + [(-x, z) for x, z in reversed(half[:-1])]
    leaves = []
    for n, (a, size, y) in enumerate(((-86, .8, .1), (-57, .98, -.08), (-29, 1.08, .1), (2, 1.2, .2), (31, 1.05, -.06), (60, .9, .12), (-8, .74, -.24))):
        g = k.slab([(x * size, z * size) for x, z in blade], .035, 0, mat="ribbon" if n % 2 == 0 else "tarp") + k.box(.03, .02, size * .86, 0, 1, "graphite" if n % 2 == 0 else "ribbon").at(0, -.04, size * .43)
        g = g.rot(x=8, z=-14).at(0, 0, .22) + k.cyl(.022, .3, 0, 8, "graphite")
        leaves.append(g.rot(y=a).at(0, y, .56))
    tag = (k.slab(k.round2([(-.36, -.17), (.29, -.17), (.41, 0), (.29, .17), (-.36, .17)], .02), .02, .004, mat="bone") + k.text("PLASTIC", .13, .006, "graphite").at(-.02, -.02, 0)).rot(y=12)
    can = k.cyl(.26, .4, .03, 28, "putty").at(0, 0, -.2) + k.tube([(-.2, 0, -.1), (-.5, 0, .02), (-.72, 0, .26)], .05, 12, "putty") + k.cyl(.12, .06, .01, 20, "putty_dark").stand("left").rot(y=-45).at(-.76, 0, .3)
    can += k.tube([(.2, 0, .16), (.48, 0, .16), (.48, 0, -.12), (.22, 0, -.14)], .035, 10, "putty")
    drops = k.Geo.join(*[k.sphere(.045, 10, 8, "frost").scale(1, 1, 1.7).at(.60 - n * .03, -.42, 1.46 - n * .19) for n in range(4)])
    return [pot, *leaves, tag.at(.06, -.49, .28), can.rot(y=-38).at(1.2, -.36, 1.82), drops]
