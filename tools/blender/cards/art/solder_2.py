"""SOLDER card scenes, second half: the heavy machinery."""
import math
import random

from art.mildew import eyes, shards
from art.solder import arm, crop, monitor, star
from cardkit import card, k


def tubes(*runs, r=.04, mat="graphite", sub=0):
    """Several straight or smoothed tubes at once."""
    return k.Geo.join(*[k.tube(list(p), r, 10, mat, sub) for p in runs])


@card("uninterruptible_supply", back="burst", az=-20, el=9, fit=1.02, lens=40, light="drama")
def uninterruptible_supply():
    """Unplugged for decades. The lamp has not been told."""
    unit = k.box(.74, .9, .86, .06, 3, "graphite").at(.32, .3, .47) + k.vents(.5, .16, 4, "graphite").at(.32, -.15, .2)
    panel = (k.box(.56, .02, .3, .02, mat="putty").at(.32, -.155, .64)
            + k.Geo.join(*[k.box(.07, .02, .16, .008, 1, "graphite").at(.15 + n * .1, -.17, .65) for n in range(3)]) + k.led(.03, "led_white").at(.52, -.165, .7)
            + k.button(.08, .05, .02, "orange").at(.52, -.165, .59))
    lamp = (k.cyl(.16, .1, .02, 28, "putty").at(.32, .2, .9)
            + k.lathe([(.1, 0), (.115, .04), (.1, .05), (.115, .09), (.1, .1), (.115, .14), (.09, .17)], 24, "brass").at(.32, .2, .98))
    bulb = k.lathe([(.08, 0), (.1, .06), (.2, .22), (.24, .36), (.21, .5), (.12, .59), (0, .62)], 30, "led_white").at(.32, .2, 1.13)
    rays = k.Geo.join(*[k.box(.035, .02, .2 if n % 2 else .13, .006, 1, "led_white").at(0, 0, .5 if n % 2 else .46).ry(a) for n,
            a in enumerate(range(-120, 121, 30))]).at(.32, .2, 1.48)
    plug = (k.hull([(x * .22, y * .15, z) for x in (-1, 1) for y in (-1, 1) for z in (0, .3)] + [(x * .09, y * .08, .5) for x in (-1, 1) for y in (-1, 1)], .035, 3,
                "bone")
            + k.cyl(.06, .16, .02, 16, "graphite").at(0, 0, .48))
    prongs = (k.box(.05, .02, .24, .006, 1, "brass").at(-.1, .03, -.12) + k.box(.05, .02, .24, .006, 1, "brass").at(.1, .03, -.12)
            + k.cyl(.026, .24, .005, 12, "brass").at(0, -.06, -.24))
    lead = k.tube([(-.42, -.52, .22), (-.1, -.26, .1), (.1, -.5, .05), (-.4, -.95, .05), (-.75, -.4, .05), (-.55, .2, .06), (-.1, .5, .1)], .05, 12, "graphite", 7)
    return [unit + panel, lamp + bulb, rays, (plug + prongs).aim((.62, .5, -.1)).at(-.86, -.86, .24), lead]


@card("interrupt_request", back="rings", az=16, el=9, fit=.95, light="drama")
def interrupt_request():
    """Sixteen lines, one bell, no patience."""
    bell = k.cyl(.66, .1, .03, 44, "graphite") + k.dome(.58, .46, 44, 12, "steel").at(0, 0, .11) + k.cyl(.09, .1, .02, 20, "brass").at(0, 0, .55)
    palm = k.hand(.62, "open", "brass", "graphite", 4).rot(x=84).rot(z=24).at(-.1, .22, .76)
    reach_in = arm([(-.1, .28, .78), (-.34, .62, 1.06), (-1.0, .7, 1.42)], .1)
    waves = k.Geo.join(*[k.torus(r, .018, 20, 8, "graphite", 46).rz(-23 if s > 0 else 157).rx(90).rz(16).at(0, 0, .42) for r in (.78, .92) for s in (-1, 1)])
    ticket = k.box(.4, .02, .3, .02, mat="paper").rot(x=-70, z=-14).at(.62, -.62, .04) + k.text("IRQ 9", .1, .006, "graphite").rot(x=-70, z=-14).at(.618, -.632, .06)
    return [bell, palm, reach_in, waves, ticket, star(.3, 10, .5, 6).rz(16).at(0, .3, .8)]


