"""SOLDER card scenes, first half: hand tools, plugs and small unwise machines."""
import math
import random

from art.mildew import eyes, shards
from cardkit import card, k


def pin(geo, point, target, **turn):
    """Rotates geo about the origin, then moves it so that its own point lands on target."""
    lo, hi = k.sphere(.001, 4, 3).at(*point).rot(**turn).bounds()
    return geo.rot(**turn).at(*(t - (a + b) / 2 for t, a, b in zip(target, lo, hi)))


def star(r=.35, n=9, inner=.45, seed=0, mat="led_white"):
    """Flat printed impact star, facing the camera."""
    rng, pts = random.Random(seed), []
    for i in range(n * 2):
        a, d = math.pi * i / n, r * (rng.uniform(.8, 1.2) if i % 2 == 0 else inner)
        pts.append((math.cos(a) * d, math.sin(a) * d))
    return k.slab(pts, .02, .002, seg=1, mat=mat)


def crop(x, z, half, lens=70):
    """Camera settings that show exactly half metres to either side of the point (x, z)."""
    return dict(target=(x, 0, z), dist=half * lens / 18, lens=lens)


def bolt(h=.9, mat="led_white"):
    """Lightning bolt with its point at the origin, growing up."""
    pts = [(-.02, 0), (.17, .44), (.05, .41), (.24, .9), (-.05, .9), (-.17, .35), (-.04, .38)]
    return k.slab([(x * h, z * h) for x, z in pts], .06, .012, mat=mat)


def arm(pts, r=.055, hand=None):
    """One of SOLDER's own arms: graphite limb, brass joints."""
    return k.limb(pts, r, .9, "graphite", "graphite", "brass", ("tube", "piston")) + (hand or k.sphere(.001, 4, 3))


def monitor(name, look, move, w=.95, h=.78, d=.7, color="screen_amber"):
    """A monitor with a face on its glass. move places the whole thing."""
    case = move(k.crt(w, h, d, glass=color))
    glass = case.only("screen")
    m = k.Model(name, "enemy")
    m.part("body", (0, 0, 0)).add(case.without("screen"))
    m.part("screen_face", tuple(sum(glass.bounds()) / 2), "body").add(glass)
    m.face("screen_face", look, color)
    m.realise()
    m.dress()
    return m


@card("solder_strike", back="burst", az=-14, el=5, light="drama", **crop(.0, .84, 1.14))
def percussive_maintenance():
    """Step two: hit it knowingly. The monitor knows too."""
    screen = monitor("strike_monitor", "worried", lambda g: g.rot(x=3, y=9, z=8).at(.2, -.1, .5), 1.1, .9, .75)
    head = (k.cyl(.17, .2, .035, 28, "steel").ry(90).at(.1, 0, 1.1) + k.box(.3, .24, .26, .05, mat="dark_steel").at(-.02, 0, 1.1)
            + k.sphere(.14, 20, 12, "steel").at(-.24, 0, 1.1))
    shaft = k.tube([(0, 0, -.15), (0, 0, .5), (0, 0, 1.15)], .055, 14, "card_stock", 4) + k.cyl(.075, .46, .03, 16, "graphite").at(0, 0, -.16)
    grip = k.hand(.36, "fist", "brass").ry(90).at(-.27, .15, .08)
    elbow = arm([(-.3, .15, .08), (-.62, .2, -.12), (-.78, .22, -.8)], .07)
    hammer = pin((head + shaft + grip + elbow).scale(1.35), (.405, 0, 1.485), (.06, .06, .93), y=104)
    loose = k.screw(.07).rot(x=30, y=40).at(-.66, -.3, .62) + k.screw(.06).rot(x=-20, z=50).at(.92, -.2, 1.3) + k.knob(.07, .07).rot(x=50, y=-30).at(.66, -.3, 1.42)
    return [screen, hammer, star(.52, 11, .55, 3).at(.06, .5, .98), loose + shards(7, (.1, .1, 1.2), (.8, .2, .3), .065, seed=5)]


