"""MILDEW card scenes, second half: it has spread."""
import math
import random

from art.mildew import DEEP, MOULD, PALE, eyes, goo, mushroom, tendril
from cardkit import card, creature, k


def above_floor(geo):
    """Flattens whatever hangs below the table, so growths sit on it with a wide foot."""
    return geo.warp(lambda c: c.clip([-9, -9, 0], 9))


@card("contact_list", back="rings", az=32, el=9, fit=1.04, light="drama")
def contact_list():
    """A rotary card file spinning fast enough to post itself."""
    def entry(seed):
        person = k.disc(.07, "graphite", 16).at(-.22, 0, .1) + k.slab([(-.12, 0), (.12, 0), (.08, .1), (-.08, .1)], .002, 0, mat="graphite").at(-.22, 0, -.1)
        lines = k.Geo.join(*[k.quad(.3 - .05 * ((n + seed) % 3), .025, "graphite", .15, .1 - n * .07) for n in range(4)])
        return k.box(.86, .014, .46, .004, 1, "paper") + (person + lines).at(0, -.008, 0)
    wheel = k.Geo.join(*[entry(n).at(0, 0, .46).rx(a) for n, a in enumerate(range(-100, 101, 14))]).at(0, 0, .74)
    hub = (k.cyl(.16, .9, .02, 24, "graphite").ry(90).at(-.45, 0, .74) + (k.knob(.17, .12, "graphite").face("left").at(.56, 0, .74))
            + k.cyl(.17, .1, .02, 20, "graphite").ry(90).at(-.62, 0, .74))
    side = k.slab(k.round2([(-.42, 0), (.42, 0), (.1, .86), (-.1, .86)], .05), .05, .012, mat="steel").rz(90)
    stand = side.at(.55, 0, 0) + side.at(-.5, 0, 0) + k.box(1.2, .86, .07, .02, mat="steel").at(0, 0, .035)
    fly = [entry(n).rot(x=r[0], y=r[1], z=r[2]).at(*p) for n, (p, r) in enumerate((((-.75, -.4, 1.42), (30, -24, 20)), ((.7, -.5, 1.5), (-38, 28, -8))))]
    creep = goo([((-.3, -.44, .2), .15), ((-.12, -.5, .12), .13), ((-.42, -.4, .36), .1), ((.08, -.5, .1), .1), ((-.5, -.42, .12), .13)], amp=.04)
    return [wheel, hub + stand, creep + tendril([(-.3, -.5, .3), (-.44, -.62, .62), (-.5, -.6, .95), (-.7, -.42, 1.2)], .06), *fly]


@card("quine", back="grid", az=-16, el=7, fit=.86, light="drama")
def quine():
    """A monitor showing a monitor showing a monitor. Each has the same small problem."""
    def unit():
        return (k.crt(1.4, 1.1, .7, glass="black_glass", chin=.1) + mushroom(.2, .15, (.04, 0), seed=3).at(.42, .12, .53)
                + mushroom(.12, .09, (-.04, 0), seed=5).at(.2, .1, .54))
    out, scale, x, y, z = [], 1.0, 0.0, 0.0, 0.0
    for n in range(4):
        out.append(unit().scale(scale).ry(n * 5).at(x, y, z))
        x, y, z, scale = x - .01 * scale, y - .06 * scale, z - .03 * scale, scale * .5
    return out