@card("line_printer", back="stripes", az=27, el=20, light="drama", target=(.02, -.42, .5), dist=2.75, lens=36)
def line_printer():
    """Six hundred lines a minute, and it has dressed for it."""
    body = (k.box(1.7, .8, .5, .06, 3, "putty").at(0, .1, .27) + k.box(1.62, .4, .14, .04, mat="putty_dark").at(0, .26, .56)
            + k.box(1.5, .1, .05, .01, mat="black_glass").at(0, -.06, .53))
    front = k.slots(.2, .16, 5).at(-.72, -.302, .26) + k.button(.12, .08, .03, "orange").at(.74, -.302, .32) + k.led(.026, "led_white").at(.74, -.302, .2)
    path = [(0, -.06, .53), (0, -.16, .7), (0, -.4, .77), (0, -.68, .64), (0, -.86, .36), (0, -1.06, .12), (0, -1.45, .03), (0, -2.2, .02)]
    sheet = k.paper_strip(path, 1.22, "paper", rows=3, up=(0, 1, .5), sub=7, seed=5)
    cup = k.cyl(.17, .1, .035, 28, "orange") + k.cyl(.15, .06, .02, 28, "graphite").at(0, 0, -.06)
    muffs = k.torus(.33, .036, 30, 10, "graphite", 180).rx(90) + cup.ry(90).at(.29, 0, -.06) + cup.ry(-90).at(-.29, 0, -.06)
    return [body + front, sheet, muffs.scale(1.25).rot(z=-10).at(.0, .3, .92)]


@card("killall", back="burst", az=12, el=9, fit=.93, light="drama")
def killall():
    """The manual page recommends care. The fire axe was closer."""
    block = k.box(1.5, .72, .34, .03, mat="card_stock").at(0, .1, .17) + k.Geo.join(*[k.box(1.5, .006, .012, .001, 1, "graphite").at(0, -.262, z) for z in (.1, .22)])
    edge = k.round2([(-.4, -.04), (-.18, .0), (.02, -.04), (.4, -.04), (.23, .3), (.18, .56), (-.16, .56), (-.22, .3)], .02)
    head = (k.slab(edge, .12, .02, mat="graphite") + k.slab([(-.41, -.05), (.41, -.05), (.32, .12), (-.32, .12)], .13, .01, mat="steel").at(0, .005, 0)
            + k.hull([(-.12, -.1, .54), (.12, -.1, .54), (-.12, -.02, .54), (.12, -.02, .54), (0, -.06, .86)], .01, 2, "graphite"))
    shaft = k.tube([(-.24, -.06, .42), (.5, -.06, .46), (1.1, -.06, .55), (1.6, -.06, .68)], .06, 14, "bone", 6)
    axe = (head + shaft).scale(1.2).rot(y=-24).rot(z=16).at(-.06, -.3, .35)
    rng, wires = random.Random(4), []
    for n, m in enumerate(("graphite", "bone", "teal", "yellowed", "graphite")):
        y = -.16 + n * .13
        for s in (-1, 1):
            up = rng.uniform(.16, .5)
            tip = (s * rng.uniform(.5, .66), y - .04, .46 + up)
            wires.append(k.tube([(s * 1.4, y * 1.3, .4), (s * 1.05, y, .39), (s * .74, y, .42 + up * .2), tip], .055, 12, m, 6))
            wires.append(k.Geo.join(*[k.tube([tip, (tip[0] - s * .05 + d * .035, tip[1], tip[2] + .11)], .012, 6, "copper", 0) for d in (-1, 0, 1)]))
    return [block, axe, *wires, star(.62, 12, .5, 2).rz(12).at(-.04, .62, .52), shards(5, (0, -.4, .3), (.7, .1, .2), .045, "card_stock", 3)]