@card("solder_block", back="split", az=-16, el=6, fit=1.0, light="drama")
def anti_static_mat():
    """The mat rears up and takes the bolt. The chip is grounded, emotionally too."""
    wave = [(1.15, 0, .04), (.5, 0, .04), (0, 0, .07), (-.36, 0, .28), (-.52, 0, .7), (-.36, 0, 1.1), (0, 0, 1.28), (.34, 0, 1.18), (.46, 0, .98)]
    mat = k.sweep(k.rect2(1.3, .05, .02), k.curve_pts(wave, 8), "teal")
    chip = k.chip_dip(8, .56, .34, .2, text="LKG", leg=.17).at(.3, -.2, .09) + eyes(.24, .055).at(.3, -.375, .37)
    strap = (k.coil_along([(.62, -.3, .3), (.78, -.42, .5), (.92, -.42, .3), (.9, -.4, .1)], .035, 15, .014, "yellowed", "graphite")
            + k.cyl(.07, .04, .01, 16, "brass").at(.9, -.4, .06))
    strike = pin(bolt(1.0), (-.02, 0, 0), (-.56, -.42, .84), y=-42) + pin(bolt(.6), (-.02, 0, 0), (-.2, -.45, 1.28), y=-14)
    return [mat, chip + strap, strike, star(.26, 8, .45, 2).at(-.56, -.5, .82)]


@card("solder_sig1", back="burst", az=38, el=9, fit=.95, lens=38, light="drama")
def receipt_printer():
    """It fires a receipt. The receipt is for the receipt."""
    body = k.box(.95, .75, .46, .06, mat="putty", taper=(.94, .8)).at(0, 0, .23)
    top = (k.box(.68, .2, .06, .02, mat="graphite").at(0, -.2, .47) + k.box(.6, .08, .07, .005, mat="black_glass").at(0, -.22, .475)
            + k.teeth(.6, 14, .035, .02, "steel", .1).at(0, -.3, .49))
    roll = k.cyl(.2, .6, .01, 32, "paper").ry(90).at(-.3, .12, .52) + k.cyl(.07, .64, .01, 20, "graphite").ry(90).at(-.32, .12, .52)
    front = (k.label(.3, .14, "PAID", bar="orange", lines=1).at(-.2, -.372, .2) + k.led(.03, "led_white").at(.18, -.37, .24)
            + k.button(.12, .08, .03, "graphite").at(.33, -.37, .22))
    printer = (body + top + roll + front).rot(x=-13).at(0, 0, .05)
    path = [(0, -.12, .56), (0, -.36, .8), (0, -.8, .92), (0, -1.25, .74), (0, -1.55, .36), (0, -1.45, .08), (0, -1.18, .1), (0, -1.14, .32), (0, -1.3, .4)]
    slip = k.paper_strip(path, .54, "paper", rows=2, holes=False, up=(0, 1, 1), sub=7, seed=3)
    return [printer, slip, star(.22, 8, .45, 6).rz(38).at(0, -.02, .74)]


