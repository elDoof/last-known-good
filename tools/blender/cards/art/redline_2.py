"""REDLINE card scenes, second half: the uncommon and rare ways to void a warranty."""
import math

from art.rs_props import bolt, cpu, flame, jet, legs, shards, smoke, streak
from cardkit import card, creature, k


@card("busy_loop", back="rings", az=16, el=4, fit=.86, lens=45, light="drama")
def busy_loop():
    """A mouse in a wheel, waiting as fast as it can."""
    r, w, c = .66, .40, .78
    rims = k.Geo.join(k.torus(r, .04, 44, 8, "bone").stand("front").at(0, y, c) for y in (-w / 2, w / 2))
    rungs = k.ring(k.cyl(.018, w, 0, 8, "bone").stand("front").at(0, w / 2, r), 24, "y").at(0, 0, c)
    stand = k.Geo.join(k.tube([(s * .5, w / 2 + .1, .03), (0, w / 2 + .08, c)], .045, 10, "graphite", 0) for s in (1, -1))
    stand += k.box(1.3, .8, .07, .02, 2, "graphite").at(0, .1, .035) + k.ring(k.cyl(.02, r, 0, 8, "graphite"), 3, "y").at(0, w / 2, c)
    mouse = k.mouse_body(.80, "putty").rz(90) + k.sphere(.04, 14, 10, "graphite").at(.41, -.02, .13)
    mouse += k.Geo.join(k.cyl(.105, .035, .01, 20, "graphite").stand("front").rot(z=-14, x=-12).at(.17, y, .36) for y in (-.10, .12))
    mouse += k.disc(.05, "black_glass", 16, .02).rot(x=-14, z=16).at(.29, -.168, .17) + k.disc(.02, "led_white", 10, .024).rot(x=-14, z=16).at(.30, -.168, .185)
    mouse = mouse.rot(y=-16).at(.06, 0, .32)
    paws = k.Geo.join(k.capsule(.05, .24, 10, 3, "graphite").rot(y=a).at(x, -.14, z) for x, z, a in ((.36, .30, 62), (.20, .20, -40), (-.12, .17, 48), (-.30, .24, -62)))
    tail = k.tube([(-.30, 0, .46), (-.46, -.12, .62), (-.36, -.22, .84), (-.56, -.26, 1.0), (-.92, -.26, 1.0)], .026, 8, "rubber", 5)
    burn = k.Geo.join(jet(q, l, d, at, i, 16) for i, (q, l, d, at) in enumerate(((.15, .50, (-1, 0, .28), (-.58, -.26, .60)), (.13, .42, (-.8, 0, -.10), (-.50, -.26, .33)), (.10, .34, (-1, 0, .7), (-.60, -.26, .86)))))
    return [rims + rungs, stand, mouse + paws + tail, burn]


@card("junction_temperature", back="burst", az=-20, el=22, fit=1.0, lens=45, light="drama")
def junction_temperature():
    """Breakfast, within spec."""
    chip = cpu(1.1, None, "dark_steel")
    z = .27
    white = k.blob([((x, y, 0), r) for x, y, r in ((0, 0, .3), (-.24, .08, .22), (.24, -.05, .24), (.05, -.3, .2), (.1, .26, .2), (-.2, -.24, .16), (.38, .16, .12), (.32, -.36, .11), (-.44, -.06, .10))],
                   .022, "bone", 3).scale(1.05, 1.05, .20).at(0, 0, z)
    yolk = k.dome(.17, .13, 28, 8, "orange").at(.0, -.02, z + .04)
    drip = k.capsule(.055, .2, 12, 4, "bone").at(.42, -.5, .12)
    read = k.sevenseg("95", .34, "led_red", "black_glass").rot(x=-6, z=-18).at(.42, .46, .62) + k.cyl(.035, .30, .004, 12, "graphite").at(.42, .50, .18)
    steam = k.Geo.join(smoke([(x, .1, .5), (x + .06, .1, .66), (x - .02, .12, .84)], .03, .06, 6, s, "dust", .25) for x, s in ((-.46, 1), (-.24, 4)))
    return [chip, white + drip, yolk, read, steam]


