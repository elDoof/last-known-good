"""REV. 0 card scenes, second half: known issues, working demos and one superb table leg."""
import math
import random

from art.afterimage import glove, monitor
from art.rev0 import bug, bug_legs, crumple, impact, note, spark
from cardkit import card, k


def ellipse(rx, rz, n=36):
    return [(math.cos(math.tau * i / n) * rx, math.sin(math.tau * i / n) * rz) for i in range(n)]


def pencil(length=.9, r=.05):
    """Pencil standing on its point at z=0."""
    wood = k.cyl(.004, r * 2.4, 0, 8, "bone", r2=r) + k.cyl(.002, r * .9, 0, 8, "toner", r2=r * .38)
    return wood + k.cyl(r, length - r * 5, .004, 6, "graphite").at(0, 0, r * 2.4) + k.cyl(r * 1.06, r * 2.2, .006, 14, "paper").at(0, 0, length - r * 2.6)


def owl():
    """Night owl facing -Y, claws at z=0, built out of what was on the bench."""
    trunk = k.lathe([(0, .04), (.30, .06), (.45, .32), (.47, .62), (.40, .92), (.28, 1.10), (0, 1.14)], 32, "graphite").scale(1, .84, 1)
    head = k.box(1.02, .64, .60, .20, 5, "graphite").at(0, -.03, 1.30)
    faces, eyes = [], []
    for s in (-1, 1):
        faces.append(k.slab(ellipse(.265, .265), .05, .015, mat="paper").at(s * .225, -.335, 1.31))
        eyes.append((k.disc(.20, "led_white", 32, .002) + k.disc(.125, "toner", 28, .006) + k.disc(.040, "led_white", 14, .010).at(-.045, 0, .045)).at(s * .225, -.388, 1.31))
        eyes.append(k.torus(.215, .026, 32, 8, "steel").rx(90).at(s * .225, -.390, 1.31))
        faces.append(k.hull([(s * .22, -.10, 1.56), (s * .50, -.10, 1.50), (s * .46, .10, 1.52), (s * .55, -.08, 1.90)], .015, 2, "graphite"))
        faces.append(k.box(.36, .06, .075, .02, 2, "toner").ry(s * 17).at(s * .23, -.41, 1.545))
    beak = k.hull([(-.07, -.36, 1.24), (.07, -.36, 1.24), (0, -.36, 1.05), (0, -.53, 1.14)], .012, 2, "yellowed")
    wing = k.slab(k.round2([(0, .42), (.24, .22), (.20, -.30), (.02, -.44), (-.10, .10)], .04), .07, .02, mat="putty_dark")
    left = wing.rz(58).at(.42, -.12, .66)
    claws = k.Geo.join(*[k.claw(.17, .030, 70, "yellowed").rx(80).rz(a).at(s * .17, -.26, .07) for s in (-1, 1) for a in (-24, 0, 24)])
    return trunk + head + k.Geo.join(*faces, *eyes) + beak + left + claws


@card("nightly_build", back="sun", az=18, el=3, lens=42, fit=.63, light="drama", target=(-.10, 0, 1.52))
def nightly_build():
    """Three in the morning. The builder has not blinked since the second course of bricks."""
    rows = []
    for j, (n, off) in enumerate(((5, 0), (4, .02), (3, -.16))):
        rows += [k.box(.54, .50, .20, .02, 2, "putty" if (i + j) % 3 else "putty_dark").rz((-2, 1.5, 0)[i % 3]).at((i - (n - 1) / 2) * .57 + off, 0, .11 + j * .225) for i in range(n)]
    arm = k.limb([(-.42, -.10, 1.55), (-.86, -.16, 1.36), (-.98, -.22, 1.78)], .052, mat="graphite") + k.gripper(.20, 3, .024, 26, "dark_steel").at(-.98, -.22, 1.82)
    brick = k.box(.54, .30, .20, .02, 2, "putty").rot(y=16, z=12).at(-1.00, -.24, 2.09)
    wires = k.tube([(.34, .16, 2.0), (.70, .20, 2.10), (.74, .10, 1.55), (.52, .05, 1.30)], .024, 8, "paper", 7)
    return [*rows, owl().at(0, 0, .68), arm, brick, wires, note("3:00", "A.M.", w=.46).rot(x=-3, y=-6).at(.0, -.405, 1.20)]