@card("solder_sig2", back="sun", az=10, el=3, fit=1.0, light="drama")
def power_cycle():
    """Exactly what it says: a cycle, with a power button."""
    def wheel(x, r=.42):
        blades = k.fan(r * 1.95, .12, 7, blade="bone", hub_label="graphite").only("rotor").at(0, .06, 0)
        return (k.torus(r, .06, 40, 12, "rubber").rx(90) + k.torus(r - .055, .018, 40, 8, "steel").rx(90) + blades).at(x, 0, r + .06)
    hub_b, hub_f, crank, neck, seat = (-.68, 0, .48), (.74, 0, .48), (-.02, 0, .42), (.5, 0, 1.06), (-.27, 0, 1.06)
    frame = k.Geo.join(*[k.tube([a, b], .042, 12, "teal", 0) for a, b in ((hub_b, crank), (crank, neck), (neck, seat), (seat, hub_b), (crank, (-.31, 0, 1.2)),
            ((.46, 0, 1.2), hub_f))])
    bars = (k.tube([(.44, 0, 1.18), (.42, 0, 1.36), (.56, -.03, 1.44), (.72, -.05, 1.38), (.7, -.05, 1.26)], .036, 10, "graphite", 6)
            + k.hull([(-.52, -.12, 1.25), (-.52, .12, 1.25), (-.1, 0, 1.24), (-.5, -.1, 1.17), (-.12, 0, 1.19), (-.5, .1, 1.17)], .03, 2, "graphite"))
    disc = (k.cyl(.27, .06, .02, 40, "paper").stand("front").at(crank[0], -.05, crank[2])
            + k.torus(.145, .028, 30, 8, "graphite", 290).rz(125).rx(90).at(crank[0], -.115, crank[2])
            + k.box(.055, .03, .19, .01, mat="graphite").at(crank[0], -.115, crank[2] + .13))
    pedals = k.tube([(-.02, -.12, .42), (.17, -.14, .2)], .024, 8, "steel", 0) + k.box(.18, .12, .05, .01, mat="graphite").at(.2, -.2, .18)
    supply = k.psu(.36, .3, .22).at(-.74, 0, 1.02) + k.tube([(-.6, 0, 1.0), (-.45, 0, 1.06)], .03, 8, "teal", 0)
    lead = (k.tube([(-.92, 0, 1.12), (-1.12, -.02, 1.1), (-1.16, -.06, .8), (-1.05, -.1, .4), (-1.22, -.12, .1)], .03, 8, "graphite", 6)
            + k.plug(.07, .2, "graphite").aim((.55, .1, .5)).at(-1.36, -.14, .05))
    return [wheel(-.68) + wheel(.74), frame + bars, disc + pedals, supply + lead]


@card("loopback_plug", back="rings", az=9, el=5, fit=.98, light="drama")
def loopback_plug():
    """A cable that has found its own tail."""
    def loop(a, r=.62):
        return (math.cos(math.radians(a)) * r, 0, .8 + math.sin(math.radians(a)) * r)
    ring = k.tube([(-.52, 0, 1.44), (-.6, 0, 1.3)] + [loop(a) for a in range(152, 390, 14)] + [(.6, 0, 1.3), (.52, 0, 1.44)], .115, 18, "graphite", 4)
    bands = k.Geo.join(*[k.torus(.12, .02 + .0045 * n, 24, 8, "bone").rot(y=-a).at(*loop(a)) for n, a in enumerate(range(165, 385, 27))])
    def shell(s):
        box_ = [(s * x, y, z) for x, h in ((.13, .27), (.36, .27), (.58, .15)) for y in (-.16, .16) for z in (-h, h)]
        return k.hull(box_, .035, 2, "graphite") + k.Geo.join(*[k.box(.05, .02, .2, .008, 1, "bone").at(s * (.44 + n * .07), -.162, 0) for n in range(2) if s < 0])
    tail = shell(-1) + k.dsub(9, 3.4).ry(90).face("right").at(-.13, 0, 0)
    head = shell(1) + k.dsub(9, 3.4, male=False).ry(90).face("left").at(.13, 0, 0) + k.eye_lamps(.24, .065, "led_white", 22, .35).at(.33, -.165, .1)
    return [ring + bands, (tail + head).at(0, 0, 1.44), star(.42, 11, .4, 4).at(0, .2, 1.46)]