@card("magic_smoke", back="sun", az=14, el=3, fit=1.0, lens=45, light="drama")
def magic_smoke():
    """It got out, and it has opinions."""
    chip = k.chip_dip(12, .86, .34, .16, leg=.10)
    lid = k.box(.42, .32, .05, .01, 2, "graphite").rot(y=-48).at(.44, -.02, .38)
    t = .27
    tail = [((.04, 0, t - .04), .045), ((.0, 0, t + .05), .06), ((-.07, 0, t + .13), .075), ((-.06, 0, t + .22), .095), ((.03, 0, t + .30), .13), ((.03, 0, t + .40), .17)]
    chest = [((0, 0, t + .56), .24), ((-.14, 0, t + .66), .20), ((.14, 0, t + .66), .20), ((-.30, 0, t + .70), .13), ((.30, 0, t + .70), .13)]
    head = [((0, -.04, t + 1.04), .21), ((-.08, -.04, t + 1.0), .17), ((.08, -.04, t + 1.0), .17), ((.02, 0, t + 1.24), .12), ((.09, 0, t + 1.34), .08), ((.19, 0, t + 1.37), .055), ((.26, 0, t + 1.33), .035)]
    arms = k.tube([(.36, -.04, t + .70), (.42, -.18, t + .48), (.14, -.34, t + .46), (-.18, -.34, t + .54)], .085, 14, "bone", 5)
    arms += k.tube([(-.36, -.04, t + .70), (-.42, -.18, t + .44), (-.14, -.40, t + .42), (.20, -.38, t + .52)], .085, 14, "bone", 5) + k.sphere(.10, 16, 10, "bone").at(.21, -.38, t + .54) + k.sphere(.10, 16, 10, "bone").at(-.2, -.34, t + .56)
    face = k.eye_lamps(.18, .07, "led_amber", tilt=16, slit=.35).at(0, -.245, t + 1.06) + k.slab([(-.09, 0), (.10, .03), (.12, .06), (.0, .012), (-.08, .025)], .02, 0, mat="graphite").at(0, -.235, t + .90)
    return [chip + lid, k.blob(tail + chest, .02, "dust", 3), k.blob(head, .018, "bone", 3), arms, face]


@card("cold_boot", back="grid", az=-30, el=4, fit=.92, lens=40, light="daylight")
def cold_boot():
    """One frozen boot, one power button."""
    sole = k.slab([(-.62, 0), (-.05, 0), (0, .05), (.12, .05), (.16, 0), (.46, 0), (.46, .12), (-.66, .12), (-.70, .06)], .36, .02, mat="graphite").at(0, .18, 0)
    toe = k.hull([(-.66, -.15, .12), (-.66, .15, .12), (.44, -.16, .12), (.44, .16, .12), (-.62, -.12, .30), (-.62, .12, .30), (-.40, -.13, .40), (-.40, .13, .40), (-.02, -.15, .55), (-.02, .15, .55),
                  (.42, -.15, .55), (.42, .15, .55)], .06, 3, "yellowed")
    shaft = k.loft([([(x * a, y * a) for x, y in k.rect2(.46, .32, .13, 4)], (.21 + dx, 0, z)) for z, a, dx in ((.42, 1.0, 0), (.62, 1.0, .01), (.84, 1.06, .02), (1.0, 1.14, .03))], "yellowed")
    laces = k.Geo.join(k.capsule(.022, .3, 8, 3, "bone").stand("front").at(-.24 + i * .068, .15, .47 + i * .055) for i in range(4))
    laces += k.Geo.join(k.capsule(.022, .28, 8, 3, "bone").stand("front").at(-.015 + .0 * i, .14, .70 + i * .09) for i in range(3))
    snow = k.blob([((.02 + .11 * i, y, 1.02 + .02 * (i % 2)), .09) for i in range(5) for y in (-.13, .0, .13)] + [((-.52 + .1 * i, y, .30 + .055 * i), .085) for i in range(4) for y in (-.1, .1)], .02, "frost", 3)
    ice = k.Geo.join(k.cyl(.034, .16 + .07 * ((i * 3) % 4), 0, 8, "frost", .002).rot(x=180).at(-.02 + .115 * i, -.2, .99) for i in range(5))
    ice += k.Geo.join(k.cyl(.03, .10 + .05 * ((i * 2) % 3), 0, 8, "frost", .002).rot(x=180).at(-.55 + .10 * i, -.16, .29 + .05 * i) for i in range(4))
    boot = (sole + toe + shaft + laces + snow + ice).rot(y=-17).at(.12, 0, .32)
    pad = k.cyl(.44, .12, .03, 36, "graphite").at(-.36, 0, 0) + k.cyl(.33, .07, .025, 36, "bone").at(-.36, 0, .11)
    return [boot, pad, shards((-.3, -.1, .3), .7, 8, .07, 3, "frost", .7, .8)]