@card("known_issue", back="flat", az=-20, el=5, lens=42, fit=.86, light="drama")
def known_issue():
    """It is on the list. It has read the list."""
    hole = [(-.78, .06), (-.62, -.34), (-.30, -.24), (-.16, -.50), (.14, -.36), (.40, -.52), (.56, -.20), (.82, -.10), (.60, .16), (.70, .44), (.32, .36), (.10, .56), (-.18, .38), (-.50, .52), (-.54, .20)]
    wall = k.slab(k.rect2(2.6, 1.7, .05), .12, .02, [hole], mat="putty") + k.screws(2.36, 1.48, .05, skip=(1,)).at(0, -.12, 0) + k.vents(.36, .40, 6).at(-1.0, -.12, -.40)
    dark = k.box(2.2, .6, 1.4, .01, 1, "toner").at(0, .42, 0)
    eyes = k.eye_lamps(.56, .175, "led_white", tilt=17, slit=.30).at(.04, .06, .13)
    fangs = k.teeth(.78, 7, .20, .05, "paper", .4, 2).at(0, .02, -.30) + k.teeth(.74, 6, .15, .05, "paper", .4, 5).rot(y=180).at(0, .02, -.06)
    cracks = [k.poly([(x, z), (x + dx * .5 + dz * .09, z + dz * .5 - dx * .09), (x + dx, z + dz), (x + dx * .5 - dz * .05, z + dz * .5 + dx * .05)], "toner", .124) for x, z, dx, dz in ((.80, -.10, .36, -.18), (.68, .43, .28, .26), (-.50, .51, -.22, .24), (-.62, -.34, -.10, -.34), (.40, -.51, .14, -.28))]
    planks = k.hazard(2.10, .20, None, ("yellowed", "toner"), .05).ry(-9).at(-.04, -.16, .55) + k.hazard(2.00, .20, None, ("yellowed", "toner"), .05).ry(8).at(.02, -.20, -.52)
    nails = k.Geo.join(*[k.bolt(.045, .03).stand("front").at(x, -.24, z) for x, z in ((-.96, .40), (.86, .69), (-.88, -.65), (.92, -.39))])
    slip = note("FIXED", "IN", "REV 1", w=.50).ry(7).at(.98, -.13, .08)
    return [(wall + dark + eyes + fangs + k.Geo.join(*cracks) + planks + nails + slip).rot(x=-4)]


@card("bug_bounty", back="stripes", az=-20, el=7, lens=42, fit=.98, light="dusk")
def bug_bounty():
    """Wanted, any condition. Payment per fault, and there are a great many faults."""
    poster = k.slab(k.rect2(1.40, 1.74, .01, 1), .02, .003, mat="paper") + k.slab(k.rect2(1.30, 1.64, .01, 1), .004, 0, [k.rect2(1.25, 1.59, .01, 1)], mat="graphite").at(0, -.02, 0)
    words = k.print_text("WANTED", .31, "toner").at(0, -.022, .63) + k.print_text("2 SCRAP EACH", .165, "toner").at(0, -.022, -.70)
    pinned = (bug() + bug_legs((-.22, .12, .46), .60)).at(0, .10, -.30).rz(180).rx(90).scale(.72).at(0, -.05, -.07)
    pin = k.cyl(.022, .34, 0, 10, "steel") + k.sphere(.085, 16, 10, "oxblood").at(0, 0, .36)
    rng, coins = random.Random(4), []
    for x, y, n in ((-.86, -.42, 5), (-.52, -.66, 3), (.62, -.60, 7), (.92, -.36, 4), (.28, -.82, 2)):
        coins += [(k.cyl(.17, .055, .012, 26, "yellowed") + k.cyl(.172, .012, .001, 26, "toner").at(0, 0, .022)).rz(rng.uniform(0, 90)).at(x + rng.uniform(-.02, .02), y + rng.uniform(-.02, .02), j * .058) for j in range(n)]
    loose = (k.cyl(.17, .055, .012, 26, "yellowed") + k.cyl(.172, .012, .001, 26, "toner").at(0, 0, .022)).rot(x=74, y=14).at(-.10, -.76, .15)
    return [(poster + words + pinned + pin.aim((-.2, -1, .35)).at(0, -.38, -.05)).rot(x=-7, y=-4).at(0, 0, .90), *coins, loose]