@card("box_fan", back="stripes", az=-32, el=3, fit=.95, light="drama")
def box_fan():
    """The approved cooling solution, at full speed, with streamers so you can tell."""
    case = k.fan(1.3, .3, 5, frame="putty", blade="graphite", hub_label="label", pitch=36) + k.fan_guard(.6, 6, .009, "steel").at(0, -.31, 0)
    extras = (k.handle(.5, .14, .03, "graphite").face("top").at(0, -.15, .65) + k.knob(.08, .06, "graphite").at(.53, -.3, -.53)
            + k.label(.26, .1, "HIGH", bar="orange", lines=0).at(-.45, -.302, -.57))
    feet = k.Geo.join(*[k.box(.12, .62, .08, .02, mat="graphite").at(x, -.15, -.69) for x in (-.45, .45)])
    unit = (case + extras + feet).rot(x=-7).at(0, .1, .74)
    def streamer(x, z, m, s):
        pts = [(x, -.24, z), (x + .04, -.55, z + .1 * s), (x - .02, -.85, z - .06 * s), (x + .05, -1.18, z + .1 * s), (x, -1.5, z - .02), (x + .03, -1.75, z + .12 * s)]
        return k.sweep(k.rect2(.012, .1, .003), k.curve_pts(pts, 7), m)
    ribbons = [streamer(*a) for a in ((-.3, 1.05, "paper", 1), (.05, 1.16, "graphite", -1), (.25, .86, "paper", 1), (-.12, .72, "orange", -1), (.12, .5, "paper", 1),
            (-.35, .42, "graphite", -1))]
    return [unit, *ribbons]


@card("surge_protector", back="split", az=-16, el=2, light="drama", **crop(-.02, 1.66, 1.12))
def surge_protector():
    """The sockets have always looked shocked. Now they have a reason."""
    strip = k.box(.82, .3, 2.1, .08, 3, "putty")
    faces = []
    for n, z in enumerate((-.32, .2, .72)):
        plate = k.slab(k.rect2(.6, .47, .1), .03, .01, mat="bone").at(0, -.15, z)
        slits = (k.box(.07, .02, .15 + .02 * n, .01, 1, "graphite").at(-.15, -.185, z + .09).ry(4)
                + k.box(.07, .02, .15 + .02 * n, .01, 1, "graphite").at(.15, -.185, z + .09).ry(-4))
        faces.append(plate + slits + k.sphere(.045 + .024 * n, 20, 12, "graphite").scale(1.1, .3, 1.1 + .15 * n).at(0, -.185, z - .11))
    switch = k.rocker(.2, .16, True, "graphite").at(-.16, -.15, -.8) + k.led(.045, "led_white").at(.18, -.15, -.8)
    unit = (strip + k.Geo.join(*faces) + switch).rot(x=-4, y=-17).at(.12, 0, 1.18)
    hit = pin(bolt(1.0), (-.02, 0, 0), (-.18, -.1, 2.16), y=44)
    return [unit, hit, star(.42, 11, .5, 3).at(-.2, .16, 2.16), k.tube([(.4, 0, .16), (.5, 0, -.05), (.9, -.05, .02)], .06, 12, "graphite", 6)]