@card("logic_bomb", back="sun", az=14, el=4, fit=1.0, light="drama")
def logic_bomb():
    """It is waiting for a date. It has brought a flower."""
    ball = k.sphere(.55, 40, 24, "graphite").at(0, 0, .55) + k.cyl(.17, .13, .02, 24, "dark_steel").rot(y=16).at(.16, 0, 1.04)
    fuse = k.tube([(.19, 0, 1.14), (.25, 0, 1.3), (.4, 0, 1.36), (.5, 0, 1.24), (.62, -.02, 1.34)], .028, 8, "bone", 6)
    spark = k.Geo.join(*[k.cyl(.022, .17, .002, 6, "led_amber", r2=.002).at(0, 0, .03).ry(a) for a in range(0, 360, 45)]).at(.63, -.03, 1.36)
    clock = k.sevenseg("1159", .2, "led_white").rx(-4).at(0, -.54, .66)
    wing = k.hull([(0, -.03, -.03), (0, .03, .03), (0, -.03, .03), (.25, -.05, -.14), (.25, .05, .14), (.25, -.05, .14), (.25, .05, -.14)], .015, 2, "orange")
    tie = (wing.both() + k.box(.09, .12, .11, .025, 2, "orange")).rx(24).at(0, -.53, .33)
    arm = tendril([(-.46, -.18, .5), (-.66, -.34, .42), (-.8, -.38, .62), (-.76, -.38, .82)], .07, "graphite", .6)
    petals = k.ring(k.sphere(.1, 14, 8, "bone", .45).at(.13, 0, 0), 7) + k.sphere(.085, 14, 8, "yellowed").at(0, 0, .03)
    flower = k.tube([(-.77, -.38, .55), (-.76, -.4, .8), (-.8, -.42, 1.12)], .02, 8, DEEP, 5) + petals.rot(x=62, z=-10).at(-.8, -.44, 1.16)
    return [ball, fuse + spark, clock + tie, arm + flower]


@card("kill_chain", back="burst", az=-10, el=5, fit=1.07, light="drama")
def kill_chain():
    """Six polite links and a jaw."""
    ring = k.torus(.17, .06, 28, 12, "steel").warp(lambda c: c + [[.12 if x > 0 else -.12, 0, 0] for x, _, _ in c])
    links, at = [], (.3, .62)
    for n, a in enumerate((4, 14, 26, 38, 50, 60)):
        cos, sin = math.cos(math.radians(a)), math.sin(math.radians(a))
        links.append(ring.rx(90 * (n % 2) + 16).ry(a).at(at[0] - .2 * cos, 0, at[1] + .2 * sin))
        at = (at[0] - .4 * cos, at[1] + .4 * sin)
    jaw = k.hull([(-.2, -.1, 0), (.2, -.1, 0), (-.2, .1, .05), (.2, .1, .05), (-.24, -.62, .02), (.24, -.62, .02), (-.2, -.6, .13), (.2, -.6, .13), (-.18, .05, .2),
            (.18, .05, .2)], .03, 2, "graphite")
    side = k.teeth(.44, 4, .15, .05, seed=4).rz(90).rx(180)
    half = jaw + k.teeth(.42, 4, .2, .06, jag=.3, seed=2).rx(180).at(0, -.58, .03) + side.at(.2, -.3, .03) + side.at(-.2, -.3, .03)
    head = half.rx(-26).at(0, 0, .05) + half.ry(180).rx(26).at(0, 0, -.05) + k.joint(.13, .46, "steel").at(0, .02, 0)
    drool = goo([((.42, -.1, .5), .1), ((.56, -.12, .44), .08), ((.44, -.12, .34), .06), ((.44, -.12, .22), .045), ((.3, .02, .66), .12)], MOULD, .02, .03, 2)
    return links + [head.rz(90).ry(6).scale(1.1).at(.36, 0, .6), drool]