@card("liquid_metal", back="rings", az=-16, el=5, fit=1.0, lens=45, light="drama")
def liquid_metal():
    """Something chrome climbing out of the bargain bin. It kept the tag."""
    hand = k.hand(.5, "open", "steel", "steel").subdivide(1).at(0, 0, .68)
    arm = k.loft([(k.circle2(r, 24), (x, 0, z)) for r, x, z in ((.52, 0, .02), (.34, .0, .06), (.23, .01, .16), (.18, .02, .34), (.17, .01, .52), (.2, 0, .66), (.19, 0, .74))], "steel")
    pool = k.blob([((x, y, 0), r) for x, y, r in ((0, 0, .5), (-.5, -.12, .28), (.48, -.1, .3), (.78, -.22, .16), (-.82, .0, .15), (.1, -.42, .24), (-.35, .3, .3), (.4, .3, .25))], .03, "steel", 3).scale(1, 1, .14)
    drops = k.Geo.join(k.sphere(r, 16, 10, "steel", s).at(x, -.1, z) for x, z, r, s in ((.42, .62, .05, 1.3), (.50, .40, .035, 1.4), (-.44, .5, .045, 1.3), (.95, .05, .05, .7), (-.98, .04, .04, .7)))
    tag = k.slab([(-.2, -.12), (.2, -.12), (.2, .12), (-.12, .12), (-.2, .04)], .012, .002, [k.circle2(.022, 10, -.15, .045)], mat="paper") + k.print_text("SALE", .11, "graphite", lift=.014).at(.03, 0, -.02)
    note = tag.rot(y=16).at(.42, -.24, .86) + k.tube([(.20, -.10, .80), (.24, -.2, .90), (.28, -.25, .93)], .01, 6, "graphite", 3)
    return [arm + hand, pool, drops, note]


@card("unlocked_multiplier", back="split", az=26, el=3, fit=.90, lens=40, light="drama")
def unlocked_multiplier():
    """The factory lock, open, with the number already wound up."""
    lock = k.box(.86, .36, .72, .06, 4, "yellowed").at(0, 0, .36) + k.box(.9, .4, .1, .03, 2, "graphite").at(0, 0, .07) + k.box(.9, .4, .1, .03, 2, "graphite").at(0, 0, .65)
    lock += k.sevenseg("99", .26, "led_amber").at(.12, -.18, .37) + k.print_text("x", .30, "graphite", lift=.004).at(-.27, -.18, .37)
    hoop = k.tube([(-.27, 0, 0), (-.27, 0, .36)] + [(-.27 * math.cos(a), 0, .36 + .27 * math.sin(a)) for a in (math.pi * i / 10 for i in range(1, 10))] + [(.27, 0, .36), (.27, 0, .12)], .062, 14, "steel", 0)
    hoop = hoop.rot(y=-38, about=(-.27, 0, .06)).at(0, 0, .66)
    ring = k.ringcyl(.17, .10, .04, .01, 24, "brass").stand("front") + k.box(.07, .035, .5, .008, 1, "brass").at(0, -.02, -.38) + k.box(.14, .035, .06, .006, 1, "brass").at(.07, -.02, -.58) + k.box(.11, .035, .06, .006, 1, "brass").at(.06, -.02, -.47)
    key = ring.rot(x=-10, y=38).at(-.80, -.30, .46)
    pops = k.Geo.join(streak((.30 + .07 * i, 0, .80), (.40 + .22 * i, 0, 1.22 - .10 * i), .024) for i in range(3))
    return [lock + hoop, key, pops]