@card("exit_handler", back="flat", az=12, el=3, fit=.96, light="drama")
def exit_handler():
    """One last thing to say, on a spring."""
    door_hole = k.box(.84, .4, 1.3, .01, mat="black_glass").at(.6, 0, .65)
    wall = k.cut(k.box(1.3, .1, 1.95, .02, mat="putty").at(.62, 0, .975), door_hole) + k.box(.86, .02, 1.3, .004, mat="black_glass").at(.6, .3, .65)
    sign = k.box(.86, .14, .34, .03, mat="graphite").at(.6, -.11, 1.6) + k.text("EXIT", .26, .012, "led_white").at(.6, -.182, 1.6)
    leaf = (k.box(.8, .05, 1.26, .015, mat="putty_dark").at(.4, 0, .65) + k.knob(.045, .06, "brass").at(.7, -.03, .62)).rz(-62).at(1.02, -.06, 0)
    path = (-.82, -.56, .1)
    coil = k.spring(.18, .9, 6, .034, "steel", 14).aim(path).at(.62, .1, .6)
    fist = (k.hand(.72, "fist", "bone", "graphite", 4).at(0, 0, .02) + k.cyl(.25, .16, .04, 28, "graphite").at(0, 0, -.12)
            + k.torus(.25, .025, 28, 8, "steel").at(0, 0, -.1))
    chip = k.chip_dip(12, .5, .24, .1).rot(x=-52, y=30, z=16).at(-1.0, -1.0, 1.46)
    return [wall, sign, leaf, coil, fist.aim(path, 24).at(-.08, -.38, .69), chip, star(.36, 10, .45, 8).rz(12).at(-.92, -.7, 1.14)]


@card("hot_spare", back="grid", az=-16, el=2, fit=.96, light="daylight")
def hot_spare():
    """Spun up behind glass, hoping for bad news about a colleague."""
    window = k.box(1.0, .5, .98, .01, mat="bone").at(0, -.1, .72)
    frame = k.cut(k.box(1.36, .3, 1.6, .05, 3, "oxblood").at(0, 0, .8), window) + k.box(1.04, .02, 1.02, .003, mat="bone").at(0, .1, .72)
    words = k.text("IN CASE OF FAILURE", .1, .008, "paper").at(0, -.151, 1.36) + k.text("BREAK GLASS", .11, .008, "paper").at(0, -.151, .12)
    drive = (k.drive_case(.6, .84, .12, "steel") + k.box(.52, .76, .02, .004, mat="graphite").at(0, 0, .04) + k.platter(.25, 1, mat="bone").at(0, .12, .06)
            + k.actuator(.24, 1, .03, "brass").scale(1.15).rz(152).at(.19, -.26, .12))
    drive = drive.rx(90).ry(6).at(0, .08, .72)
    glare = k.Geo.join(*[k.slab([(0, 0), (w, 0), (w + .24, .5), (.24, .5)], .006, 0, mat="led_white").at(x, -.14, .68) for x, w in ((-.48, .06), (-.37, .02))])
    mallet = (k.cyl(.1, .3, .025, 22, "steel").ry(90).at(-.15, 0, .52) + k.cyl(.036, .54, .01, 12, "graphite")).rot(y=-22).at(.98, -.16, .46)
    chain = k.Geo.join(*[k.torus(.034, .011, 14, 6, "steel").rx(90 * (n % 2)).ry(90).at(.02 * math.sin(n), 0, -n * .058) for n in range(9)]).at(.76, -.18, 1.12)
    return [frame + words, drive, glare, mallet + chain + k.tube([(.76, -.18, .64), (.86, -.18, .5), (.98, -.16, .46)], .013, 6, "steel", 5)]


@card("bench_supply", back="rings", az=20, el=6, fit=.97, lens=40, light="drama")
def bench_supply():
    """The current limit knob is decorative. It has just left."""
    case = (k.box(1.5, .75, .92, .05, 3, "putty").at(0, .1, .53) + k.box(1.36, .02, .78, .02, mat="graphite").at(0, -.28, .53)
            + k.handle(.6, .14, .03, "dark_steel").face("top").at(0, .1, .99) + k.pad(.08, .08).at(-.6, -.15, 0) + k.pad(.08, .08).at(.6, -.15, 0))
    dials = k.gauge(.22, title="V", needle=1.0).at(-.42, -.29, .66) + k.gauge(.22, title="A", needle=.97).at(.06, -.29, .66)
    digits = k.sevenseg("999", .17, "led_white").at(.47, -.29, .7)
    knobs = (k.knob(.075, .07, "bone", "graphite").at(-.52, -.29, .28) + k.knob(.075, .07, "bone", "graphite").at(-.28, -.29, .28)
            + k.cyl(.045, .05, .01, 16, "steel").stand("front").at(.0, -.29, .28))
    way = (-.1, -1, .52)
    runaway = k.spring(.05, .5, 9, .012, "steel", 8).aim(way).at(0, -.32, .3) + k.knob(.15, .13, "bone", "graphite").rot(x=-26, y=20).at(-.05, -.78, .56)
    posts = k.Geo.join(*[k.cyl(.045, .09, .012, 14, m).stand("front").at(x, -.29, .26) for x, m in ((.36, "oxblood"), (.58, "bone"))])
    leads = (k.tube([(.36, -.36, .26), (.4, -.62, .2), (.62, -.75, .05), (.86, -.7, .06), (1.02, -.6, .22)], .035, 10, "oxblood", 6)
            + k.tube([(.58, -.36, .26), (.66, -.5, .16), (.95, -.42, .05), (1.25, -.36, .1), (1.36, -.4, .24)], .035, 10, "bone", 6))
    clamps = k.clamp(.34, "orange").rot(y=6).at(1.02, -.6, .2) + k.clamp(.34, "graphite").rot(y=-4).at(1.36, -.4, .22)
    rod = k.tube([(.9, -.62, .54), (1.2, -.5, .5), (1.48, -.38, .54)], .035, 10, "led_white", 5)
    return [case, dials + digits, knobs + posts, runaway, leads + clamps, rod, star(.3, 10, .45, 4).rz(20).at(1.2, -.3, .52)]