@card("polymorphic_code", back="sun", az=-8, el=5, fit=.8, target=(.03, 0, .62), light="drama")
def polymorphic_code():
    """A chameleon that has got as far as cubes."""
    body = [((-.42 + n * .12, 0, .72 + .15 * math.sin(n / 7 * math.pi)), .2 + .07 * math.sin(n / 7 * math.pi)) for n in range(6)]
    head = [((-.62, 0, .78), .2), ((-.76, 0, .74), .15), ((-.88, 0, .69), .09), ((-.58, 0, .98), .12), ((-.5, 0, 1.06), .06)]
    legs = [((x + dx * t, -.12, .6 - .3 * t), .075) for x, dx in ((-.34, -.1),) for t in (0, .3, .6, .9, 1.1)]
    skin = goo(body + head + legs, amp=.02, seed=2)
    rng, cubes = random.Random(8), []
    for n in range(46):
        t = rng.random()
        a, r = rng.uniform(0, 6.28), .24 - .1 * t
        cubes.append(k.box(.13, .13, .13, .008, 1, (MOULD, PALE, DEEP)[n % 3]).at(round((.2 + t * .5) / .11) * .11, round(math.cos(a) * r / .11) * .11,
                .82 - .2 * t + round(math.sin(a) * r / .11) * .11))
    curl = [(.95 - math.cos(a) * .34 * (1 - a / 17), 0, .5 - math.sin(a) * .34 * (1 - a / 17)) for a in (n * .45 for n in range(31))]
    tail = tendril([(.6, 0, .7)] + curl, .085, tip=.3)
    legs2 = k.Geo.join(*[k.box(.12, .12, .12, .008, 1, DEEP).at(.34 + .03 * n, -.13, .62 - .11 * n) for n in range(3)])
    eye = k.lens(.13, .1, "bone", pupil="led_amber").rz(-12).at(-.64, -.16, .84)
    perch = (k.tube([(-1.35, 0, .2), (-.5, -.05, .24), (.2, -.02, .2), (.75, 0, .14), (1.4, .1, .22)], .085, 14, "graphite", 6)
            + k.ring(k.box(.03, .2, .2, .02, 1, "yellowed"), 1).at(-.95, 0, .22))
    return [skin, k.Geo.join(*cubes) + legs2, tail + eye, perch]


@card("fw_fw_fw", back="stripes", az=-30, el=8, fit=.95, lens=36, light="drama")
def fw_fw_fw():
    """The letterbox has started forwarding, and somebody is in there."""
    door = k.box(1.5, .08, 1.4, .02, mat="putty").at(-.1, .5, .75)
    flap = (k.box(.92, .05, .36, .03, mat="brass").at(-.3, .45, 1.06) + k.box(.78, .04, .2, .01, mat="black_glass").at(-.3, .42, 1.05)
            + k.box(.8, .03, .2, .01, mat="brass").rx(-64).at(-.3, .33, 1.21))
    def letter(words):
        stamp = k.quad(.15, .18, "graphite", .32, .14) + k.quad(.11, .14, "teal", .32, .14).at(0, -.001, 0)
        lines = k.Geo.join(*[k.quad(.34 - n * .06, .028, "graphite", .05, -.1 - n * .07) for n in range(3)])
        return k.box(.9, .035, .56, .01, mat="paper") + (stamp + lines).at(0, -.018, 0) + k.text(words, .2, .008, "graphite").at(-.2, -.018, .13)
    path = (((-.28, .1, .86), (58, 0, 6), .74), ((.02, -.42, .72), (34, 16, -10), .84), ((.16, -1.0, .42), (16, -13, 8), .98))
    mail = [letter("FW:").rot(*r).scale(s).at(*p) for p, r, s in path]
    ooze = goo([((-.72, .4, 1.0), .11), ((-.78, .39, .86), .09), ((-.79, .38, .7), .07), ((-.8, .38, .56), .045), ((.14, .4, 1.0), .09), ((.18, .39, .86), .07),
            ((-.74, .42, 1.16), .1)], amp=.03)
    return [door + flap, ooze, eyes(.26, .055).at(-.3, .39, 1.08), *mail]


