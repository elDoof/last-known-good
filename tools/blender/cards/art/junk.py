"""Junk cards: everything you did not ask for, looking sorry about it."""
import math

import numpy as np

from cardkit import card, creature, k

from art._office import arm, envelope, moods, mouse


@card("popup_ad", back="burst", az=-12, el=2, lens=30, light="drama", target=(0, 0, .86), dist=2.25)
def popup_ad():
    """Congratulations again. The hat is from last time."""
    hat = k.cyl(.2, .5, .005, 28, "bone", r2=.01) + k.sphere(.07, 14, 8, "graphite").at(0, 0, .5)
    hat += k.Geo.join(*[k.torus(.2 * (1 - z / .5) + .012, .018, 28, 6, "graphite").at(0, 0, z) for z in (.03, .17, .31)])
    paper = [k.box(.07, .045, .006, 0, 1, ("bone", "graphite", "putty_dark")[n % 3]).rot(x=n * 37, y=n * 53, z=n * 29).at(-1.2 + (n * .53) % 2.4, -.75 + (n * .31) % .8, .02 if n % 2 else .3 + (n * .41) % 1.5) for n in range(26)]
    return [creature("popup", 0, 0, 0, 1.0), hat.rot(y=-13, x=4).at(-.2, -.02, 1.5), k.Geo.join(*paper), creature("popup", -1.15, .7, 14, .55), creature("popup", 1.15, .75, -14, .5)]


@card("bad_sector", back="grid", az=-24, el=36, lens=40, fit=.92)
def bad_sector():
    """Kissed better. Not better."""
    case = k.drive_case(1.5, 2.1, .34, "steel")
    disc = k.platter(.66, 1, .05, "steel").at(0, .24, .14) + k.ring(k.hull([(.2, 0, 0), (.62, .035, 0), (.62, -.02, 0), (.2, 0, .004)], 0, mat="black_glass"), 3, "z", 200, 50).at(0, .24, .235)
    strip = k.box(.86, .24, .03, .012, mat="bone") + k.box(.26, .22, .035, .008, mat="putty_dark").at(0, 0, .006)
    strip += k.Geo.join(*[k.disc(.013, "graphite", 8).face("top").at(s * (.2 + i * .07), y, .018) for s in (-1, 1) for i in range(3) for y in (-.06, 0, .06)])
    plaster = (strip.rz(38) + strip.rz(-48).at(0, 0, .034)).at(.18, -.02, .27)
    reader = k.actuator(.72, 1, .03, "steel").rz(150).at(.44, -.72, .22)
    return [case, disc, plaster, reader]


@card("bloatware", back="stripes", az=24, el=5, lens=32, fit=1.0)
def bloatware():
    """The lite edition."""
    w, d, h = 1.15, .62, 1.5

    def swell(c):
        u, v, q = c[:, 0] / (w / 2), c[:, 1] / (d / 2), c[:, 2] / (h / 2)
        puff = np.clip(1 - q * q, 0, 1) * (1 - .52 * np.exp(-((q + .12) / .13) ** 2))
        x = c[:, 0] + np.sign(u) * w * .30 * np.clip(1 - np.minimum(1, v * v), 0, 1) * puff + u * w * .12 * puff
        y = c[:, 1] + np.sign(v) * d * .62 * np.clip(1 - u * u, 0, 1) * puff * np.minimum(1, np.abs(v)) + v * d * .1 * puff
        z = c[:, 2] + np.sign(q) * h * .10 * np.clip(1 - u * u, 0, 1) * np.clip(1 - np.minimum(1, v * v), 0, 1) * np.abs(q) ** 8
        return np.stack([x, y, z], 1)
    front = k.quad(1.0, .4, "graphite", 0, .44).subdivide(9) + k.quad(.8, .3, "graphite", 0, -.47).subdivide(9)
    art = front.at(0, -d / 2 - .004, 0) + k.text("LITE", .34, .004, "bone").at(0, -d / 2 - .008, .44) + k.print_text("NOW 90% BIGGER", .083, "bone").at(0, -d / 2 - .008, -.47)
    box = (k.box(w, d, h, .012, 1, "putty").subdivide(13) + art).warp(swell)
    ring = [(math.copysign(abs(math.cos(a)) ** .35, math.cos(a)) * w / 2, math.copysign(abs(math.sin(a)) ** .35, math.sin(a)) * d / 2, -.12 * h / 2) for a in (math.tau * i / 56 for i in range(56))]
    belt = k.sweep(k.rect2(.035, .13, .01, 1), [tuple(p) for p in swell(np.array(ring))], "graphite", closed=True, up=(0, 0, 1))
    buckle = k.slab(k.rect2(.24, .22, .03), .05, .01, [k.rect2(.15, .13, .02)], mat="steel").at(0, float(swell(np.array([[0, -d / 2, -.09]]))[0][1]) - .02, -.09)
    pops = [k.cyl(.045, .03, .008, 14, "steel").rot(x=70, y=n * 40).at(*p) for n, p in enumerate(((.95, -.6, .5), (1.05, -.5, .1), (-.95, -.55, .62)))]
    disc = k.cd(.3, "steel").face("top").rot(y=-6).at(-.62, -.62, -h / 2 + .04)
    return [(box + belt + buckle).rot(y=-4), k.Geo.join(*pops), disc]