@card("forklift_upgrade", back="burst", az=10, el=4, fit=.99, light="drama")
def forklift_upgrade():
    """The migration plan, mid-migration."""
    body = (k.box(.9, .58, .3, .05, 3, "putty").at(.42, 0, .38)
            + k.hull([(.55, y, z) for y in (-.3, .3) for z in (.3, .8)] + [(1.0, y, z) for y in (-.26, .26) for z in (.34, .7)], .06, 3, "putty"))
    trim = (k.hazard(.5, .09).at(.3, -.292, .4) + k.vents(.24, .16, 4).at(.76, -.302, .55) + k.box(.26, .4, .07, .03, mat="graphite").at(.42, 0, .62)
            + k.box(.07, .4, .34, .03, mat="graphite").ry(10).at(.6, 0, .82))
    cage = (tubes(((.02, -.24, .5), (.12, -.24, 1.36)), ((.02, .24, .5), (.12, .24, 1.36)), ((.86, -.24, .7), (.74, -.24, 1.36)), ((.86, .24, .7), (.74, .24, 1.36)),
                r=.032)
            + k.Geo.join(*[k.box(.05, .58, .035, .01, 1, "graphite").at(.12 + n * .125, 0, 1.38) for n in range(6)])
            + tubes(((.1, -.26, 1.38), (.78, -.26, 1.38)), ((.1, .26, 1.38), (.78, .26, 1.38)), r=.028))
    wheel_ = k.torus(.11, .02, 20, 8, "graphite").rot(y=50).at(.2, 0, .84) + tubes(((.06, 0, .5), (.2, 0, .84)), r=.02)
    mast = (k.Geo.join(*[k.box(.09, .07, 1.75, .01, mat="graphite").at(-.13, y, .95) for y in (-.2, .2)]) + k.box(.05, .5, .08, .01, mat="graphite").at(-.13, 0, 1.78)
            + k.box(.05, .46, .4, .01, mat="steel").at(-.2, 0, .92) + k.Geo.join(*[k.box(.95, .1, .05, .012, mat="steel").at(-.68, y, .74) for y in (-.18, .18)]))
    tyres = k.Geo.join(*[k.wheel(r, .16).rz(90).at(x, y, r) for x, r in ((0, .24), (.82, .2)) for y in (-.26, .26)])
    truck = (body + trim + cage + wheel_ + mast + tyres).ry(-8)
    rack = (k.box(.88, .74, 1.12, .03, mat="putty").at(0, 0, .56) + k.tape_reel(.2, .05, .7, "bone", "graphite").at(-.2, -.375, .82)
            + k.tape_reel(.2, .05, .4, "bone", "graphite").at(.22, -.375, .82) + k.slab(k.rect2(.78, .2, .02), .015, .004, mat="graphite").at(0, -.372, .46)
            + k.Geo.join(*[k.led(.018, "led_white").at(-.3 + n * .1, -.388, .46) for n in range(7) if n != 4]) + k.vents(.7, .2, 5).at(0, -.372, .2))
    load = rack.ry(-15).at(-.74, 0, .66)
    dust = shards(6, (.8, -.1, .12), (.25, .3, .08), .04, "card_stock", 2)
    return [truck, load, dust, k.cable((-1.0, -.3, .9), (-1.35, -.5, .05), .03, .1, a_dir=(-.3, -.1, -.1), b_dir=(.1, 0, .3))]