@card("software_rot", back="flat", az=28, el=3, fit=.98, light="dusk")
def software_rot():
    """Nobody touched the box. It sagged on its own."""
    carton = k.box(.95, .3, 1.15, .015, mat="paper").subdivide(5)
    print_ = (k.box(.8, .012, .22, .003, 1, "graphite").at(0, -.15, .36).subdivide(4) + k.text("LEDGER", .14, .012, "paper").at(0, -.157, .36)
            + k.disc(.2, "yellowed", 28).at(0, -.152, -.02) + k.disc(.05, "graphite", 16).at(0, -.154, -.02))
    def sag(c):
        out, h = c.copy(), (c[:, 2] + .58) / 1.16
        out[:, 0] += .2 * h ** 2 * (1 + .3 * h)
        out[:, 2] -= .12 * h * (c[:, 0] + .5) + .05 * h
        out[:, 0] *= 1 + .16 * (1 - h) ** 2
        return out
    box_ = (carton + print_).warp(sag).at(-.08, .1, .56)
    shelves = [k.sphere(r, 24, 14, m, .32).rot(y=8).at(x, .05, z) for x, z, r, m in ((-.58, .34, .22, "yellowed"), (-.52, .62, .18, PALE), (-.4, .86, .13, "yellowed"))]
    caps = [mushroom(.42, .28, (.07, -.05), seed=1).at(.5, -.28, 0), mushroom(.24, .17, (-.06, -.03), seed=4).at(.18, -.42, 0),
            mushroom(.62, .2, (.12, 0), seed=6).at(.74, -.05, 0),
            mushroom(.26, .2, (-.05, -.02), seed=9).at(-.02, .1, 1.04), mushroom(.16, .11, (.05, 0), seed=11).at(.26, .06, 1.0)]
    foot = above_floor(goo([((-.5, -.1, .04), .17), ((-.3, -.18, .02), .14), ((.36, -.2, .02), .15), ((.56, -.1, .03), .17), ((-.66, .02, .02), .12)], amp=.04))
    return [box_, k.Geo.join(*shelves, *caps), foot]


@card("water_damage", back="split", az=20, el=15, fit=.93, light="daylight")
def water_damage():
    """One mug, one keyboard, no cover."""
    keys = k.keyboard_rows(("QWERTYU", "ASDFGHJ", "ZXCVBNM"), .2, mat="keycap", missing=((1, 3), (2, 4))).at(0, 0, .1)
    deck = k.box(1.9, .84, .12, .04, mat="putty_dark").at(.05, 0, .06)
    mug = (k.lathe([(0, 0), (.24, 0), (.27, .03), (.27, .56), (.25, .57), (.24, .54), (.24, .05), (0, .05)], 32, "bone")
            + k.torus(.15, .035, 20, 10, "bone", 200).rx(90).rz(0).ry(90).at(.27, 0, .3))
    mug = mug.ry(-112).at(.62, .02, 1.22)
    pour = k.tube([(.22, .02, 1.12), (.02, .02, 1.12), (-.13, .0, .95), (-.19, 0, .62), (-.2, 0, .2)], .12, 14, "ice", 6, size=lambda t: 1.15 - .45 * t)
    crown = k.Geo.join(*[k.tube([(.12, 0, .22), (.25, 0, .3), (.36, 0, .44 + .05 * (n % 2))], .05, 8, "ice", 4, size=lambda t: 1.3 - .8 * t).rz(n * 40) + k.sphere(.04,
            10, 8, "ice").at(.42, 0, .52 + .07 * (n % 2)).rz(n * 40) for n in range(9)]).at(-.2, 0, 0)
    loose = k.keycap("F", .2, mat="keycap").rot(x=24, y=-32).at(-.72, -.14, .68) + k.keycap("B", .2, mat="keycap").rot(x=-20, y=40).at(.3, -.44, .5)
    creep = goo([((-.86, -.3, .22), .12), ((-.98, -.2, .16), .13), ((-.72, -.36, .16), .1), ((-.92, -.08, .22), .1)], DEEP, amp=.04)
    return [deck + keys, mug, pour + crown, loose, creep]


