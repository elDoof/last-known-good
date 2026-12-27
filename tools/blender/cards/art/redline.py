"""REDLINE card scenes: heat, speed and parts that were not rated for this."""
import math

from art.rs_props import bendable, cpu, flame, jet, shards, sheet, smoke, socket, streak
from cardkit import card, k


@card("redline_strike", back="burst", az=26, el=4, fit=.9, light="drama", lens=45)
def stress_test():
    """A gauge pushed past its scale until the glass gives up."""
    dial = k.gauge(.5, title="LOAD", needle=1.0).rot(x=-8, y=9).at(0, 0, .64)
    stand = k.box(.7, .34, .16, .03, mat="graphite").at(0, .12, .08) + k.box(.18, .14, .3, .02, mat="dark_steel").at(0, .14, .22)
    crack = k.poly([(0, 0), (.16, .10), (.13, .15), (.34, .30), (.15, .21), (.17, .14), (-.01, .03)], "graphite", .085).rot(x=-8, y=9).at(.1, 0, .66)
    burst = k.Geo.join(streak((.42 * math.cos(a), -.2, .8 + .42 * math.sin(a)), (.95 * math.cos(a), -.35, .8 + .85 * math.sin(a)), .022)
                       for a in (.05, .5, .95, 1.4))
    return [stand + dial + crack, shards((.3, -.2, .85), .5, 12, .1, 4, "bone", .5), burst]


@card("redline_block", back="grid", az=-32, el=5, fit=.94, light="drama", lens=45)
def blanking_plate():
    """A drive-bay cover held up as a shield. It has already stopped a few things."""
    plate = k.box(1.0, .07, .66, .03, mat="putty") + k.vents(.5, .2, 5).at(-.12, -.036, .1)
    plate += k.screws(.86, .54, .04, skip=(1,)).at(0, -.036, 0) + k.label(.34, .12, "BAY 2", bar="oxblood").at(-.2, -.037, -.18)
    dart = k.cyl(.035, .4, .004, 6, "dark_steel") + k.cyl(.075, .06, .008, 6, "steel").at(0, 0, .4)
    hits = k.Geo.join(k.disc(.075, "graphite", 9).at(x, -.036, z) + dart.aim(d).at(x, -.03, z)
                      for x, z, d in ((.27, .02, (.35, -1, .35)), (.12, -.2, (.1, -1, -.1)), (.36, -.2, (.55, -1, -.25))))
    arm = k.hand(.34, "fist", "teal", "graphite").rot(y=70).at(-.18, .22, .0) + k.segment((-.2, .24, 0), (-.5, .55, -.6), .1, .12, "graphite")
    return [(plate + hits + arm).rot(x=-10, y=-9).at(0, 0, .72)]


@card("redline_sig1", back="stripes", az=20, el=13, lens=34, fit=.86, light="drama")
def hot_path():
    """A flame racing down one copper track like a lit fuse. The capacitor has seen it coming."""
    board = k.pcb(1.9, 1.5, .05, traces=7, parts=0, seed=4).face("top")
    burnt = k.tube([(-.9, .42, .07), (-.62, .42, .07), (-.40, .2, .07), (-.18, .2, .07)], .055, 10, "toner", 3)
    fresh = k.tube([(-.18, .2, .07), (.05, .2, .07), (.18, -.12, .07), (.42, -.12, .07)], .055, 10, "copper", 3)
    blaze = flame(.30, .98, 4, 20).rot(y=-16).at(-.20, .16, .05) + flame(.14, .42, 1, 20).at(-.50, .28, .06) + flame(.09, .27, 2, 20).at(-.74, .40, .06)
    bomb = k.capacitor(.25, .74, "oxblood", bulge=1, seg=30).rz(110).at(.56, -.12, .05)
    bomb += k.eye_lamps(.24, .075, "led_amber", tilt=-18, slit=.15).rz(12).at(.51, -.39, .58)
    sparks = shards((-.12, .1, .3), .5, 8, .05, 5, "orange", .6, .7)
    return [board + bomb, burnt + fresh, blaze, sparks]