@card("e_waste", back="rings", az=22, el=14, lens=40, fit=.98, light="daylight")
def e_waste():
    """Donor and patient have been introduced. They are the same machine."""
    side = k.box(1.80, .10, .82, .03, 2, "putty")
    tub = side.at(0, -.52, .41) + side.at(0, .52, .41) + k.box(.10, 1.1, .82, .03, 2, "putty").at(-.86, 0, .41) + k.box(.10, 1.1, .82, .03, 2, "putty").at(.86, 0, .41) + k.box(1.7, 1.0, .4, 0, 1, "graphite").at(0, 0, .22)
    tub = tub + k.quad(1.80, .24, "toner", 0, .30).at(0, -.572, 0) + k.print_text("SPARE ORGANS", .19, "label", lift=.003).at(0, -.572, .30)
    lid = k.box(1.84, .12, 1.00, .04, 3, "putty").at(0, 0, .50).rx(-22).at(0, .60, .82) + k.box(1.60, .02, .80, .02, 2, "putty_dark").at(0, -.07, .48).rx(-22).at(0, .60, .82)
    rng = random.Random(8)
    cubes = [k.box(.22, .22, .22, .03, 2, "paper").rot(rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90)).at(-.68 + (i % 7) * .225, -.32 + (i // 7) * .24, .70 + rng.uniform(-.03, .04)) for i in range(21)]
    heart = k.blob([((-.15, 0, .18), .23), ((.15, 0, .20), .22), ((-.04, -.02, -.04), .25), ((.06, 0, -.22), .15), ((.09, 0, -.36), .07)], .028, "oxblood", 3)
    pipes = k.tube([(-.10, 0, .34), (-.10, 0, .56), (.08, 0, .66), (.30, 0, .56)], .065, 14, "copper", 6) + k.tube([(.16, 0, .36), (.20, .02, .48), (.42, .04, .42)], .050, 12, "copper", 6)
    chip = k.chip_dip(8, .24, .12, .05, "toner", "steel").stand("front").rot(y=-14).at(-.02, -.235, .06)
    fan = k.fan(.66, .12, 7, "graphite", "paper").rot(x=-14, z=20).at(.62, .02, 1.00)
    guts = k.tube([(-.62, -.12, .84), (-.74, -.44, .98), (-.80, -.67, .80), (-.78, -.70, .30), (-.88, -.78, .06), (-.60, -.98, .045), (-.20, -.92, .045)], .042, 12, "teal", 8)
    return [tub, lid, *cubes, (heart + pipes + chip).rot(x=-10, y=8).scale(1.05).at(-.14, -.12, 1.10), fan, guts]


@card("off_by_one_error", back="grid", az=16, el=9, lens=40, fit=.94, light="catalogue")
def off_by_one_error():
    """One goes to one, two goes to two, and five goes outside."""
    step = .42
    block = k.box(2.30, .80, .56, .04, 3, "putty").at(0, 0, .28)
    holes = k.Geo.join(*[k.quad(.22, .20, "toner").face("top").at((i - 2) * step, 0, .561) for i in range(5)])
    below = k.Geo.join(*[k.print_text(str(i), .27, "toner").at((i - 2) * step, -.402, .27) for i in range(5)])
    chip = k.box(2.24, .74, .52, .05, 3, "graphite").at(0, 0, 0) + k.disc(.10, "toner", 20, .002).at(-1.0, -.37, .13)
    above = k.Geo.join(*[k.print_text(str(i + 1), .27, "label").at((i - 2) * step, -.372, -.05) for i in range(5)])
    pins = [k.box(.15, .12, .46, .01, 1, "steel").at((i - 2) * step, 0, -.46) for i in range(4)]
    bent = k.tube([(2 * step, 0, -.22), (2 * step, 0, -.48), (2 * step + .10, -.04, -.62), (2 * step + .30, -.10, -.66)], .065, 10, "steel", 6)
    return [block + holes + below, (chip + above + k.Geo.join(*pins) + bent).ry(4).at(step, 0, 1.17)]


@card("monte_carlo_method", back="burst", az=-10, el=36, lens=40, fit=.92, light="drama")
def monte_carlo_method():
    """Four bounces, four answers. Average them and call it a result."""
    n, r0, r1 = 14, .44, .94
    wheel = k.cyl(1.20, .20, .05, 60, "putty") + k.ringcyl(1.22, 1.00, .27, .03, 60, "graphite") + k.cyl(.44, .10, .02, 40, "graphite").at(0, 0, .20)
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        ring = [(math.cos(t) * r1, math.sin(t) * r1) for t in (a, (a + b) / 2, b)] + [(math.cos(t) * r0, math.sin(t) * r0) for t in (b, (a + b) / 2, a)]
        wheel = wheel + k.poly(ring, "toner" if i % 2 else "led_white", .002).face("top").at(0, 0, .202)
    hub = k.lathe([(.30, .28), (.18, .36), (.08, .42), (.07, .56), (.12, .62), (.08, .70), (0, .73)], 28, "putty") + k.ring(k.cyl(.036, .36, .01, 12, "putty").stand("left").at(.05, 0, .49) + k.sphere(.075, 14, 10, "putty").at(.42, 0, .49), 4, "z", 20)
    stops = ((-1.02, .34, .33), (-.70, -.40, .32), (-.02, -.76, .32), (.66, -.60, .56))
    balls = [k.sphere(r, 24, 14, "paper").at(x, y, z) for (x, y, z), r in zip(stops, (.085, .095, .105, .165))]
    hops = [k.tube([p, tuple((p[i] + q[i]) / 2 + (0, 0, high)[i] for i in range(3)), q], .020, 7, "toner", 8) for p, q, high in zip(stops, stops[1:], (.34, .34, .30))]
    return [(wheel + hub).rz(8), *balls, *hops]


@card("write_without_verify", back="split", az=16, el=14, lens=38, fit=.96, light="catalogue")
def write_without_verify():
    """Twice as fast, both hands, no looking."""
    screen = monitor("led_white", 1.30, 1.05, .85)
    band = k.box(1.36, .92, .27, .03, 2, "toner").at(0, .40, .72) + k.box(.50, .05, .15, .02, 2, "toner").ry(24).at(.88, .28, .62) + k.box(.44, .05, .14, .02, 2, "toner").ry(-14).at(.87, .30, .84)
    tongue = k.tube([(-.24, 0, .06), (-.08, 0, -.05), (.14, 0, -.04), (.27, 0, .07)], .028, 10, "toner", 6) + k.box(.13, .03, .15, .05, 3, "oxblood").at(.15, -.01, -.10)
    head = (screen + band + tongue.at(0, -.04, .42)).rot(x=6, y=-6).at(0, .15, .32)
    sheet = k.box(1.55, .95, .02, .004, 1, "paper").rz(-5).at(0, -.90, .01)
    rng, lines = random.Random(9), []
    for j in range(3):
        pts = [(-.95 + i * .098, -.68 - j * .24 + rng.uniform(-.07, .07), .03) for i in range(19 + j)]
        lines.append(k.tube(pts, .014, 6, "toner", 3))
    out = []
    for s, tip in ((-1, (-.52, -.92, .03)), (1, (.92, -1.16, .02))):
        lean = (s * .20, .10, 1)
        out.append(pencil(.80, .05).aim(lean).at(*tip))
        wrist = (tip[0] + s * .30, tip[1] + .34, .44)
        out.append(k.hand(.34, "grip", "bone", "graphite").rz(-20 * s).aim((-s * .55, -.60, .10)).at(*wrist))
        out.append(k.limb([(s * .62, .35, .72), (s * 1.02, -.10, .82), wrist], .062, mat="graphite"))
    return [head, sheet, *lines, *out]


@card("parity_bit", back="burst", az=-12, el=4, lens=45, fit=.94, light="dusk")
def parity_bit():
    """Something is wrong. That is the whole report."""
    body = k.box(1.06, .66, .92, .08, 4, "putty").at(0, 0, .72) + k.slab(k.rect2(.80, .66, .08, 4), .014, .004, mat="toner").at(0, -.33, .74)
    query = k.text("?", .62, .02, "led_white").at(0, -.345, .74)
    lamp = k.cyl(.27, .10, .02, 30, "graphite").at(0, 0, 1.18) + k.dome(.22, .34, 28, 8, "led_white").at(0, 0, 1.28) + k.ring(k.box(.03, .03, .34, .005, 1, "graphite").at(.225, 0, 1.44), 6)
    rays = impact(.44, .72, (-78, -52, -26, 0, 26, 52, 78), .045).at(0, .05, 1.36)
    legs = k.cyl(.10, .28, .02, 18, "graphite").at(-.26, 0, .02) + k.cyl(.10, .28, .02, 18, "graphite").at(.26, 0, .02) + k.foot(.28, .40, .12).at(-.27, -.04, 0) + k.foot(.28, .40, .12).at(.27, -.04, 0)
    out = [body, query, lamp, rays, legs]
    for s in (-1, 1):
        palm = k.hand(.42, "open", "bone", "graphite")
        palm = palm if s > 0 else palm.mirror()
        out.append(palm.rot(x=22, y=s * 58).at(s * 1.02, -.24, .98))
        out.append(k.limb([(s * .52, 0, .92), (s * .84, -.05, .58), (s * 1.02, -.22, .96)], .075, mat="graphite"))
    return [*out, note("ASK", "LATER", w=.30).ry(8).at(-.40, -.345, .40)]


@card("dumpster_dive", back="flat", az=24, el=7, lens=36, fit=.86, light="dusk", target=(.02, 0, 1.18))
def dumpster_dive():
    """A whole company in there. REV. 0 is looking for the good half of the modem."""
    low, high = k.rect2(1.75, 1.0, .05, 3), k.rect2(2.05, 1.25, .05, 3)
    tub = k.loft([(low, .16), (high, 1.02)], "putty", caps=True) + k.quad(1.9, 1.1, "toner").face("top").at(0, 0, 1.024)
    rim = k.slab(k.rect2(2.16, 1.36, .05, 3), .10, .02, [k.rect2(1.96, 1.16, .04, 3)], mat="graphite").face("top").at(0, 0, 1.0)
    ribs = k.Geo.join(*[k.box(.09, .07, .84, .01, 1, "graphite").rx(8.3).at(x, -.575, .59) for x in (-.62, 0, .62)])
    lid = k.box(2.10, .06, .80, .02, 2, "putty_dark").at(0, 0, .40).rx(-28).at(0, .68, 1.06)
    wheels = k.Geo.join(*[k.wheel(.13, .08).rz(90).at(x, -.38, .13) for x in (-.70, .70)])
    sign = k.label(.52, .34, "NO REFUNDS", bar="graphite", lines=2).rot(x=8.3, y=-5).at(.32, -.602, .60)

    def leg(hip, knee, ankle, toe):
        """Upside-down leg with a striped sock and a boot."""
        d = [ankle[i] - knee[i] for i in range(3)]
        shin = [k.tube([tuple(knee[i] + d[i] * t / 7 for i in range(3)), tuple(knee[i] + d[i] * (t + 1) / 7 for i in range(3))], .125, 20, "paper" if t % 2 else "toner", 0) for t in range(7)]
        boot = (k.foot(.34, .62, .24, "graphite", "paper").at(0, -.08, 0) + k.cyl(.165, .20, .03, 20, "graphite").at(0, .02, .16)).rx(180).rz(toe)
        return k.tube([hip, knee], .150, 20, "putty", 0) + k.sphere(.155, 20, 12, "putty").at(*knee) + k.Geo.join(*shin) + boot.rot(y=d[0] * 40).at(ankle[0], ankle[1], ankle[2] + .28)
    legs = [leg((-.16, 0, .92), (-.44, -.12, 1.34), (-.36, -.14, 1.92), -70), leg((.18, 0, .92), (.36, -.12, 1.42), (.70, -.10, 1.84), 62)]
    trash = [crumple(.17, 2).at(-.88, -.20, 1.42), crumple(.14, 7).at(1.10, -.25, 1.42), k.floppy(.46, "graphite").rot(x=14, y=-30).at(-1.12, -.1, 1.98), k.keycap("$", .28).rot(x=60, y=30).at(1.26, -.1, 1.96)]
    return [tub, rim, ribs, lid, wheels, sign, *legs, *trash]


@card("wild_pointer", back="rings", az=-14, el=5, lens=42, fit=1.03, light="drama")
def wild_pointer():
    """It points. Whatever it points at is about to be a program."""
    box = k.box(.96, .90, .72, .04, 3, "graphite").at(0, 0, .36) + k.quad(.80, .76, "toner").face("top").at(0, 0, .722) + k.print_text("0x????", .27, "label").at(0, -.452, .36)
    lid = k.box(.96, .05, .88, .02, 2, "graphite").at(0, 0, .44).rx(-38).at(0, .45, .72)
    turns, coil = 7, []
    for i in range(turns * 14 + 1):
        t = i / (turns * 14)
        cx, cz = .10 - .62 * t * t, .70 + 1.02 * t
        a = math.tau * turns * t
        coil.append((cx + math.cos(a) * .21, math.sin(a) * .21, cz + math.cos(a) * .10 * t))
    spring = k.tube(coil, .036, 8, "steel", 0)
    finger = k.capsule(.125, .98, 18, 5, "paper").at(.268, -.02, .52) + k.torus(.128, .014, 24, 6, "graphite").at(.268, -.02, 1.02)
    hand = k.hand(.74, "point", "paper", "graphite") + finger + k.cyl(.32, .20, .03, 22, "graphite").at(0, 0, -.16)
    whoosh = [k.torus(r, .022, 24, 8, "toner", 50).rot(x=90).rot(y=-78).at(-.30, .12, 1.10) for r in (1.10, 1.26)]
    return [box, lid, spring, hand.rot(x=-4, y=-58).at(-.50, -.06, 1.66), *whoosh]


@card("hackathon", back="flat", az=36, el=7, lens=38, fit=.92, light="dusk")
def hackathon():
    """The working demo, seen from slightly the wrong angle."""
    flat = k.slab(k.rect2(1.80, 1.40, .10, 4), .05, .008, mat="paper") + k.slab(k.rect2(1.52, 1.04, .12, 5, 0, .08), .006, 0, [k.rect2(1.44, .96, .10, 5, 0, .08)], mat="toner").at(0, -.05, 0)
    play = k.poly([(-.20, -.18), (.34, .12), (-.20, .42)], "toner").at(.02, -.052, 0) + k.quad(1.16, .035, "toner", 0, -.28).at(0, -.052, 0) + k.disc(.055, "toner", 18).at(-.24, -.054, -.28)
    prop = k.segment((.62, .14, 1.22), (1.02, 1.02, .03), .055, .055, "yellowed", "box") + k.box(.34, .10, .16, .01, 1, "toner").rx(-7).at(.62, .10, 1.22)
    screen = (flat + play).rot(x=-7).at(0, 0, .74) + prop

    def mug(mat):
        ring = k.lathe([(.17, 0), (.19, .02), (.19, .36), (.18, .38), (.155, .38), (.15, .05), (0, .05)], 26, mat) + k.disc(.155, "toner", 24).face("top").at(0, 0, .30)
        return ring + k.tube([(.18, 0, .30), (.31, 0, .28), (.31, 0, .12), (.18, 0, .09)], .028, 8, mat, 5)
    mugs = [mug(m).rz(a).at(x, y, z) for m, a, x, y, z in (("graphite", 150, -.98, -.42, 0), ("putty", 200, -.56, -.56, 0), ("graphite", 240, -.74, -.92, 0), ("putty", 170, -.76, -.62, .385), ("putty", 250, -.28, -.96, 0))]
    pizza = k.box(.98, .98, .10, .01, 1, "putty_dark").at(0, 0, .05) + k.slab([(-.30, .36), (0, -.38), (.30, .36)], .05, .01, mat="yellowed").face("top").at(0, 0, .10) + k.slab(k.rect2(.66, .10, .045), .09, .02, mat="copper").face("top").at(0, .36, .10)
    pizza = pizza + k.Geo.join(*[k.cyl(.065, .02, .005, 16, "oxblood").at(x, y, .15) for x, y in ((-.10, .20), (.11, .14), (-.01, -.06))])
    return [screen, *mugs, pizza.rz(24).at(.62, -.72, 0), note("DEMO", w=.52).ry(-7).at(-.62, -.085, 1.22)]


@card("cascading_failure", back="split", az=17, el=9, lens=45, fit=.95, light="drama")
def cascading_failure():
    """Every safeguard, failing in the order it was installed. The last one is luck."""
    out, turn = [], 58
    d = (math.sin(math.radians(turn)), -math.cos(math.radians(turn)))
    for n, (word, lean, gap) in enumerate((("FUSE", 76, 0), ("UPS", 66, .74), ("BACKUP", 54, 1.48), ("SPARE", 39, 2.22), ("ALARM", 21, 2.96), ("LUCK", 0, 3.72))):
        face = k.quad(.80, .78, "toner", 0, 1.10) + k.print_text(str(n + 1), .48, "led_white", lift=.003).at(0, 0, 1.23) + k.print_text(word, min(.24, 1.02 / len(word)), "led_white", lift=.003).at(0, 0, .85)
        case = k.box(.98, .26, 1.62, .03, 3, "putty").at(0, 0, .81) + (face + k.slots(.66, .24, 8).at(0, 0, .36)).at(0, -.131, 0)
        out.append(case.rot(x=lean, about=(0, -.13, 0)).rz(turn).at(d[0] * gap, d[1] * gap, 0))
    return out


@card("genetic_algorithm", back="stripes", az=-12, el=4, lens=45, fit=1.03, light="catalogue")
def genetic_algorithm():
    """Generation one was a stick. Generation ten thousand is a masterpiece, and still a table leg."""
    stick = k.hull([(-.07, -.06, 0), (.08, -.05, 0), (.05, .07, 0), (-.06, .06, 0), (-.01, -.05, .74), (.12, -.04, .72), (.10, .06, .75), (-.02, .05, .70)], .012, 2, "paper") + k.box(.17, .15, .12, .02, 2, "graphite").ry(6).at(.055, 0, .76)
    peg = k.cyl(.10, .92, .02, 18, "paper", r2=.14) + k.box(.32, .32, .12, .02, 2, "graphite").at(0, 0, .97)
    turned = k.lathe([(.08, 0), (.10, .10), (.07, .16), (.15, .46), (.10, .78), (.17, .86), (.12, .94), (.17, 1.02), (.17, 1.14), (0, 1.14)], 28, "paper") + k.box(.40, .40, .14, .02, 2, "graphite").at(0, 0, 1.20)
    ornate = k.lathe([(.05, 0), (.13, .06), (.13, .14), (.07, .20), (.12, .30), (.20, .56), (.17, .76), (.09, .90), (.20, .98), (.20, 1.05), (.10, 1.12), (.15, 1.22), (.21, 1.34), (.21, 1.42), (0, 1.42)], 30, "paper") + k.box(.50, .50, .16, .03, 2, "graphite").at(0, 0, 1.49)
    curve = [(0, -.34, .16), (0, -.16, .34), (0, .02, .64), (0, .02, 1.00), (0, -.14, 1.34), (0, -.06, 1.62)]
    superb = k.tube(curve, .17, 24, "paper", 8, size=lambda t: .62 + 1.0 * max(0, t - .42) ** 1.1 * 1.7) + k.sphere(.19, 24, 14, "paper").at(0, -.40, .19)
    superb = superb + k.Geo.join(*[k.claw(.30, .050, 88, "graphite").rx(-20).rz(a).at(math.sin(math.radians(a)) * .10, -.34 - .04, .30) for a in (-62, 0, 62)]) + k.box(.66, .60, .20, .03, 2, "graphite").at(0, -.02, 1.76)
    fluting = [k.tube([(x, y - .20, z) for x, y, z in ((s * .06, -.02, 1.52), (s * .09, -.10, 1.32), (s * .05, .0, 1.06))], .016, 7, "graphite", 6) for s in (-1, 1)]
    plinth = k.box(.98, 1.0, .20, .03, 2, "putty").at(0, -.08, .10) + k.print_text("10,000", .17, "graphite").at(0, -.582, .10)
    shine = [spark(r, 4, 3, "led_white", .012).at(x, -.50, z) for x, z, r in ((.98, 1.98, .17), (1.98, 1.62, .15), (1.92, .74, .11))]
    row = [stick.at(-1.60, 0, 0), peg.at(-1.12, 0, 0), turned.at(-.54, 0, 0), ornate.at(.20, 0, 0)]
    return [*row, (superb + k.Geo.join(*fluting)).scale(1.12).rz(-68).at(1.52, 0, .20), plinth.at(1.45, 0, 0), *shine]


@card("fatal_exception", back="burst", az=10, el=12, lens=28, fit=.88, light="drama", target=(0, -.3, .95))
def fatal_exception():
    """The any key, found at last, on its way out."""
    s, h = 1.15, .62
    crack = [(-.30, .30), (-.10, .12), (-.17, .02), (.04, -.06), (-.02, -.16), (.20, -.34), (.05, -.12), (.12, -.04), (-.06, .05), (.0, .14)]
    hero = k.keycap(None, s, 1.35, h=h) + k.print_text("ANY", .44, "toner").face("top").at(0, s * .09, h + .003)
    hero = hero + k.poly([(x * 1.1, z * .42) for x, z in crack], "toner", .005).ry(64).face("top").at(.34, -s * .16, h)
    hero = hero.rot(x=58, y=-13).at(.02, -.75, .92)
    rng, out = random.Random(12), [hero]
    board = k.box(3.0, 1.15, .16, .03, 2, "graphite").at(0, .55, .10) + k.keyboard_rows(("QWERTYUI", "ASDFGHJK"), .32, .25, 3, tuple((r, c) for r in (0, 1) for c in (2, 3, 4, 5)), "keycap").at(0, .62, .16)
    out.append(board.rx(5))
    for n, char in enumerate("ZX7KCM0B4V"):
        a = math.tau * n / 10 + .3
        r = rng.uniform(1.12, 1.55)
        size = rng.uniform(.26, .42)
        out.append(k.keycap(char, size, mat="keycap" if n % 3 else "graphite", ink="graphite" if n % 3 else "label").rot(rng.uniform(20, 110), rng.uniform(-60, 60), rng.uniform(-40, 40)).at(math.cos(a) * r * 1.15, -.35 - rng.uniform(0, .5), 1.0 + math.sin(a) * r * .78))
    out.append(impact(.98, 1.75, (-150, -118, -76, -40, -12, 22, 48, 82, 116, 152), .06).at(0, -.05, .95))
    return out