@card("slow_loris", back="flat", az=-6, el=3, fit=.6, target=(-.05, 0, .74), light="drama")
def slow_loris():
    """Holding the line. Holding it all night."""
    pole = k.tube([(-.44, -.2, -.6), (-.46, -.2, .5), (-.42, -.2, 1.3), (-.46, -.2, 2.1)], .11, 18, "yellowed", 6)
    body = goo([((.08, .12, .05), .42), ((.06, .1, .42), .36), ((.04, .05, .95), .39), ((-.2, 0, 1.0), .25), ((.28, 0, 1.0), .25), ((-.33, .06, 1.25), .11),
            ((.42, .06, 1.25), .11)], "fur", .035, .045, 2)
    patch = goo([((-.17, -.24, 1.0), .18), ((.25, -.24, 1.0), .18), ((-.27, -.14, 1.17), .09), ((.35, -.14, 1.17), .09)], "graphite", .025, .02)
    ball = (k.dome(.155, .09, 30, 6, "led_white").stand("front") + k.dome(.085, .055, 20, 4, "black_glass").stand("front").at(-.02, -.062, -.015)
            + k.sphere(.02, 8, 6, "led_white").at(-.055, -.12, .03))
    nose = k.hull([(-.03, -.42, .86), (.11, -.42, .86), (.04, -.44, .8), (.04, -.3, .84)], .02, 2, "graphite")
    def hug(z, start, belly):
        limb = k.tube([start, *belly, (-.3, -.36, z), (-.46, -.36, z + .03)], .1, 12, "fur", 6, size=lambda t: 1.15 - .25 * t)
        return (limb
                + k.Geo.join(*[k.tube([(-.44, -.35, z - .04 + n * .06), (-.58, -.3, z - .02 + n * .06), (-.59, -.16, z - .02 + n * .06)], .036, 8, "fur",
                    4) for n in range(3)]))
    arms = k.lumpy(hug(.6, (.38, .02, .62), [(.36, -.24, .5), (.04, -.4, .52)]) + hug(.1, (.4, .02, .1), [(.36, -.28, 0), (.02, -.42, .02)]) + hug(.86, (-.14, .06, .66),
            [(-.18, -.2, .74)]), .018, 8, 3)
    return [pole, body, patch + ball.at(-.17, -.4, 1.0) + ball.at(.25, -.4, 1.0) + nose, arms]


@card("boot_sector_virus", back="rings", az=-62, el=4, fit=.98, light="drama")
def boot_sector_virus():
    """Already in the boot before anyone put a foot in it."""
    upper = k.blob([((0, .3, .3 + n * .1), .27) for n in range(7)] + [((0, .12 - n * .11, .27 - n * .012), .25 - n * .006) for n in range(5)] + [((0, -.46, .24), .22)],
            .03, "oxblood")
    upper = upper.warp(lambda c: c.clip([-9, -9, .1], [9, 9, .92]))
    sole = [(math.cos(a) * (.27 + .02 * math.cos(2 * a)), math.sin(a) * .66 - .06) for a in (n * math.pi / 14 for n in range(28))]
    tread = (k.slab(sole, .09, .015, mat="graphite").face("top").at(0, 0, .12) + k.box(.44, .4, .14, .03, mat="graphite").at(0, .36, .0)
            + k.torus(.27, .035, 28, 10, "bone").at(0, .3, .92) + k.box(.46, .3, .07, .02, mat="graphite").at(0, -.36, .02))
    laces = k.Geo.join(*[k.tube([(-.2, .06 + n * .02, .5 + n * .1), (0, .0 + n * .02, .54 + n * .1), (.2, .06 + n * .02, .5 + n * .1)], .022, 8, "bone",
            5) for n in range(4)])
    host = goo([((0, .3, .94), .22), ((0, .2, 1.08), .17), ((-.08, .34, 1.14), .16), ((-.2, .12, .84), .09), ((-.27, .14, .7), .07), ((-.28, .14, .56), .055)], MOULD,
            .024, .035, 3)
    caps = mushroom(.3, .16, (0, .1), PALE, 0, 3).at(0, .42, 1.12) + mushroom(.2, .11, (0, .08), PALE, 0, 5).at(-.05, .5, .98)
    disk = k.floppy(1.5, "graphite", title="BOOT").face("top").rz(-90).at(0, -.05, -.07)
    return [upper, tread + laces, host + caps, eyes(.17, .05).rz(-60).at(-.2, .18, 1.12), disk]