@card("raised_floor", back="flat", az=12, el=32, light="drama", **crop(.03, .78, .96, 50))
def raised_floor():
    """Lift a tile. The sandwich from 1994 lifts its own lid and looks back."""
    p, top = .8, .5
    tile = k.box(p - .025, p - .025, .07, .012, 2, "putty") + k.screws(p * .84, p * .84, .022).face("top").at(0, 0, .035)
    deck = k.Geo.join(*[tile.at(c * p, r * p, top) for c in range(-2, 3) for r in range(-2, 2) if (c, r) != (0, 0)])
    pit = (k.box(4.2, 3.6, .05, .01, mat="graphite").at(0, -.4, -.03) + k.box(p, .03, .44, .005, mat="graphite").at(0, p * .5, .24)
            + k.Geo.join(*[k.box(.03, p, .44, .005, 1, "graphite").at(s * p * .5, 0, .24) for s in (-1, 1)]))
    ribs = k.Geo.join(*[k.box(.04, p - .14, .04, .008, 1, "steel").at(x, 0, -.075) for x in (-.25, 0, .25)])
    under = k.box(p - .09, p - .09, .03, .01, mat="graphite").at(0, 0, -.045) + ribs + k.box(p - .14, .04, .04, .008, mat="steel").at(0, 0, -.075)
    lid = (tile + under).rot(x=-98).at(0, .47, .94)
    lifter = k.hand(.36, "grip", "bone", "graphite", 4).ry(-90).at(.66, .6, 1.08) + arm([(.68, .6, 1.08), (1.0, .66, 1.2), (1.7, .7, .95)], .075)
    wedge = k.round2([(-.3, 0), (.3, 0), (0, .32)], .03)

    def layer(d, z, mat, grow=1.0):
        return k.slab([(x * grow, y * grow - .015 * (grow > 1)) for x, y in wedge], d, .014, mat=mat).face("top").at(0, 0, z)

    filling = k.lumpy(layer(.07, .1, "pcb_green", 1.12).subdivide(2), .035, 13, 2) + k.blob([((x, .1, .23), .1) for x in (-.11, 0, .11)], .025, "pcb_green")
    bread = layer(.1, 0, "bone") + layer(.1, 0, "bone").at(0, -.32, 0).rot(x=-27).at(0, .32, .2)
    lunch = (bread + filling + eyes(.17, .055).at(0, -.02, .245)).rot(z=-7).at(0, -.1, .36)
    bed = k.Geo.join(*[k.tube([(-.38, y, .26), (0, y - .03, .31), (.38, y, .26)], .045, 10, m, 5) for y, m in ((-.16, "teal"), (.02, "bone"), (.16, "teal"))])
    loose = (k.tube([(-.36, .1, .2), (-.35, -.08, .5), (-.5, -.3, .61), (-.78, -.52, .58), (-1.4, -.5, .58)], .045, 12, "teal", 6)
            + k.tube([(.35, .24, .2), (.36, .08, .52), (.55, -.04, .61), (.85, .1, .58), (1.4, -.05, .58)], .045, 12, "graphite", 6))
    driver = (k.cyl(.024, .4, .004, 10, "graphite").at(0, 0, .22) + k.cyl(.07, .3, .03, 14, "orange")).rot(y=90).rot(z=204).at(.74, -.44, .61)
    return [deck + pit, lid, lifter, lunch, bed + loose, driver]


@card("pick_and_place", back="grid", az=-24, el=11, light="drama", **crop(.02, .74, 1.06, 46))
def pick_and_place():
    """Nine thousand parts an hour. This one is for nobody."""
    board = k.pcb(2.5, 1.5, .05, "teal", traces=14, seed=9).face("top").at(0, .05, .05)
    placed = (k.Geo.join(*[k.chip_qfp(.36, 7, .06).at(x, y, .05) for x, y in ((-.78, .36), (-.8, -.34), (.02, .52), (.8, .42))])
            + k.Geo.join(*[k.capacitor(.07, .2, "graphite").at(.62 + .19 * n, -.2, .05) for n in range(3)]))
    pads = k.Geo.join(*[k.box(.07, .03, .012, 0, 1, "gold_pin").at(s * .27, n * .06, 0) for s in (-1, 1) for n in range(-3, 4)] + [k.box(.03, .07, .012, 0, 1,
            "gold_pin").at(n * .06, s * .27, 0) for s in (-1, 1) for n in range(-3, 4)]).at(-.05, -.28, .058)
    head = (k.box(.7, .55, .5, .05, 3, "putty").at(0, 0, 1.36) + k.cyl(.24, .26, .02, 30, "graphite").at(0, 0, .87)
            + k.cyl(.06, .22, .012, 24, "steel", r2=.15).at(0, 0, .65) + k.lathe([(.15, 0), (.16, .025), (.07, .08), (.08, .11), (.05, .14)], 24, "rubber").at(0, 0, .52))
    ring = (k.torus(.245, .03, 36, 8, "led_white").at(0, 0, .88) + k.label(.34, .18, "HEAD 4", bar="orange", lines=1).at(-.1, -.277, 1.4)
            + k.led(.03, "led_white").at(.23, -.277, 1.4))
    held = k.chip_qfp(.5, 7, .1).rot(x=-7, z=9).at(0, 0, .4)
    gantry = (k.box(3.4, .22, .3, .03, mat="putty_dark").at(0, .36, 1.36) + k.box(3.4, .03, .05, .005, mat="graphite").at(0, .24, 1.44)
            + k.box(3.4, .03, .05, .005, mat="graphite").at(0, .24, 1.28))
    return [board, placed + pads, (head + ring + held).at(-.05, -.28, 0), gantry]