@card("safely_remove_hardware", back="stripes", az=-30, el=8, light="drama", **crop(.06, .84, 1.16))
def safely_remove_hardware():
    """The device is in use. By whom is becoming clear."""
    port = (k.box(.8, 1.2, 1.7, .06, 3, "graphite").at(1.12, 0, .85)
            + (k.slab(k.rect2(.86, .66, .06), .014, .005, mat="steel") + k.quad(.76, .56, "black_glass").at(0, -.015, 0)).face("left").at(.72, 0, .84))
    port = port + k.label(.34, .13, "PORT 1", lines=0).face("left").at(.718, -.2, 1.42) + k.led(.035, "led_white").face("left").at(.72, .28, 1.42)
    stick = (k.box(.74, .5, .3, .08, 3, "bone").at(-.12, 0, .78) + k.usb(3.3).face("right").at(.25, 0, .78)
            + k.Geo.join(*[k.box(.025, .52, .32, .01, 1, "graphite").at(-.1 + n * .07, 0, .78) for n in range(4)]))
    def small(pts, way):
        return k.limb(pts, .036, .85, "bone", "graphite", "steel", axis="y") + k.gripper(.17, 3, .024, 32, "bone", "graphite").aim(way).at(*pts[-1])
    hands = small([(.72, -.22, 1.04), (.52, -.36, 1.3), (.22, -.2, 1.12)], (-.35, .1, -.9)) + small([(.72, -.3, .62), (.5, -.62, .5), (.2, -.46, .6)], (-.5, .55, .5))
    peep = eyes(.24, .055, 8).face("left").at(.7, .02, 1.02)
    glove = k.hand(.52, "fist", "brass", "graphite", 4).rot(x=180, z=0).at(-.5, -.17, 1.2) + arm([(-.5, -.17, 1.22), (-1.0, .0, 1.4), (-1.7, .15, 1.1)], .1)
    strain = k.Geo.join(*[k.box(.2, .012, .025, .004, 1, "graphite").ry(a).at(x, -.3, z) for x, z, a in ((-.86, .82, 0), (-.84, .68, 8), (-.84, .96, -8))])
    return [port, stick, hands + peep, glove, strain]


@card("bad_capacitor", back="flat", az=12, el=2, fit=.95, lens=40, light="drama")
def bad_capacitor():
    """Holds a charge and a grudge. The neighbours have noticed."""
    board = k.pcb(3.2, 1.5, .05, traces=26, seed=6).face("top").at(0, .1, .05)
    big = k.capacitor(.5, 1.3, "oxblood", bulge=1, seg=40).rz(62).at(0, 0, .1)
    brow = k.eye_lamps(.44, .11, "led_white", tilt=20, slit=.42).at(0, -.56, .98)
    grimace = (k.box(.44, .1, .17, .03, mat="graphite").at(0, -.55, .62) + k.teeth(.38, 7, .075, .03, jag=.2).at(0, -.6, .555)
            + k.teeth(.38, 7, .075, .03, jag=.2, seed=3).rx(180).at(0, -.6, .685))
    strap = k.ringcyl(.585, .54, .1, .01, 40, "yellowed").at(0, 0, .3) + k.box(.16, .06, .16, .02, mat="brass").at(.3, -.52, .35)
    puff = k.lumpy(k.blob([((.02, 0, 1.55), .16), ((.14, -.02, 1.68), .17), ((-.06, .02, 1.74), .15), ((.1, 0, 1.86), .12), ((.26, 0, 1.8), .1)], .025, "bone"), .03, 6,
            2)
    def bystander(x, lean, h):
        return (k.capacitor(.19, h, "teal", seg=24).rz(80).at(0, 0, .1) + eyes(.15, .035).at(-.03 if x > 0 else .03, -.19, h * .72)).ry(lean).at(x, .02, 0)
    ooze = k.lumpy(k.blob([((-.34, -.42, .1), .13), ((-.2, -.54, .08), .11), ((-.46, -.5, .07), .09), ((-.3, -.62, .07), .08)], .025, "yellowed"), .02, 6, 1)
    return [board, big, brow + grimace, strap, puff, bystander(.98, 19, .62), bystander(-.96, -17, .54), ooze]