@card("dummy_load", back="sun", az=14, el=7, fit=1.03, lens=50, light="drama")
def dummy_load():
    """A resistor on holiday. Four hundred watts and not one thought."""
    body = k.lathe([(0, 0), (.12, .01), (.21, .06), (.235, .16), (.20, .28), (.19, .42), (.19, .72), (.20, .84), (.235, .96), (.21, 1.07), (.12, 1.12), (0, 1.13)], 32, "bone")
    body += k.Geo.join(k.cyl(.197, .075, .003, 32, m).at(0, 0, .36 + i * .13) for i, m in enumerate(("oxblood", "graphite", "teal")))
    lens_ = k.slab(k.rect2(.18, .13, .04, 3), .035, .008, mat="black_glass")
    body += (lens_.at(-.105, 0, 0) + lens_.at(.105, 0, 0) + k.box(.40, .02, .03, .004, 1, "graphite").at(0, -.012, .045)).at(0, -.215, .96)
    body += k.slab([(-.07, .02), (0, 0), (.08, .035), (.07, .05), (0, .022), (-.06, .036)], .015, 0, mat="graphite").at(0, -.20, .80)
    lie = body.rot(y=-46).at(.02, -.02, .52)
    cloth = k.slab(k.rect2(1.12, .56, .02, 2), .035, .008, mat="teal").face("top").rot(y=46).at(-.44, 0, .72) + k.slab(k.rect2(.95, .56, .02, 2), .035, .008, mat="teal").face("top").rot(y=4).at(.40, 0, .34)
    frame = k.Geo.join(k.tube([(-.86, y, 1.14), (.02, y, .23), (.02, y, .23), (.20, y, .0)], .028, 8, "graphite", 0) + k.tube([(-.46, y, .0), (-.02, y, .34), (.90, y, .27), (.90, y, .0)], .028, 8, "graphite", 0) for y in (-.31, .31))
    limbs = k.tube([(.10, -.10, .50), (.44, -.16, .72), (.78, -.10, .42), (.90, -.08, .52)], .028, 8, "steel", 4) + k.tube([(.10, .10, .50), (.52, .06, .66), (.88, .0, .46), (.98, .0, .58)], .028, 8, "steel", 4)
    arm = k.tube([(-.20, -.20, .92), (.06, -.42, .74), (.28, -.42, .88)], .026, 8, "steel", 4)
    drink = k.cyl(.075, .22, .008, 20, "paper", .105).at(.31, -.42, .84) + k.cyl(.009, .3, 0, 6, "graphite").rot(y=18).at(.31, -.42, .98) + k.cyl(.15, .08, 0, 10, "yellowed", .004).rot(y=-22).at(.26, -.44, 1.12)
    return [lie, cloth + frame, limbs + arm, drink]


@card("interrupt_storm", back="stripes", az=12, el=6, fit=.90, lens=40, light="drama")
def interrupt_storm():
    """Four apologies per second, delivered from above."""
    balls = [((x, y, 1.45 + z), r) for x, y, z, r in ((-.62, 0, 0, .22), (-.32, -.05, .1, .3), (.02, 0, .2, .34), (.38, -.04, .1, .3), (.68, 0, 0, .21), (0, .1, 0, .34), (-.2, -.12, -.06, .22), (.22, -.12, -.06, .22))]
    cloud = k.blob(balls, .03, "graphite", 3)
    zaps = k.Geo.join(bolt(h, .36, .07, "led_amber").rot(y=a).at(x, -.14 + .04 * i, z) for i, (x, z, h, a) in enumerate(((-.62, .32, .98, 4), (-.16, .18, 1.1, -3), (.28, .26, 1.0, 5), (.70, .40, .85, -6))))
    desk = k.box(1.5, .62, .09, .03, 3, "putty").at(0, 0, .045) + k.keyboard_rows(("1234567890", "QWERTYUIO", "ASDFGHJKL"), .14, .25, 1, ((0, 1), (1, 4), (2, 5), (0, 8))).at(0, 0, .085)
    up = k.Geo.join(k.keycap(c, .17, mat=m).rot(*r).at(*p) for c, m, r, p in (("!", "orange", (30, 20, 10), (-.40, -.30, .34)), ("!", "keycap", (-20, -30, 0), (.04, -.36, .38)), ("!", "orange", (20, 40, 0), (.50, -.30, .36))))
    return [cloud, zaps, desk, up]