@card("throttle", back="burst", az=-14, el=5, lens=36, light="drama", target=(-.06, 0, 1.0), dist=2.35)
def throttle():
    """For your comfort."""
    s = .74
    neck = k.tube([(.16, .1, 0), (.02, .02, .32), (.0, 0, .62), (0, 0, 1.0), (.02, 0, 1.3), (-.12, -.04, 1.62), (-.42, -.12, 1.66)], .115, 16, "rubber", 8,
                  size=lambda t: 1 + .75 * math.exp(-((t - .30) / .07) ** 2) + .7 * math.exp(-((t - .66) / .06) ** 2))
    head = k.box(.42, .34, .44, .08, 3, "putty", taper=(.8, .8)) + k.Geo.join(*[k.box(.05, .02, .24, .006, mat="steel").at(x, 0, .32) for x in (-.1, .1)])
    eyes = k.Geo.join(*[k.box(.13, .012, .03, 0, 1, "black_glass").rot(y=a).at(x, -.175, .02) for x in (-.09, .09) for a in (45, -45)])
    head = (head + eyes).rot(y=-148).at(-.66, -.14, 1.42)
    grip = arm(s, "grip", "bone", 1.0, "graphite", "graphite").rot(y=90).at(-.75 * s, .4 * s, 0).mirror().rot(y=-14).at(0, 0, .96)
    sweat = [k.sphere(.045, 12, 8, "frost").scale(1, 1, 1.7).rot(y=a).at(x, -.15, z) for x, z, a in ((-1.05, 1.62, -50), (-.98, 1.86, -30), (-.42, 1.98, 20))]
    return [neck, head, grip, *sweat]


@card("cookie", back="sun", az=-8, el=44, lens=42, fit=.98, light="drama")
def cookie():
    """It remembers you."""
    dough = k.lumpy(k.cyl(.95, .3, .1, 60, "rust"), .04, 3.4, 4)
    bites = [k.cyl(r, .9, 0, 24, "bone").at(x, y, -.3) for x, y, r in ((.98, .22, .3), (.86, -.22, .28), (.78, .62, .3))]
    dough = k.cut(dough, *bites)
    chips = [k.hull([(-r, -.6 * r, 0), (r, -.7 * r, 0), (.8 * r, r, 0), (-.7 * r, .8 * r, 0), (-.3 * r, 0, r), (.4 * r, .1 * r, .9 * r)], .012, 2, "graphite").rz(n * 53).at(x, y, .26)
             for n, (x, y, r) in enumerate(((-.62, .24, .13), (-.3, .68, .12), (.18, .56, .11), (-.58, -.36, .14), (.36, -.5, .12), (-.12, -.78, .11), (-.8, -.06, .08), (.46, .18, .08)))]
    eye = k.lens(.3, .16, "graphite", "black_glass", "steel", "led_red").face("top").rot(x=14).at(-.1, -.08, .24)
    napkin = k.box(2.3, 2.1, .02, .004, mat="paper").rz(12).at(.08, 0, .01)
    crumbs = [k.hull([(0, 0, 0), (r, 0, .01), (.2 * r, r, 0), (.4 * r, .3 * r, r)], .004, mat="rust").rz(n * 70).at(x, y, .02) for n, (x, y, r) in enumerate(((.92, .1, .13), (1.05, .42, .1), (.94, -.42, .12), (1.14, -.14, .08), (.8, .74, .07)))]
    return [napkin, dough, *chips, eye, *crumbs]