@card("daisy_chain", back="burst", az=-8, el=4, fit=.97, light="drama")
def daisy_chain():
    """Three connectors in bloom, linked by the stem and quite live."""
    def daisy(size, tilt, spin):
        petal = k.sphere(.1, 18, 10, "bone").scale(1.9, .32, .92)
        ring = k.ring(petal.at(.33, 0, 0), 12, "y", spin) + k.ring(petal.scale(.9).at(.3, .03, 0), 12, "y", spin + 15)
        eye = (k.cyl(.19, .09, .03, 30, "graphite").stand("front") + k.torus(.17, .022, 30, 8, "brass").rx(90).at(0, -.09, 0)
                + k.ring(k.cyl(.02, .06, .004, 8, "gold_pin").stand("front").at(.09, -.08, 0), 5, "y", 18)
                + k.cyl(.022, .06, .004, 8, "gold_pin").stand("front").at(0, -.08, 0))
        return (ring + eye).scale(size).rot(**tilt)
    heads = [daisy(1.0, dict(x=4, z=-16), 5).at(-.82, 0, .98), daisy(1.3, dict(x=-10, z=4), 0).at(0, -.32, .6), daisy(1.05, dict(x=8, z=18), 9).at(.86, -.02, 1.02)]
    chain = k.tube([(-1.45, .1, .2), (-1.32, .12, .62), (-.86, .12, .98), (-.52, .12, .72), (-.36, .1, .34), (0, -.05, .56), (.32, .1, .32), (.5, .12, .66),
            (.86, .12, 1.02), (1.22, .1, .82), (1.3, 0, .46)], .045, 12, "graphite", 8)
    leaf = k.sphere(.13, 18, 8, "teal").scale(1.7, .8, .22)
    leaves = leaf.rot(y=-35).at(-1.1, .1, .52) + leaf.rot(y=30).at(.52, .08, .4) + leaf.rot(y=-28).at(-.3, .1, .16)
    end = k.plug(.075, .24, "graphite", pins=3).at(1.3, 0, .2) + pin(bolt(.42), (-.02, 0, 0), (1.36, -.12, .0), y=20) + star(.2, 8, .4, 5).at(1.3, .1, .14)
    return [*heads, chain + leaves, end]


@card("clean_desk_policy", back="split", az=-14, el=9, light="daylight", **crop(.1, 1.18, 1.25))
def clean_desk_policy():
    """One stroke, wall to wall. The far end is already spotless."""
    desk = (k.box(2.1, 1.1, .1, .02, mat="putty").at(-.42, 0, .95) + k.box(.6, .95, .9, .03, mat="putty_dark").at(-.95, 0, .45)
            + k.handle(.24, .05, .015).at(-.95, -.475, .7) + k.handle(.24, .05, .015).at(-.95, -.475, .35))
    bristles = k.Geo.join(*[k.box(.17, .042, .28, .008, 1, "yellowed" if n % 2 else "sepia", (.8, 1)).ry(-10).at(-.1, -.5 + n * .05, 1.14) for n in range(21)])
    brush = bristles + k.box(.24, 1.1, .13, .03, mat="graphite").at(-.13, 0, 1.33)
    pole = (k.tube([(-.13, 0, 1.36), (-1.0, .02, 1.84)], .05, 12, "bone", 0) + k.hand(.36, "fist", "brass").rot(y=62).at(-.95, .15, 1.66)
            + arm([(-.93, .16, 1.64), (-1.3, .3, 1.9), (-1.7, .4, 1.62)], .075))
    mug = k.cyl(.16, .32, .02, 28, "graphite") + k.torus(.09, .025, 18, 8, "graphite").rx(90).at(.18, 0, .16) + k.disc(.13, "bone", 24).face("top").at(0, 0, .321)
    junk = [mug.rot(y=58).at(.3, -.34, 1.1), k.floppy(.4, "graphite").rot(x=-20, y=30).at(.2, -.38, 1.42),
            k.mouse_body(.4, "graphite").rot(y=70, z=30).at(.86, -.2, .84), k.floppy(.38, "teal").rot(x=30, y=-24, z=20).at(1.02, -.3, 1.26),
            k.box(.46, .02, .6, .003, mat="paper").rot(x=60, y=20).at(.6, -.1, 1.5), k.keycap("Q", .17).rot(x=20, y=40).at(.62, -.44, 1.08),
            k.keycap("P", .17).rot(x=-30, y=70).at(1.02, -.4, .5), k.gear(.15, 12, .05, "graphite").rot(y=20, z=30).at(.76, -.35, .46),
            k.cyl(.025, .5, .005, 8, "yellowed", r2=.025).rot(x=20, y=75).at(.26, .1, 1.2), k.capacitor(.08, .24, "teal").rot(x=40, y=50).at(1.26, -.35, .24),
            k.coil(.14, .05, 12).rot(x=70, y=10).at(.44, .2, 1.3)]
    shine = k.slab([(0, -.2), (.03, -.03), (.2, 0), (.03, .03), (0, .2), (-.03, .03), (-.2, 0), (-.03, -.03)], .01, .001, seg=1, mat="led_white")
    return [desk, brush + pole, *junk, shine.at(-.78, -.45, 1.2) + shine.scale(.55).at(-.5, -.48, 1.1)]