@card("ship_of_theseus", back="sun", az=-14, el=5, fit=.93, light="drama")
def ship_of_theseus():
    """Every plank has been replaced. It still boots."""
    deck = [(-1.15, 0, .84), (-.6, -.27, .66), (-.6, .27, .66), (.5, -.32, .62), (.5, .32, .62), (.98, -.24, .82), (.98, .24, .82)]
    hull = k.hull(deck + [(-.72, -.06, .12), (-.72, .06, .12), (.8, -.1, .1), (.8, .1, .1)], .025, 3, "putty")
    planks = [(k.bay_blank(.5, .13, kind="optical"), -.34, .5), (k.bay_blank(.5, .13, "graphite", "vent"), .2, .5),
            (k.bay_blank(.4, .13, "yellowed", "floppy"), .66, .52), (k.box(.36, .02, .14, .01, mat="teal"), .02, .33), (k.bay_blank(.42, .13, kind="vent"), .46,
            .33), (k.tape_strip(.34, .1, "graphite", 4), -.4, .32)]
    side = k.Geo.join(*[g.rx(24).at(x, -.33 + (.62 - z) * .47, z) for g, x, z in planks])
    guns = k.Geo.join(*[k.jack(.045, "brass").rx(24).at(x, -.25, .4) for x in (-.62, -.14, .3, .74)])
    cabin = k.box(.4, .42, .26, .03, mat="yellowed").at(.72, 0, .9) + k.vents(.26, .12, 3, "yellowed").at(.72, -.212, .92)
    masts = (k.cyl(.035, 1.6, .008, 14, "graphite").at(.12, 0, .6) + k.cyl(.03, 1.1, .008, 14, "graphite").at(-.5, 0, .62)
            + k.tube([(-.95, 0, .8), (-1.5, 0, 1.02)], .028, 10, "graphite", 0) + k.tube([(.12, 0, .98), (.95, 0, 1.12)], .025, 10, "graphite", 0))
    main = k.pcb(.9, 1.0, .02, "teal", traces=5, seed=3, holes=False, outline=[(0, 0), (.82, .12), (.6, .56), (.04, 1.08)]).at(.15, -.02, 1.02)
    fore = k.sweep(k.rect2(.52, .015, .004), k.curve_pts([(-.52, -.04, 1.62), (-.62, -.04, 1.36), (-.6, -.04, 1.05), (-.5, -.04, .84)], 6), "paper")
    jib = (k.slab([(0, 0), (.42, -.06), (.44, .72)], .015, .004, mat="paper").at(-1.02, -.01, .98)
            + k.Geo.join(*[k.box(.05 + n * .045, .004, .02, 0, 1, "graphite").at(-.62 - n * .025, -.028, 1.42 - n * .08) for n in range(5)]))
    flag = k.floppy(.24, "graphite").rot(y=-6).at(.28, 0, 2.12)
    def sea(y, phase, m):
        return k.ribbon([(-1.75 + n * .29, y, .12 + .09 * math.sin(n * 1.25 + phase)) for n in range(13)], .34, 12, (0, 0, 1), m, "graphite", 5, .012)
    return [hull + side + guns, cabin + masts, main, jib + fore, flag, sea(-.62, 0, "ribbon"), sea(-.3, 1.4, "teal"), sea(.12, 2.6, "ribbon"), sea(.5, .6, "teal")]