@card("spam", back="rings", az=26, el=39, lens=40, fit=.94)
def spam():
    """Packed in oil since the last campaign."""
    tin = k.slab(k.rect2(2.0, 1.35, .3, 6), .46, .03, [k.rect2(1.88, 1.23, .26, 6)], mat="steel").face("top") + k.slab(k.rect2(1.9, 1.25, .27, 6), .05, 0, mat="dark_steel").face("top")
    fish = [envelope(.98, "WINNER", back=n % 2 == 1).face("top").rz(90 + (-4, 3, -2, 5)[n]).rot(y=-13).at(-.62 + n * .4, .0, .32 + .02 * n) for n in range(4)]
    roll = k.sweep(k.rect2(.02, 1.2, 0, 1), [((.05 + .021 * i / 2) * math.cos(i * .42), 0, (.05 + .021 * i / 2) * math.sin(i * .42)) for i in range(34)], "steel", up=(0, 1, 0)).rz(0).at(-1.12, 0, .74)
    key = k.cyl(.035, .5, .01, 12, "steel").stand("front").at(-1.12, -.6, .74) + k.torus(.13, .03, 24, 8, "steel").rot(y=90).at(-1.12, -1.2, .74)
    label = k.slab(k.rect2(1.1, .3, .03), .012, .003, mat="bone").at(.1, -.675, .23) + k.print_text("MAIL IN OIL", .15).at(.1, -.688, .23)
    return [tin, *fish, roll + key, label]


@card("paper_jam", back="grid", az=-14, el=5, lens=34, light="drama", target=(0, -.35, .8), dist=2.35)
def paper_jam():
    """Tray A. Tray C."""
    body = k.box(2.0, 1.0, 1.7, .08, 3, "putty").at(0, .2, .87) + k.box(1.7, .1, .5, .02, mat="black_glass").at(0, -.28, .85)

    def tray(name, z):
        g = k.box(1.76, .1, .38, .04, 3, "bone").at(0, -.33, z) + k.box(.5, .05, .09, .02, mat="graphite").at(0, -.375, z + .06)
        return g + k.text(name, .22, .01, "graphite").at(-.68, -.382, z)
    pleats = [(0, -.24 - (.62 if n % 2 else .06) - .03 * (n % 3), .62 + n * .052) for n in range(10)]
    wad = k.paper_strip(pleats, 1.4, rows=0, holes=True, sub=0, t=.008).subdivide(3)
    wad = k.lumpy(wad, .05, 3.4, 5).rot(y=4)
    ball = [k.lumpy(k.sphere(r, 12, 8, "paper"), r * .5, 6 / r * .16, n).at(x, y, r * .8) for n, (x, y, r) in enumerate(((-.95, -.95, .17), (.72, -1.05, .14)))]
    top = k.box(1.0, .5, .05, .02, mat="graphite").at(0, .2, 1.74) + k.led(.05, "led_red").at(.76, -.3, 1.52) + k.eye_lamps(.4, .07, "led_amber", tilt=-24, slit=.5).at(-.1, -.3, 1.5)
    return [body + top, tray("A", 1.26), tray("C", .3), wad, *ball]


@card("nag_screen", back="flat", az=-20, el=4, lens=34, fit=.92)
def nag_screen():
    """Day 9,131. Any amount helps."""
    set_ = k.crt(1.4, 1.16, .9, "putty", "screen_amber").at(0, 0, 1.16 / 2 + .02) + moods(1.4, "sad").at(0, 0, .72)
    set_ += k.tape_strip(.42, .13, "cloth_dark", 2).rot(y=-32).at(-.52, -.004, 1.08)
    board = k.slab([(-.62, -.29), (.6, -.31), (.63, .27), (.1, .31), (-.6, .28)], .035, .004, mat="card_stock") + k.print_text("PLEASE", .2).at(0, -.037, .12) + k.print_text("REGISTER", .2).at(0, -.037, -.1)
    cup = k.lathe([(.17, 0), (.2, .36), (.18, .36), (.15, .03), (0, .03)], 24, "steel") + k.cyl(.075, .014, .003, 16, "brass").rot(x=60).at(.02, -.05, .36)
    coin = k.cyl(.085, .02, .004, 18, "brass").at(.62, -1.0, 0) + k.cyl(.085, .02, .004, 18, "brass").at(.86, -.82, 0)
    return [set_, board.rot(x=-16, y=-4).at(-.16, -.5, .32), cup.at(.72, -.62, 0), coin]