@card("drop_test", back="burst", az=20, el=5, fit=.98, light="drama")
def drop_test():
    """Rated to one metre. The ruler was brought for completeness."""
    case = k.tower(.56, .8, 1.15, open_side="left").rot(x=12, y=34, z=-8)
    case = case.ground().at(.08, 0, .02)
    ruler = (k.box(.2, .05, 2.0, .01, mat="yellowed").at(-1.02, .2, 1.0)
            + k.Geo.join(*[k.box(.1 if n % 5 else .16, .01, .012, .001, 1, "graphite").at(-.97 if n % 5 else -1.0, .172, .1 + n * .09) for n in range(21)])
            + k.text("1 m", .12, .006, "graphite").at(-1.0, .17, 1.94))
    cracks = k.Geo.join(*[k.hull([(0, -.025, .004), (0, .025, .004), (ln, 0, .004), (0, 0, .012)], .001, 1, "graphite").rz(a).at(-.12, -.18, 0) for a,
            ln in ((200, .7), (238, .55), (275, .75), (318, .6), (350, .8), (165, .45))])
    panel = k.box(.8, .025, 1.0, .01, mat="putty").rot(x=20, y=52, z=24).at(1.02, -.1, 1.3)
    bay = (k.bay_blank(.44, .13, kind="optical").rot(x=20, y=-30, z=10).at(-.62, -.55, .86) + k.spring(.06, .34, 7, .012).rot(x=30, y=-40).at(-.5, -.5, .36)
            + k.screw(.06).rot(x=30, y=20).at(.62, -.6, .3))
    return [case, ruler, cracks, panel, bay + shards(8, (0, -.5, .3), (.75, .2, .22), .06, seed=8), star(.5, 11, .5, 7).at(-.12, .3, .1)]