@card("redline_sig2", back="rings", az=-22, el=3, fit=.94, lens=40, light="catalogue")
def fan_curve():
    """A case fan at full speed takes off and brings its power cable with it."""
    rotor = k.fan(.95, .2, 7, "graphite", "bone", None, pitch=36) + k.fan_guard(.42, 4, .010).at(0, -.215, 0)
    rotor += k.label(.2, .1, "9000", lines=0).at(0, -.19, 0)
    fan = rotor.rot(x=48, y=-14).at(.02, 0, 1.16)
    wind = k.Geo.join(streak((x, y - .28, .74 + z), (x * 1.25, y - .5, .16 + z * .4), .022)
                      for x, y, z in ((-.34, 0, -.02), (-.12, -.12, .0), (.12, -.1, .02), (.34, 0, .05), (0, .2, .05)))
    wall = k.box(.42, .3, .18, .03, mat="putty").at(.62, .1, .09) + k.din(3, .08).face("top").at(.55, .1, .18)
    lead = k.tube([(.42, .12, 1.16), (.62, .1, .95), (.58, .06, .6), (.56, .1, .42)], .026, 8, "rubber", 4) + k.plug(.055, .16, "graphite").at(.56, .1, .28)
    flying = k.Geo.join(sheet(.34, .44, rows=5, seed=n).rot(*r).at(*p) for n, (r, p) in enumerate((((-20, 34, -20), (-.72, -.1, .36)), ((16, -28, 14), (-.70, .1, 1.05)))))
    caps = k.Geo.join(k.keycap(c, .13).rot(*r).at(*p) for c, r, p in (("F", (40, 20, 10), (-.36, -.3, .1)), ("5", (-20, -40, 0), (.18, -.35, .04))))
    return [fan + lead, wind, wall, flying + caps]


@card("syn_flood", back="flat", az=14, el=5, fit=.66, lens=45, light="drama")
def syn_flood():
    """Everybody is ringing the same doorbell."""
    bell = k.slab(k.rect2(.50, .62, .07, 4), .1, .02, mat="putty").at(0, .08, 0) + k.label(.3, .08, "RING", lines=0).at(0, -.022, -.23)
    bell += k.ringcyl(.19, .13, .05, .01, 28, "steel").stand("front").at(0, -.02, .05) + k.dome(.13, .07, 24, 6, "led_amber").stand("front").at(0, -.03, .05)
    crowd = []
    for i, (turn, reach, s, mat) in enumerate(((12, .20, .46, "orange"), (64, .30, .42, "putty"), (118, .22, .46, "orange"), (172, .32, .40, "graphite"), (232, .20, .48, "putty"), (292, .28, .44, "orange"))):
        hand = k.hand(s, "point", mat, "graphite").rz(180) + k.cyl(s * .42, s * .3, .02, 16, "graphite").at(0, 0, -s * .3) + k.cyl(s * .26, .5, .02, 14, "steel").at(0, 0, -s * .3 - .46)
        crowd.append(hand.at(s * .36, 0, -s * 1.78 - reach).rot(x=14).ry(turn).at(0, -.14 - .10 * (i % 3), .05))
    return [bell.at(0, 0, 2), k.Geo.join(crowd).at(0, 0, 2)]