@card("memory_leak", back="rings", az=20, el=8, lens=34, fit=.94)
def memory_leak():
    """Hung out to dry."""
    line = k.tube([(-1.35, 0, 2.02), (-.6, 0, 1.94), (.6, 0, 1.94), (1.35, 0, 2.02)], .02, 8, "bone")
    stick = k.ram_stick(1.7, .56, 6, "ribbon").rot(y=5).at(0, .02, 1.32)
    pegs = [k.box(.07, .05, .34, .012, mat="card_stock").rot(y=s * 5).at(x + s * .02, -.05 * s, 1.92 - x * .08) for x in (-.55, .55) for s in (-1, 1)]
    drops = [k.lathe([(0, 0), (.055, .03), (.07, .08), (.045, .15), (0, .27)], 14, "frost").scale(s).at(x, -.02, z) for x, z, s in ((-.38, 1.0, 1.0), (.14, .84, 1.5), (.42, 1.08, .8), (.06, .52, 1.2))]
    pail = k.lathe([(.38, 0), (.52, .5), (.55, .5), (.55, .54), (.5, .54), (.36, .04), (0, .04)], 32, "steel", edge=(3,)) + k.cyl(.49, .02, 0, 32, "frost").at(0, 0, .46)
    pail += k.tube([(-.53, 0, .5), (-.45, -.46, .3), (.0, -.66, .2), (.45, -.46, .3), (.53, 0, .5)], .022, 8, "dark_steel")
    pool = k.lumpy(k.cyl(.8, .02, .008, 40, "frost"), .09, 2.4, 3).scale(1.25, .8, .2).at(.12, -.1, .012)
    return [line, stick, *pegs, *drops, pail.at(.06, 0, 0), pool]


@card("malware", back="sun", az=-36, el=4, lens=32, fit=.94, light="drama")
def malware():
    """A lovely horse. Free. No questions."""
    hull = k.box(.72, 1.5, .8, .09, 3, "putty").at(0, .1, 1.05) + k.slots(.5, .26, 7).face("right").at(-.361, .56, 1.12)
    hatch = k.box(.02, .62, .46, .01, mat="black_glass").at(-.362, -.08, 1.04) + k.box(.03, .62, .46, .01, mat="bone").rot(y=-62).at(-.58, -.08, .76)
    lurk = [k.sphere(.05, 12, 8, "led_white").at(-.385, y, z) for y, z in ((-.26, 1.14), (-.12, 1.14), (.02, .96), (.14, .96))]
    neck = k.hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((.24, -.62, 1.1), (.24, -.1, 1.42), (.17, -.92, 1.66), (.17, -.5, 1.84))], .04, 3, "putty")
    head = k.hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((.19, -.5, 1.92), (.19, -.62, 1.5), (.15, -1.42, 1.32), (.15, -1.46, 1.56), (.18, -.85, 1.93))], .04, 3, "putty")
    head += k.Geo.join(*[k.cyl(.07, .22, .004, 8, "putty", r2=.012).at(s * .11, -.56, 1.88) for s in (-1, 1)])
    head += k.disc(.065, "black_glass", 14).face("right").at(-.19, -.9, 1.74) + k.disc(.035, "black_glass", 10).face("right").at(-.155, -1.36, 1.5) + k.box(.32, .3, .03, .01, mat="graphite").rot(x=12).at(0, -1.32, 1.4)
    mane = [k.floppy(.46, "graphite").rot(z=-90).at(.012, y, z) for y, z in ((-.36, 1.96), (-.14, 1.74), (.08, 1.52))]
    legs = k.Geo.join(*[k.box(.17, .2, .62, .03, mat="putty", taper=(1.2, 1.2)).at(x, y, .48) for x in (-.24, .24) for y in (-.46, .68)])
    cart = k.box(.86, 1.7, .1, .03, mat="graphite").at(0, .1, .2) + k.Geo.join(*[k.wheel(.24, .1, "rubber", "steel").at(x, y, .24) for x in (-.48, .48) for y in (-.5, .72)])
    tail = k.bundle((0, .86, 1.36), (0, 1.12, .62), ("graphite", "bone", "graphite"), .025, .04, .02, (0, .4, .1), (0, .1, .3))
    tag = k.slab(k.round2([(-.34, -.17), (.27, -.17), (.38, 0), (.27, .17), (-.34, .17)], .02), .02, .004, mat="bone") + k.print_text("FREE", .19, lift=.022)
    return [hull + hatch, *lurk, neck, head, *mane, legs, cart, tail, tag.rz(-64).rot(x=6).at(-.36, -.86, 1.16)]