@card("parts_drawer", back="grid", az=26, el=20, fit=.93, lens=40, light="drama")
def parts_drawer():
    """Forty compartments. This is the one marked MISC."""
    w, h = .42, .34
    front = k.box(w - .03, .05, h - .03, .015, mat="putty_dark") + k.label(.26, .11, "MISC", lines=0).at(0, -.026, .06) + k.knob(.035, .05, "graphite").at(0, -.026, -.07)
    case = k.box(4 * w + .08, .5, 4 * h + .08, .02, mat="putty").at(0, .25, 2 * h + .04)
    shut = k.Geo.join(*[front.at((c - 1.5) * w, -.01, (r + .5) * h + .04) for c in range(4) for r in range(4) if (c, r) not in ((1, 1), (3, 3), (0, 2))])
    ajar = (front.at(1.5 * w, -.2, 3.5 * h + .04) + front.at(-1.5 * w, -.13, 2.5 * h + .04)
            + k.box(w - .05, .2, h - .05, .005, mat="graphite").at(1.5 * w, -.08, 3.5 * h + .04))
    x, z = -.5 * w, 1.5 * h + .04
    hole = k.quad(w - .04, h - .04, "black_glass").at(x, -.002, z)
    tray = (k.box(w - .05, 1.0, .02, .004, mat="putty_dark").at(x, -.5, z - .14)
            + k.Geo.join(*[k.box(.02, 1.0, .24, .004, mat="putty_dark").at(x + s * (w / 2 - .035), -.5, z - .03) for s in (-1, 1)]) + front.at(x, -1.02, z))
    heap = [k.gear(.17, 14, .05).rot(x=-20, y=10, z=20).at(x + .02, -.84, z + .2), k.coil(.15, .05, 14).rot(x=60, y=20).at(x - .06, -.55, z + .16),
            k.capacitor(.08, .28, "teal", bulge=.4).rot(x=30, y=-40).at(x + .02, -.7, z + .06),
            k.capacitor(.07, .26, "graphite").rot(x=-30, y=48).at(x + .06, -.42, z + .1),
            k.spring(.06, .42, 8, .012).rot(x=22, y=24).at(x + .06, -.62, z + .12), k.chip_dip(12, .3, .13, .06).rot(x=-50, y=30).at(x - .08, -.78, z + .13),
            k.resistor(.3, .05).rot(x=10, y=-36, z=40).at(x - .1, -.36, z + .16),
            k.ceramic(.1, "orange", .12).rot(x=-15, y=-20).at(x - .1, -.92, z + .1), k.jumper_cap(.09).rot(x=30, z=20).at(x + .12, -.94, z + .13)]
    fall = k.capacitor(.06, .2, "oxblood").rot(x=60, y=40).at(x + .28, -1.0, z - .3) + k.chip_qfp(.2, 6).rot(x=50, y=-30).at(x - .22, -1.0, z - .36)
    return [case + hole, shut + ajar, tray, k.Geo.join(*heap), fall]


@card("matched_pair", back="sun", az=-6, el=4, fit=1.07, light="drama")
def matched_pair():
    """Identical twins. One of them works. They have not been told which."""
    def twin(s, limp):
        stick = k.ram_stick(1.25, .46, 6, "teal").ry(-90).at(.23, 0, 0)
        stick = stick if s < 0 else stick.mirror()
        look = eyes(.2, .055).at(0, -.05, .42) + k.torus(.08, .014, 18, 8, "led_white", 160).rz(190).rx(90).at(0, -.07, .27)
        legs = k.Geo.join(*[k.limb([(x, 0, -.58), (x * 1.25, -.05, -.78), (x * 1.2, 0, -.94)], .035, .9, "graphite", "graphite", "brass") + k.foot(.15, .24,
                .09).at(x * 1.2, -.02, -1.02) for x in (-.13, .13)])
        return (stick + look + legs).ry(limp).at(s * .46, 0, 1.02)
    hands = (k.limb([(-.24, -.04, .98), (-.12, -.12, .76), (0, -.14, .8)], .032, .9, "graphite", "graphite", "brass")
            + k.limb([(.24, -.04, .98), (.12, -.12, .76), (0, -.14, .8)], .032, .9, "graphite", "graphite", "brass") + k.hand(.13, "fist", "brass").at(0, -.14, .74))
    outer = (k.limb([(-.7, -.04, 1.1), (-.95, -.08, 1.0), (-1.02, -.1, 1.3)], .032, .9, "graphite", "graphite", "brass")
            + k.hand(.17, "open", "brass").at(-1.02, -.1, 1.32)
            + k.limb([(.72, -.04, 1.04), (.96, -.08, .84), (.8, -.16, .68)], .032, .9, "graphite", "graphite", "brass")
            + k.hand(.15, "fist", "brass").rot(x=180).at(.8, -.16, .68))
    tag = (k.box(.3, .015, .2, .01, mat="paper").rot(y=14).at(.98, .1, 1.36) + k.text("DUD", .1, .006, "graphite").rot(y=14).at(.98, .09, 1.36)
            + k.tube([(.7, .06, 1.5), (.8, .08, 1.52), (.88, .1, 1.42)], .01, 6, "graphite", 5))
    return [twin(-1, -3), twin(1, 5), hands + outer, tag]