@card("burn_in", back="flat", az=-24, el=8, fit=.94, light="drama", lens=45)
def burn_in():
    """Three days later the monitor has slumped, and it is still showing the test pattern."""
    set_ = k.crt(1.0, .82, .62, glass="screen_amber").subdivide(2)
    face = k.print_text("DAY 3", .20, "led_amber").at(0, -.05, .06) + k.Geo.join(k.quad(.5 - .16 * i, .035, "led_amber", 0, -.11 - i * .07).at(0, -.05, 0) for i in range(2))

    def melt(co):
        out = co.copy()
        low = ((.45 - co[:, 2]) / .9).clip(0, 1)
        out[:, 0] = co[:, 0] * (1 + .55 * low ** 2.4) + .16 * (co[:, 2] - .1) * abs(co[:, 2])
        out[:, 1] = co[:, 1] * (1 + .25 * low ** 2.4) - .10 * low ** 2
        out[:, 2] = co[:, 2] - .26 * (co[:, 0] + .1).clip(0, 1) * (1 - low * .8)
        return out
    body = (set_ + face.subdivide(1)).warp(melt).at(0, 0, .44)
    pool = k.blob([((x, y, .0), r) for x, y, r in ((-.6, -.1, .16), (-.3, -.24, .17), (.1, -.26, .2), (.45, -.2, .17), (.7, 0, .18), (.95, -.08, .09), (0, .3, .4), (-.85, -.2, .07))],
                  .03, "putty", 3).scale(1, 1, .42).at(0, 0, .03)
    return [body, pool, smoke([(-.2, .3, .85), (-.1, .3, 1.05), (-.25, .3, 1.25)], .05, .13, 6, 3, "dust")]


def alarm_clock(r=.4):
    """Wind-up clock facing -Y, centred."""
    g = k.cyl(r, r * .55, r * .1, 32, "orange").stand("front").at(0, r * .28, 0) + k.ringcyl(r * 1.04, r * .88, r * .12, .012, 32, "steel").stand("front").at(0, -r * .26, 0)
    g += k.disc(r * .9, "label", 32, .004).at(0, -r * .29, 0)
    g += k.Geo.join(k.quad(r * (.09 if i % 3 == 0 else .045), r * .18, "graphite", 0, r * .72, .008).ry(i * 30) for i in range(12)).at(0, -r * .29, 0)
    g += (k.quad(r * .10, r * .58, "graphite", 0, r * .24, .02).ry(52) + k.quad(r * .13, r * .44, "graphite", 0, r * .18, .02).ry(-38)
          + k.disc(r * .1, "oxblood", 12, .03)).at(0, -r * .29, 0)
    ear = k.dome(r * .42, r * .34, 20, 6, "steel") + k.cyl(r * .06, r * .16, .004, 8, "graphite").at(0, 0, -r * .14)
    g += ear.aim((.55, 0, .9)).at(r * .62, 0, r * .92) + ear.aim((-.55, 0, .9)).at(-r * .62, 0, r * .92)
    return g + k.cyl(r * .05, r * .34, .004, 8, "dark_steel").at(0, 0, r * .9) + k.sphere(r * .13, 12, 8, "graphite").at(0, 0, r * 1.28)


@card("boost_clock", back="rings", az=20, el=2, fit=.92, lens=45, light="drama")
def boost_clock():
    """An alarm clock leaving early, by rocket."""
    r = .44
    nozzle = k.lathe([(r * .28, 0), (r * .5, -r * .42), (r * .44, -r * .42), (r * .2, 0)], 20, "dark_steel")
    ship = alarm_clock(r) + (nozzle.at(-r * .42, 0, -r * .84) + nozzle.at(r * .42, 0, -r * .84))
    ship += k.Geo.join(jet(r * .34, r * 1.55, (0, 0, -1), (s * r * .42, 0, -r * 1.2), 2 + s, 20) for s in (-1, 1))
    ship = ship.ry(27).at(.26, 0, 1.36)
    cloud = smoke([(-.95, 0, .22), (-.55, 0, .16), (-.1, 0, .14), (.3, .1, .16)], .22, .16, 8, 5, "bone", .6, .03)
    lines = k.Geo.join(streak((x, .1, z), (x - .3, .1, z - .55), .018) for x, z in ((-.42, 1.5), (.88, 1.1), (-.6, 1.12)))
    return [ship, cloud, lines]