@card("ln2_pot", back="flat", az=24, el=8, fit=.92, lens=42, light="daylight")
def ln2_pot():
    """A copper pot, a lot of very cold fog, and the good gloves."""
    pot = k.lathe([(.30, .12), (.30, .92), (.345, .95), (.345, 1.0), (.25, 1.0), (.24, .5), (0, .5)], 36, "copper") + k.Geo.join(k.torus(.302, .016, 36, 6, "copper").at(0, 0, .25 + i * .12) for i in range(5))
    chip = cpu(.95, None).at(0, 0, 0)
    ice = k.Geo.join(k.cyl(.03, .14 + .07 * (i % 3), 0, 8, "frost", .002).rot(x=180).at(.33 * math.cos(a), .33 * math.sin(a), .96) for i, a in enumerate(math.radians(200 + 24 * j) for j in range(9)))
    fog = k.blob([((x, y, z), r) for x, y, z, r in ((0, 0, 1.0, .2), (-.2, -.1, 1.02, .15), (.16, -.14, 1.04, .15), (-.36, -.12, .9, .12), (-.42, -.16, .72, .11), (-.43, -.2, .54, .12), (-.46, -.26, .36, .14), (-.52, -.34, .18, .17),
                                                     (-.3, -.46, .1, .16), (-.78, -.3, .1, .16), (0, -.56, .07, .14), (.28, -.54, .06, .12), (-.98, -.2, .06, .1), (.36, .0, .94, .08))], .024, "frost", 3)
    flask = k.lathe([(0, 0), (.17, .01), (.18, .06), (.18, .5), (.12, .6), (.10, .72), (.125, .75), (.09, .75), (.08, .6)], 26, "bone") + k.quad(.2, .16, "label", 0, .3, .182)
    pour = flask.rot(y=-116).at(1.06, 0, 1.42)
    mitt = k.hand(.36, "grip", "teal", "graphite").aim((-.55, 0, .8)).at(1.03, -.12, 1.02) + k.cyl(.17, .3, .03, 18, "teal", .2).aim((.6, 0, -.8)).at(1.0, -.12, 1.06)
    stream = k.tube([(.40, 0, 1.66), (.26, 0, 1.6), (.16, 0, 1.4), (.14, 0, 1.05)], .06, 12, "frost", 4)
    return [chip + pot, ice + fog + stream, pour, mitt]


@card("thermal_runaway", back="stripes", az=-14, el=1, fit=.90, lens=45, light="drama")
def thermal_runaway():
    """It is getting away from us."""
    glass = k.capsule(.15, 1.02, 26, 6, "bone").at(0, 0, .16) + k.sphere(.29, 30, 18, "orange").at(0, 0, .14)
    glass += k.box(.09, .02, .70, .008, 1, "orange").at(0, -.145, .66) + k.Geo.join(k.box(.12 if i % 2 else .07, .012, .02, 0, 1, "graphite").at(.075, -.142, .50 + i * .085) for i in range(7))
    face = k.eye_lamps(.23, .075, "led_amber", tilt=-16, slit=.15).at(.03, -.285, .20) + k.poly(k.circle2(.07, 16), "graphite").at(.04, -.282, .03)
    runner = (glass + face).rot(y=28).at(-.05, 0, .52)
    hot = k.Geo.join(jet(q, l, d, at, i, -14, 1) for i, (q, l, d, at) in enumerate(((.24, .78, (-.75, 0, .62), (.36, .06, 1.42)), (.21, .70, (-1, 0, .34), (.18, .08, 1.12)), (.17, .56, (-1, 0, .16), (.02, .08, .84)))))
    run = legs([(.05, -.10, .50), (-.10, .10, .48)], [(.50, -.12, .20), (-.60, .10, .34)], .05, "graphite", "graphite", .36, .16)
    arms = k.limb([(.30, -.18, .98), (.56, -.30, .82), (.80, -.28, 1.04)], .038, .9, "graphite") + k.hand(.17, "open", "bone").aim((.5, 0, .9)).at(.80, -.28, 1.04)
    dust = smoke([(-.74, .05, .10), (-.95, .05, .13), (-1.18, .05, .1)], .10, .14, 6, 4, "bone", .5)
    return [runner, hot, run + arms, dust]


@card("halt_and_catch_fire", back="burst", az=16, el=-4, fit=.50, lens=38, light="drama", target=(.16, 0, 1.30))
def halt_and_catch_fire():
    """It documents itself."""
    back = k.Geo.join(flame(r, h, i, 16).at(x, .55, z) for i, (x, z, r, h) in enumerate(((-.62, .70, .30, 1.10), (-.12, 1.10, .34, 1.25), (.50, 1.05, .32, 1.15), (.98, .75, .28, .95))))
    front = k.Geo.join(flame(r, h, i + 5, 16).at(x, -.75, z) for i, (x, z, r, h) in enumerate(((-.52, .52, .20, .56), (.02, .44, .17, .44), (.62, .46, .21, .52), (.95, .50, .16, .44))))
    return [creature("redline"), back, front]