@card("big_iron", back="burst", az=-20, el=-9, fit=.98, lens=30, light="drama")
def big_iron():
    """First the room, then the building, then the town."""
    main = k.box(1.3, .8, 2.7, .05, 3, "putty").at(0, .3, 1.35) + k.box(1.42, .92, .16, .04, mat="graphite").at(0, .3, 2.72)
    eyes_ = k.tape_reel(.29, .06, .75, "bone", "graphite").at(-.32, -.11, 2.2) + k.tape_reel(.29, .06, .45, "bone", "graphite").at(.32, -.11, 2.2)
    rng = random.Random(3)
    lights = (k.slab(k.rect2(1.1, .42, .02), .02, .005, mat="black_glass").at(0, -.1, 1.52)
            + k.Geo.join(*[k.quad(.06, .04, "led_white", -.45 + c * .1, 1.38 + r * .09).at(0, -.122, 0) for c in range(10) for r in range(4) if rng.random() < .55]))
    lower = k.vents(1.0, .46, 9).at(0, -.1, .95) + k.label(.34, .13, "NODE 0", bar="orange", lines=0).at(-.38, -.102, 1.22)
    wings = k.Geo.join(*[k.box(.62, .7, h, .04, 3, "putty_dark").at(x, .34, h / 2) + k.slots(.4, .3, 8).at(x, -.012, h * .72) + k.slots(.4, .3, 8).at(x, -.012,
            h * .4) for x, h in ((-1.02, 1.75), (1.02, 1.45))])
    def house(x, y, s, roof):
        g = (k.box(.2, .18, .17, .008, mat="paper").at(0, 0, .085)
                + k.hull([(-.13, -.12, .17), (.13, -.12, .17), (-.13, .12, .17), (.13, .12, .17), (-.13, 0, .29), (.13, 0, .29)], .006, 1, roof))
        return (g + k.quad(.045, .07, "graphite", -.03, .04).at(0, -.091, 0) + k.quad(.04, .04, "graphite", .05, .09).at(0, -.091, 0) + k.box(.035, .035, .1, .004, 1,
                "graphite").at(.07, .03, .28)).scale(s).at(x, y, 0)
    town = k.Geo.join(*[house(*a) for a in ((-.98, -.62, 1.1, "graphite"), (-.58, -.8, 1.25, "oxblood"), (-.12, -.68, 1.0, "graphite"), (.28, -.86, 1.3, "graphite"),
            (.72, -.7, 1.1, "oxblood"), (1.12, -.6, 1.0, "graphite"), (-1.35, -.4, .9, "oxblood"))])
    steeple = k.box(.12, .12, .36, .006, mat="paper").at(.02, -.92, .18) + k.cyl(.1, .26, .002, 4, "graphite", r2=.004).rz(45).at(.02, -.92, .36)
    trees = k.Geo.join(*[k.lumpy(k.sphere(.09, 12, 8, "teal"), .03, 9, n).at(x, y, .12) for n,
            (x, y) in enumerate(((-.8, -.95), (.52, -1.02), (.94, -.88), (-.32, -.98)))])
    return [main + eyes_, lights + lower, wings, town + steeple + trees]