@card("thermal_paste", back="split", az=28, el=15, fit=.97, lens=50, light="catalogue")
def thermal_paste():
    """The syringe, the chip, and rather more than a pea. The pea is there for scale."""
    chip = cpu(.9, None)
    top = .24
    heap = k.blob([((0, 0, top), .27), ((-.2, -.1, top - .02), .2), ((.2, -.16, top - .03), .2), ((.12, .2, top), .2), ((0, 0, top + .2), .19), ((.02, 0, top + .36), .11),
                   ((.36, -.32, .16), .11), ((.4, -.44, .05), .1), ((-.38, -.3, .1), .1), ((-.4, -.42, .04), .09)], .02, "frost", 3)
    tube = k.cyl(.035, .2, .004, 14, "bone", .055).at(0, 0, 0) + k.cyl(.17, .8, .03, 28, "bone").at(0, 0, .2) + k.box(.6, .16, .05, .02, 2, "bone").at(0, 0, 1.0)
    tube += k.cyl(.09, .42, .01, 12, "teal").at(0, 0, 1.0) + k.cyl(.2, .06, .02, 24, "teal").at(0, 0, 1.4)
    tube += k.Geo.join(k.box(.16, .01, .014, .001, 1, "graphite").at(0, -.17, .34 + .09 * i) for i in range(7))
    pea = k.sphere(.085, 18, 10, "pcb_green").at(-.80, -.30, .085)
    return [chip, heap, tube.aim((.52, .05, .85)).at(.02, 0, top + .44), pea]


@card("exhaust_port", back="flat", az=50, el=5, fit=.90, lens=32, light="drama")
def exhaust_port():
    """The back of the case, seen by whoever was standing there."""
    case = k.tower(.62, .9, 1.02, "putty", ("blank",), None, power=False).rz(180)
    pipes, blast = [], []
    for i, (x, z, r, l) in enumerate(((-.13, .80, .20, .95), (.15, .54, .22, 1.10), (-.13, .27, .19, .80))):
        pipes.append(k.tube([(x, -.40, z), (x, -.60, z), (x, -.72, z + .01)], .09, 16, "copper", 4))
        pipes.append(k.ringcyl(.13, .09, .1, .012, 20, "steel").aim((0, -1, .04)).at(x, -.68, z + .01))
        blast.append(jet(r, l, (0, -1, .06 - .04 * i), (x, -.76, z + .01), i, 50))
    toast = k.mouse_body(.34, "graphite").rot(y=180, z=60).at(.10, -1.45, .15) + smoke([(.10, -1.45, .16), (.14, -1.48, .28), (.08, -1.5, .40)], .03, .055, 5, 2, "bone")
    return [case, k.Geo.join(pipes), k.Geo.join(blast), toast]


@card("zero_insertion_force", back="burst", az=-24, el=10, fit=.88, lens=36, light="drama")
def zero_insertion_force():
    """The lever was right there."""
    base = socket(1.1)
    chip = cpu(.92, None).rot(x=5, y=-13).at(0, 0, .06)
    pin = k.tube([(0, 0, 0), (.04, 0, -.05), (.11, 0, -.04)], .013, 6, "gold_pin", 3)
    bent = k.Geo.join(pin.rz(i * 40).at(-.3 + i * .1, -.52, .16 + i * .01) for i in range(8))
    arm = k.hand(.52, "fist", "orange", "graphite") + k.cyl(.23, .16, .03, 20, "graphite").at(0, 0, -.14) + k.cyl(.12, .7, .02, 18, "steel").at(0, 0, -.8)
    fist = arm.rz(160).aim((-.16, .0, -1)).at(.12, 0, .95)
    hits = k.Geo.join(streak((.5 * math.cos(a), -.2 + .3 * math.sin(a), .3 + .1 * i), (1.0 * math.cos(a), -.2 + .5 * math.sin(a), .62 + .12 * i), .024)
                      for i, a in enumerate((2.7, 3.2, 3.7, 5.6, 6.1, .3)))
    return [base, chip + bent, fist, hits, shards((0, -.1, .2), .85, 10, .09, 7, "pcb_green", .6, .75)]