@card("ransom_note", back="split", az=-10, el=50, lens=42, fit=1.03, light="drama")
def ransom_note():
    """They have the mouse."""
    page = k.slab(k.rect2(2.1, 1.55, .01), .012, .002, mat="sepia").face("top").rz(5)
    clips = []
    for n, (c, x, y, s, turn, font) in enumerate((("P", -.72, .36, .66, -7, "sans"), ("A", -.16, .4, .6, 9, "mono"), ("Y", .4, .36, .7, -5, "sans"), ("U", -.66, -.36, .7, 8, "mono"), ("P", -.1, -.33, .6, -11, "sans"))):
        back, ink = (("bone", "graphite"), ("graphite", "bone"))[n % 2]
        clip = k.slab(k.rect2(s * .82, s * .98, 0), .014, 0, mat=back) + k.text(c, s * .95, .004, ink, font).at(0, -.014, 0)
        clips.append(clip.rot(y=turn).at(x, 0, y).face("top").at(0, 0, .014).rz(5))
    victim = mouse(1.05, "putty", [(0, -.66, .14), (.12, -.82, .04), (.45, -.8, .04)]).rz(52)
    loop = [(.35 * math.cos(a), 0, .19 + .22 * math.sin(a)) for a in (math.tau * i / 16 for i in range(16))]
    ropes = [k.tube(loop, .034, 8, "graphite", 2, True).rot(z=52 + t).at(dx, dy, 0) for t, dx, dy in ((0, -.1, -.08), (14, .06, .04), (-14, .2, .14))]
    return [page, *clips, k.Geo.join(victim, *ropes).at(.72, -.32, .02)]


@card("orphan_process", back="flat", az=-16, el=3, lens=32, fit=.92, light="dusk")
def orphan_process():
    """Tied up outside. They said five minutes."""
    pup = k.crt(.95, .8, .66, "putty", "screen_amber", controls=False).at(0, 0, .5) + moods(.95, "sad").at(0, 0, .55)
    pup += k.Geo.join(*[k.foot(.2, .28, .12, "graphite").at(s * .26, .14, 0) for s in (-1, 1)]) + k.box(.6, .4, .05, .02, mat="graphite").at(0, .3, .11)
    post = k.cyl(.12, 1.75, .04, 24, "dark_steel").at(1.0, .35, 0) + k.cyl(.24, .08, .03, 24, "graphite").at(1.0, .35, 0) + k.sphere(.16, 20, 12, "dark_steel").at(1.0, .35, 1.8)
    post += k.torus(.14, .035, 24, 8, "steel").rot(x=70).at(1.0, .2, 1.08) + k.Geo.join(*[k.ringcyl(.128, .1, .12, .004, 24, "bone").at(1.0, .35, z) for z in (1.3, 1.5)])
    lead = k.tube([(.3, .52, .36), (.62, .3, .1), (.8, .0, .2), (.98, .08, .7), (1.0, .06, .98), (1.0, .18, 1.12)], .035, 10, "rubber", 8)
    bowl = k.lathe([(.27, 0), (.21, .15), (.19, .15), (.16, .05), (0, .05)], 28, "steel").at(-.78, -.45, 0) + k.keycap("0", .1, 1.0, "bone").rot(x=14, y=20).at(-.8, -.47, .07)
    return [pup.rot(x=-5).rz(9), post, lead, bowl]