@card("simultaneous_multithreading", back="split", az=30, el=9, fit=.92, lens=45, light="catalogue")
def simultaneous_multithreading():
    """Two threads. One of them is cardboard."""
    end = k.lathe([(.05, 0), (.27, 0), (.28, .04), (.24, .09), (.12, .11), (.05, .11)], 28, "bone")
    wound = k.lathe([(.12, .1), (.23, .12), (.245, .2), (.245, .6), (.23, .68), (.12, .7)], 28, "teal")
    turns = k.Geo.join(k.torus(.244, .011, 28, 5, "teal").at(0, 0, .15 + i * .042) for i in range(13))
    real = (end + wound + turns + end.scale(1, 1, -1).at(0, 0, .8)).at(-.36, 0, 0)
    needle = k.cyl(.004, 1.25, .001, 10, "steel", .03) + k.torus(.045, .014, 16, 6, "steel").stand("front").scale(1, 1, 1.7).at(0, 0, 1.30)
    thread = k.tube([(-.2, -.18, .55), (.0, -.42, .30), (-.1, -.62, .05), (.35, -.72, .03), (.62, -.55, .3), (.60, -.32, .8), (.50, -.22, 1.12)], .013, 6, "teal", 5)
    flat = [(-.27, 0), (.27, 0), (.27, .05), (.2, .11), (.245, .13), (.245, .67), (.2, .69), (.27, .75), (.27, .8), (-.27, .8), (-.27, .75), (-.2, .69), (-.245, .67), (-.245, .13), (-.2, .11), (-.27, .05)]
    card_ = k.slab(flat, .022, .002, mat="card_stock", face_mat="label") + k.quad(.45, .5, "yellowed", 0, .4, .024)
    card_ += k.Geo.join(k.quad(.44, .012, "graphite", 0, .18 + i * .05, .026).ry(3) for i in range(10))
    prop = k.box(.05, .5, .03, .004, 1, "card_stock").rot(x=52).at(0, .16, .2) + k.tape_strip(.2, .07, "yellowed").face("back").at(0, .0, .4)
    fake = (card_ + prop).rot(x=-7).rz(-16).at(.46, .22, 0)
    return [real, needle.rot(x=-12, y=17).at(.12, -.2, .02), thread, fake]


@card("silicon_lottery", back="burst", az=-24, el=5, fit=.93, lens=42, light="sodium")
def silicon_lottery():
    """Two good dies and a dud. The house always tests."""
    box = k.box(1.0, .6, .86, .05, 4, "putty").at(0, 0, .60) + k.box(1.06, .68, .18, .03, 3, "teal").at(0, 0, .09) + k.box(1.04, .5, .24, .05, 3, "teal").at(0, .03, 1.12)
    box += k.print_text("SILICON", .14, "paper").at(0, -.222, 1.12) + k.slab(k.rect2(.9, .46, .04, 3), .03, .01, mat="graphite", back=False).at(0, -.3, .72)
    reels = []
    for i, x in enumerate((-.28, 0, .28)):
        reels.append(k.cyl(.17, .24, .01, 28, "label").stand("left").at(x - .12, -.235, .72))
        sign = k.chip_qfp(.13, 5, .03, "graphite").stand("front") if i < 2 else (k.quad(.19, .05, "oxblood").ry(45) + k.quad(.19, .05, "oxblood").ry(-45))
        reels.append(sign.at(x, -.408, .72))
    lever = k.cyl(.09, .12, .01, 18, "graphite").stand("left").at(.5, 0, .62) + k.tube([(.62, 0, .62), (.70, -.14, .86), (.72, -.22, 1.10)], .03, 10, "steel", 4) + k.sphere(.1, 20, 12, "orange").at(.72, -.24, 1.16)
    tray = k.slab(k.rect2(.6, .16, .03, 3), .02, .006, mat="black_glass", back=False).at(0, -.3, .33) + k.box(.66, .3, .05, .015, 2, "steel").at(0, -.46, .20)
    spill = k.Geo.join(cpu(.2, None, "steel", 5).rot(*r).at(*p) for r, p in (((10, 0, 20), (-.2, -.5, .23)), ((0, 25, 50), (.06, -.52, .24)), ((40, 0, 10), (.24, -.56, .22)), ((15, 0, 70), (-.02, -.74, .02)), ((0, 0, 30), (.36, -.80, .0)), ((0, 0, -15), (-.36, -.78, 0))))
    return [box, k.Geo.join(reels), lever, tray, spill]