@card("passive_cooling", back="sun", az=-28, el=3, fit=1.03, lens=35, light="catalogue")
def passive_cooling():
    """The heatsink as a museum piece. Please keep behind the rope."""
    plinth = k.box(1.25, .95, .26, .03, 2, "bone").at(0, 0, .13)
    plinth += k.slab(k.rect2(.56, .13, .01, 2), .015, .004, mat="brass").at(0, -.475, .14) + k.print_text("DO NOT TOUCH", .062, "graphite", lift=.017).at(0, -.475, .14)
    sink = k.heatsink(1.0, .7, .95, 8, "steel", .16).at(0, 0, .26)
    post = k.cyl(.13, .03, .008, 20, "graphite") + k.cyl(.03, .52, .004, 14, "brass").at(0, 0, .02) + k.sphere(.06, 16, 10, "brass").at(0, 0, .57)
    posts = k.Geo.join(post.at(x, y, 0) for x, y in ((-.82, -.72), (.12, -.95), (.98, -.70)))
    rope = k.cable((-.82, -.72, .5), (.12, -.95, .5), .036, .17, mat="teal") + k.cable((.12, -.95, .5), (.98, -.70, .5), .036, .17, mat="teal")
    return [plinth, sink, posts + rope]


@card("brownout", back="sun", az=18, el=2, fit=.95, lens=50, light="sodium")
def brownout():
    """A lamp that has lost its nerve. The note is from somebody upstairs."""
    base = k.cyl(.3, .09, .03, 28, "graphite").at(-.42, .1, 0) + k.rocker(.09, .13).face("top").at(-.42, -.08, .09)
    neck = k.gooseneck([(-.42, .1, .06), (-.46, .1, .6), (-.36, .1, 1.05), (.0, .05, 1.26), (.32, .0, 1.12), (.38, -.02, .92)], .045, "dark_steel", 26)
    cap = k.cyl(.13, .2, .014, 20, "brass").at(0, 0, 0) + k.Geo.join(k.torus(.132, .014, 20, 6, "brass").at(0, 0, .05 + i * .045) for i in range(4))
    glass = k.lathe([(.11, 0), (.12, .06), (.2, .18), (.285, .34), (.29, .46), (.24, .6), (.13, .69), (.0, .72)], 32, "yellowed").at(0, 0, .18)
    lamp = (cap + glass).aim((.05, -.12, -1)).at(.38, -.02, .98)
    tag = k.slab(k.rect2(.42, .25, .02, 2), .012, .002, mat="paper") + k.print_text("SORRY", .10, "graphite", lift=.014)
    note = tag.rot(y=-9).at(.72, -.32, .82) + k.tube([(.38, -.12, .98), (.50, -.28, 1.0), (.58, -.32, .92)], .008, 6, "graphite", 3)
    crack = k.poly([(0, 0), (.05, .11), (.02, .13), (.09, .27), (.0, .15), (.03, .12), (-.02, .02)], "graphite", .29).at(.30, -.08, .34)
    return [base + neck, lamp, note, crack]


def umbrella(r=.72, h=.34, ribs=8, mats=("paper", "teal")):
    """Open umbrella, rim at z=0, with scalloped panels."""
    out = []
    for i in range(ribs):
        prof = [(r * math.sin(t), h * (math.cos(t) - math.cos(1.35)) / (1 - math.cos(1.35))) for t in (1.35 * j / 8 for j in range(8, -1, -1))]
        prof = [(q * r / prof[0][0], z) for q, z in prof]
        out.append(k.lathe(prof, 6, mats[i % 2], arc=360 / ribs).rz(i * 360 / ribs))
        a = math.radians(i * 360 / ribs)
        out.append(k.tube([(q * math.cos(a), q * math.sin(a), z + .006) for q, z in prof], .010, 6, "graphite", 0))
    return k.Geo.join(out) + k.cyl(.012, .14, .002, 8, "graphite").at(0, 0, h) + k.cyl(.02, .95, .004, 10, "steel").at(0, 0, h - .95)


def wrap(co, r=.60):
    """Bends a flat front-facing sticker round an upright drum of radius r."""
    out = co.copy()
    out[:, 1] = co[:, 1] + co[:, 0] ** 2 / (2 * r)
    return out