@card("power_on_self_test", back="rings", az=14, el=5, fit=.98, light="drama")
def power_on_self_test():
    """One short beep means fine. It is taking its own temperature to be sure."""
    face = ["                        ", "         ##  ##         ", "      ###      ###      ", "    ##            ##    ", "                        ",
            "     ###        ###     ", "     ###        ###     ", "     ###        ###     ",
            "                        ", "                        ", "        ##  ##  ##      ", "       #  ##  ##  #     ", "                        ", "                        ", "                        "]
    screen = monitor("post_monitor", face, lambda g: g.rot(x=-4, y=-5).at(0, 0, .92), 1.0, .82, .7)
    base = (k.box(1.2, .85, .3, .04, 3, "putty").at(0, .3, .2) + k.bay_blank(.5, .13, kind="floppy").at(.26, -.128, .22) + k.slots(.3, .12, 8).at(-.38, -.127, .22)
            + k.pad(.07, .06).at(-.45, 0, 0) + k.pad(.07, .06).at(.45, 0, 0))
    glass = (k.capsule(.062, .86, 18, 5, "paper") + k.box(.03, .02, .5, .004, 1, "graphite").at(-.012, -.056, .38)
            + k.Geo.join(*[k.box(.05, .02, .012, 0, 1, "graphite").at(.034, -.054, .2 + n * .07) for n in range(9)]))
    glass = glass.rot(z=-24).rot(x=38, y=52).at(.22, -.1, .22)
    pack = (k.lumpy(k.blob([((0, 0, 0), .24), ((-.2, 0, -.02), .16), ((.2, 0, -.02), .16), ((0, -.12, .02), .18)], .025, "teal"), .05, 6, 3).scale(1, 1, .72).at(-.04,
                .12, 1.46)
            + k.cyl(.12, .09, .03, 24, "bone").rot(x=8).at(-.04, .08, 1.6))
    pipes = (k.tube([(-.52, .1, 1.05), (-.72, -.1, .9), (-.74, -.36, .55), (-.55, -.5, .38), (-.46, -.38, .32)], .035, 10, "graphite", 7)
            + k.tube([(-.52, .25, 1.12), (-.86, 0, 1.02), (-.9, -.3, .6), (-.62, -.5, .36), (-.46, -.38, .32)], .035, 10, "graphite", 7))
    cup = k.cyl(.15, .07, .02, 28, "steel").stand("front").at(-.4, -.15, .27) + k.cyl(.06, .16, .02, 16, "graphite").stand("front").at(-.4, -.2, .27)
    hand = k.hand(.24, "fist", "brass").rot(x=78).at(-.4, -.18, .1)
    return [screen, base, glass, pack, pipes + cup + hand]


@card("swap_partition", back="split", az=-20, el=9, fit=1.04, light="drama")
def swap_partition():
    """It is a wardrobe in the sense that it has a rail."""
    long_ = k.slab([(-.72, 0), (.72, 0), (1.06, .74), (-1.06, .74)], .05, .012, mat="teal")
    ribs = k.Geo.join(*[k.box(.07, .06, .74, .01, 1, "teal").ry(s).at(x, -.03, .37) for x, s in ((-.55, -14), (-.18, -5), (.18, 5), (.55, 14))])
    end = k.box(.05, .8, .84, .01, mat="teal")
    skip = (long_.at(0, -.4, .06) + ribs.at(0, -.44, .06) + long_.at(0, .45, .06) + end.ry(25).at(.89, 0, .44) + end.ry(-25).at(-.89, 0, .44)
            + k.box(1.42, .84, .05, .01, mat="graphite").at(0, 0, .08) + k.box(2.2, .09, .07, .02, mat="graphite").at(0, -.44, .8) + k.hazard(.5, .12).at(0, -.505, .26))
    rail = tubes(((-.84, 0, .5), (-.84, 0, 1.78)), ((.84, 0, .5), (.84, 0, 1.78)), ((-.96, 0, 1.76), (.96, 0, 1.76)), r=.035, mat="steel")
    def hanger(x, turn, load):
        wire = (k.tube([(0, 0, 0), (.05, 0, .05), (.02, 0, .1), (-.03, 0, .07)], .013, 7, "graphite", 5)
                + tubes(((0, 0, 0), (-.27, 0, -.15), (.27, 0, -.15), (0, 0, 0)), r=.016))
        return (wire + load).rz(turn).at(x, 0, 1.7)
    coat = k.slab(k.round2([(-.26, -.15), (-.34, -.62), (-.24, -.64), (-.2, -.4), (-.2, -.8), (.2, -.8), (.2, -.4), (.24, -.64), (.34, -.62), (.26, -.15), (.06, -.05),
            (-.06, -.05)][::-1], .02), .06, .015, mat="bone").at(0, .03, 0)
    module = k.ram_stick(.58, .2, 6)
    clothes = [hanger(-.6, 24, module.at(0, 0, -.38) + module.at(0, .03, -.62)), hanger(-.12, 12, coat), hanger(.34, 28, module.at(0, 0, -.38)),
            hanger(.66, 34, module.at(0, 0, -.38) + module.at(0, .03, -.6))]
    pile = [k.ram_stick(.7, .2, 6).rot(x=-24, y=-22, z=10).at(-.42, -.12, .74), k.ram_stick(.7, .2, 6).rot(x=-30, y=28, z=-14).at(.4, -.16, .72),
            k.box(.5, .4, .34, .02, mat="card_stock").rot(y=14, z=20).at(.02, .1, .72), k.coil(.17, .05, 14).rot(x=60).at(.02, -.24, .82), k.floppy(.3,
            "graphite").rot(x=-30, y=20).at(-.78, -.2, .84)]
    return [skip, rail, *clothes, *pile]