@card("unventilated_closet", back="flat", az=-8, el=1, fit=.93, light="drama")
def unventilated_closet():
    """Nobody has audited the closet. It has been very comfortable in there."""
    w, h = 1.36, 1.5
    shell = (k.box(w, .05, h, .01, mat="graphite").at(0, .75, h / 2) + k.box(w, .9, .08, .015, mat="putty").at(0, .32, h - .02)
            + k.box(w, .9, .03, .005, mat="graphite").at(0, .32, .015))
    walls = k.box(.07, .9, h, .015, mat="putty").at(w / 2, .32, h / 2) + k.box(.07, .9, h, .015, mat="putty").at(-w / 2, .32, h / 2)
    leaf = k.box(.66, .05, 1.42, .015, mat="putty").at(.33, 0, .75) + k.vents(.44, .34, 6).at(.34, -.026, 1.12) + k.vents(.44, .34, 6).at(.34, -.026, .38)
    left = leaf.rz(-118).at(-w / 2 + .02, -.14, 0)
    right = (leaf + k.handle(.2, .06, .012).ry(90).at(.6, -.026, .76)).mirror().rz(100).at(w / 2 - .02, -.14, 0)
    spill = above_floor(goo([((-.42, -.1, .02), .15), ((-.28, -.34, .02), .13), ((-.1, -.5, .01), .1), ((.4, -.16, .02), .14), ((.3, -.4, .01), .1),
            ((-.5, .2, .05), .16), ((.5, .2, .05), .16)], DEEP, amp=.04))
    crowd = k.Geo.join(*[eyes(g, r).at(x, .68, z) for x, z, g, r in ((-.5, 1.3, .13, .034), (.46, 1.33, .11, .03), (.53, 1.0, .1, .026), (-.54, .95, .1, .028))])
    return [shell + walls, left + right, spill, crowd, creature("mildew", x=.02, y=.08, turn=-6, scale=.66)]


@card("zombie_process", back="sun", az=20, el=4, fit=1.05, light="drama")
def zombie_process():
    """It finished years ago. It has kept the cuffs."""
    stone = k.slab(k.round2([(-.4, 0), (.4, 0), (.4, .98), (.24, 1.16), (-.24, 1.16), (-.4, .98)], .08), .22, .03, mat="putty").rot(x=-5, y=-8).at(-.5, .42, -.04)
    carve = (k.text("PID 7", .16, .012, "graphite").at(0, -.222, .78) + k.bay_blank(.5, .1, kind="floppy").at(0, -.222, .52) + k.slots(.42, .14, 8).at(0, -.222,
            .28)).rot(x=-5, y=-8).at(-.5, .42, -.04)
    soil = above_floor(k.lumpy(k.sphere(.95, 40, 20, "cloth_dark", .22).subdivide(1), .09, 5, 3))
    clods = k.Geo.join(*[k.lumpy(k.sphere(.06 + .03 * (n % 3), 10, 7, "cloth_dark"), .03, 9, n).at(.3 + .36 * math.cos(n * 1.1), -.12 + .3 * math.sin(n * 1.1),
            .17 + .05 * (n % 2)) for n in range(9)])
    hand = k.lumpy(k.hand(.42, "open", MOULD, DEEP, 4), .025, 7, 2).rot(x=14, y=12).at(.38, -.1, .74)
    sleeve = (k.cyl(.17, .4, .02, 24, "graphite", r2=.2).ry(6).at(.3, -.1, .12) + k.cyl(.215, .2, .03, 24, "paper").ry(9).at(.335, -.1, .5)
            + k.sphere(.028, 10, 8, "brass").at(.3, -.32, .6))
    lead = k.cable((.62, -.3, .14), (1.0, -.5, .1), .03, .0, a_dir=(0, 0, .5), b_dir=(0, 0, .4))
    return [stone + carve, soil + clods, hand, sleeve + lead]