@card("extended_warranty", back="stripes", az=16, el=7, fit=.86, lens=45, light="drama")
def extended_warranty():
    """Good cover against everything, except what is happening underneath it."""
    clause = (bendable(.62, .17, "label") + k.print_text("WARRANTY", .105, lift=.004)).warp(wrap).rot(x=-51).at(0, -.590, .312).rz(14)
    cover = (umbrella(.74, .46).rz(-7) + clause).rot(y=10).at(.0, 0, .84)
    case = k.tower(.40, .5, .60, "putty", ("optical", "blank")).rz(-14).at(-.05, .05, 0)
    rain = k.Geo.join((k.cyl(.04, .12, .006, 6, "dark_steel") + k.cyl(.08, .045, .006, 6, "steel").at(0, 0, .11)).rot(x=20 + 30 * i, y=35 * i).at(x, -.15, z)
                      for i, (x, z) in enumerate(((-.66, 1.36), (-.28, 1.50), (.62, 1.38), (.92, 1.02), (-.93, .90))))
    hit = flame(.15, .44, 1, 16).at(-.32, -.10, .02) + flame(.20, .62, 4, 16).at(.26, -.12, .0) + flame(.10, .24, 2, 16).at(-.06, -.30, .0)
    return [cover, case, rain, hit]


@card("case_fan", back="sun", az=-13, el=5, fit=.90, light="drama", lens=50)
def case_fan():
    """Six blades and a zip tie."""
    s = 1.1
    frame = k.fan(s, .2, 7, "putty", "bone", None).only("shroud")
    blade = k.loft([([(-.07, -.012), (.07, -.012), (.07, .012), (-.07, .012)], (0, 0, .1)), ([(-.17, -.012), (.15, -.012), (.15, .012), (-.17, .012)], (.04, 0, .42))], "yellowed")
    blades = k.Geo.join(blade.rz(-30).ry(i * 360 / 7 + 20).at(0, -.1, 0) for i in range(6))
    hub = k.cyl(.16, .16, .02, 28, "graphite").stand("front").at(0, -.02, 0) + k.disc(.11, "label", 24, .184) + k.print_text("6.5", .09, lift=.19)
    tie = k.box(.05, .02, .62, .006, 1, "bone").at(0, 0, .36) + k.box(.1, .07, .1, .012, 2, "bone").at(0, -.02, .12) \
        + k.Geo.join(k.box(.05, .008, .008, 0, 1, "graphite").at(0, -.012, .2 + i * .032) for i in range(12))
    tie += k.torus(.168, .018, 28, 6, "bone").stand("front").at(0, -.02, 0)
    return [(frame + blades + hub + tie.ry(6 * 360 / 7 + 24).at(0, -.15, 0) + k.screws(s * .87, s * .87, .035).at(0, -.2, 0)).rot(x=-6, y=5).at(0, 0, .6)]


@card("load_line_calibration", back="flat", az=-20, el=20, fit=.86, lens=45, light="drama")
def load_line_calibration():
    """Six positions, four labels, one hand on the wrong one."""
    plate = k.box(1.3, .1, 1.05, .03, mat="putty_dark").at(0, .05, 0) + k.screws(1.16, .9, .035).at(0, 0, 0)
    marks = []
    for i, name in enumerate("1234??"):
        a = math.radians(-125 + 50 * i)
        x, z = .46 * math.sin(a), .40 * math.cos(a) - .02
        marks.append((k.slab(k.rect2(.17, .17, .02, 2), .012, .003, mat="orange" if name == "?" else "label", back=False)
                      + k.print_text(name, .13, lift=.015)).at(x, 0, z))
    dial = k.slab(k.gear2(.25, 18, .09), .2, .03, mat="graphite") + k.disc(.17, "dark_steel", 24, .202)
    dial += k.slab([(-.05, -.2), (.05, -.2), (.045, .13), (0, .20), (-.045, .13)], .1, .015, mat="bone", back=False).at(0, -.2, 0)
    knob = dial.ry(98).at(0, 0, -.02)
    return [(plate + k.Geo.join(marks) + knob).rot(x=-24).at(0, 0, .6)]