@card("terms_of_service", back="stripes", az=-24, el=16, fit=.86, lens=36, light="daylight")
def terms_of_service():
    """It goes on for some time. Sign at the near end."""
    sheet = k.paper_strip([(.25, 1.3, 1.7), (.15, 1.0, 1.15), (.05, .8, .5), (0, .45, .1), (0, 0, .04), (0, -.5, .05), (0, -.95, .02)], 1.0, "paper", rows=3,
            up=(0, -1, .3), sub=7, seed=2)
    folds = k.paper_strip([(.95, .6, .02), (.95, -.1, .06), (.95, .6, .1), (.95, -.1, .14), (.95, .6, .18), (.95, -.1, .22), (.95, .6, .27)], .8, "paper", rows=2,
            up=(0, 0, 1), sub=0, seed=4)
    line = (k.box(.8, .012, .006, .001, 1, "graphite").at(0, -.72, .07) + k.text("X", .2, .012, "orange").face("top").at(-.33, -.6, .072)
            + k.box(1.0, .44, .02, .004, mat="paper").at(0, -.72, .05))
    pen = k.cyl(.07, .75, .02, 20, "graphite").at(0, 0, .3) + k.cyl(.074, .06, .01, 20, "brass").at(0, 0, .3) + k.cyl(.012, .28, .002, 12, "brass", r2=.06).at(0, 0, .02)
    grip = goo([((.02, 0, .42), .12), ((-.06, .02, .55), .12), ((.1, .03, .58), .13), ((.2, .08, .7), .15), ((.34, .14, .74), .17), ((.52, .2, .7), .19),
            ((.72, .26, .6), .2), ((.92, .3, .46), .2)], MOULD, .028, .03, 3)
    ink = k.tube([(-.2, -.66, .072), (-.14, -.6, .072), (-.1, -.7, .072), (-.02, -.6, .072), (.03, -.7, .072), (.1, -.62, .072)], .012, 6, "graphite", 5)
    return [sheet + line + ink, folds, (pen + grip).rot(x=-24, y=28).at(.1, -.62, .07)]


@card("living_codebase", back="sun", az=16, el=7, fit=1.0, light="drama")
def living_codebase():
    """The bonsai has taken over its own watering."""
    pot = (k.box(1.25, .7, .28, .04, mat="putty", taper=(1.08, 1.08)).at(0, 0, .2) + k.bay_blank(.42, .1, kind="floppy").at(-.28, -.365, .22)
            + k.slots(.34, .1, 8).at(.32, -.365, .22) + k.pad(.07, .07).at(-.45, -.2, 0) + k.pad(.07, .07).at(.45, -.2, 0))
    earth = k.lumpy(k.box(1.2, .66, .1, .04, mat="cloth_dark").subdivide(3), .06, 6, 1).at(0, 0, .33)
    trunk = goo([((-.12 + .09 * math.sin(n * .8) + n * .012, 0, .34 + n * .075), .155 - .009 * n) for n in range(9)] + [((-.3, -.08, .34), .1), ((.1, -.1, .34), .11),
            ((.02, .1, .34), .1)], PALE, .024, .03, 2)
    boughs = tendril([(-.05, 0, .75), (-.35, -.05, .95), (-.6, -.08, 1.0)], .085, PALE, .5) + tendril([(0, 0, .85), (.12, 0, 1.1), (.05, 0, 1.4)], .085, PALE, .5)
    leaf = [((-.66, -.06, 1.08), .19), ((-.86, -.04, 1.02), .14), ((-.46, -.06, 1.12), .17), ((-.66, -.08, 1.2), .12), ((0, 0, 1.44), .23), ((-.24, 0, 1.4), .17),
            ((.24, 0, 1.4), .18), ((.02, 0, 1.6), .16)]
    crown = goo(leaf, DEEP, .028, .09, 6)
    arm = tendril([(.06, 0, .95), (.35, -.05, 1.08), (.62, -.1, 1.1), (.8, -.12, 1.0)], .07, PALE, .6)
    can = (k.cyl(.17, .28, .02, 24, "orange", r2=.15) + k.torus(.13, .025, 18, 8, "orange", 180).rx(90).at(0, 0, .28)
            + k.tube([(-.14, 0, .06), (-.3, 0, .16), (-.38, 0, .3)], .035, 10, "orange", 5) + k.cyl(.035, .06, .01, 16, "orange", r2=.08).ry(-30).at(-.37, 0, .28))
    drops = k.Geo.join(*[k.sphere(.028, 10, 8, "ice", 1.6).at(.34 + .05 * (n % 3), -.13 + .02 * n, .74 - .07 * n) for n in range(5)])
    return [pot, earth, trunk + boughs, crown, arm + can.ry(-30).at(.86, -.13, .72), drops]
