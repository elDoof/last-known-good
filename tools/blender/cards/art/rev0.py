"""REV. 0 card scenes: things that work, for reasons nobody wrote down."""
import math
import random

from art.afterimage import glove, monitor
from cardkit import card, k


def note(*words, w=.32, mat="paper", ink="toner"):
    """Handwritten sticky note facing -Y, centred, one word per line."""
    rim = k.box(w * 1.10, .006, w * 1.10, .002, 1, "toner").at(0, -.003, 0)  # Drawn border, so it reads on pale plastic.
    g = rim + k.box(w, .012, w, .003, 1, mat).at(0, -.008, 0)
    high = w * .84 / len(words)
    for n, word in enumerate(words):
        g = g + k.print_text(word, min(high * .82, w * 1.30 / len(word)), ink, lift=.0155).at(0, 0, w * .42 - (n + .5) * high)
    return g


def spark(r=.3, points=9, seed=1, mat="led_white", depth=.02):
    """Ragged flash facing -Y, centred."""
    rng, pts = random.Random(seed), []
    for n in range(points * 2):
        a, reach = math.pi * n / points, r * (rng.uniform(.75, 1.15) if n % 2 == 0 else .42)
        pts.append((math.cos(a) * reach, math.sin(a) * reach))
    return k.slab(pts, depth, .002, mat=mat)


def impact(r0, r1, angles, w=.035, mat="toner"):
    """Drawn impact strokes around the origin, facing -Y."""
    return k.Geo.join(*[k.slab([(-w * .15, r0), (w * .15, r0), (w, r1), (-w, r1)], .02, .002, mat=mat).ry(a) for a in angles])


def arrow_sign(word, w=.7, h=.34, turn=0.0):
    """Block arrow with a word on it, pointing right, facing -Y."""
    pts = [(-w / 2, -h * .30), (w * .16, -h * .30), (w * .16, -h / 2), (w / 2, 0), (w * .16, h / 2), (w * .16, h * .30), (-w / 2, h * .30)]
    return k.slab(pts, .03, .006, mat="graphite").ry(turn) + k.print_text(word, h * .50, "label").at(*((-w * .10, -.031, 0) if not turn else (0, -.031, w * .10)))


def die(s=.4, front=1, side=2, top=3):
    """Die with chosen faces towards the front, the viewer's right and the top."""
    q = s * .25
    spots = {1: [(0, 0)], 2: [(-q, q), (q, -q)], 3: [(-q, q), (0, 0), (q, -q)], 4: [(-q, -q), (q, q), (-q, q), (q, -q)],
             5: [(-q, -q), (q, q), (-q, q), (q, -q), (0, 0)], 6: [(-q, -q), (-q, 0), (-q, q), (q, -q), (q, 0), (q, q)]}

    def face(n):
        return k.Geo.join(*[k.disc(s * .095, "toner", 18, .002).at(x, 0, z) for x, z in spots[n]])
    return k.box(s, s, s, s * .13, 3, "paper") + face(front).at(0, -s / 2, 0) + face(side).face("left").at(s / 2, 0, 0) + face(top).face("top").at(0, 0, s / 2)


def bug(eye="led_white"):
    """The original bug: a chip on six bent pins, facing -Y, feet at z=0."""
    body = k.box(.62, 1.0, .30, .05, 3, "graphite", taper=(.90, .92)).at(0, .12, .44) + k.quad(.018, .86, "putty_dark").face("top").at(0, .12, .592)
    body = body + k.disc(.05, "putty_dark", 16).face("top").at(-.17, -.22, .592) + k.print_text("0", .20, "label").face("top").at(.15, .20, .594)
    head = k.box(.44, .30, .26, .05, 3, "graphite").at(0, -.50, .42) + k.eye_lamps(.24, .075, eye, tilt=14, slit=.35).at(0, -.655, .46)
    jaws = k.Geo.join(*[k.claw(.17, .028, 60, "steel").rz(s * -70).aim((s * .15, -1, -.1)).at(s * .11, -.63, .34) for s in (-1, 1)])
    feelers = k.Geo.join(*[k.tube([(s * .10, -.55, .54), (s * .20, -.72, .84), (s * .40, -.98, .90)], .016, 7, "copper", 5) + k.sphere(.034, 12, 8, "copper").at(s * .40, -.98, .90) for s in (-1, 1)])
    return body + head + jaws + feelers


def bug_legs(rows=(-.22, .12, .46), spread=.62):
    out = [k.tube([(s * .28, y, .44), (s * (spread - .10), y + d * .5, .62), (s * spread, y + d, .30), (s * (spread + .10), y + d * 1.3, .02)], .036, 9, "steel", 4)
           for s in (-1, 1) for y, d in zip(rows, (-.16, .02, .22)[-len(rows):])]
    return k.Geo.join(*out)


@card("rev0_strike", back="burst", az=20, el=7, lens=38, fit=.88, light="drama")
def exposed_wiring():
    """A mains lead that never got its enclosure, rearing up to say so."""
    path = [(-1.55, .5, .24), (-1.25, .3, .42), (-1.05, .1, 1.05), (-.55, -.05, 1.42), (-.02, -.18, 1.20)]
    sheath = k.tube(path, .235, 24, "paper", 8) + k.tube([path[-1], (.06, -.20, 1.155)], .262, 24, "putty", 0)
    out = [sheath, *[k.tube([p, q], .240, 24, "graphite", 0) for p, q in (((-1.10, .17, .86), (-1.07, .13, .96)), ((-.75, .0, 1.345), (-.66, -.02, 1.385)))]]
    for mat, end, seed in (("graphite", (.78, -.62, 1.36), 1), ("oxblood", (.92, -.55, .92), 2), ("graphite", (.52, -.78, .50), 3)):
        rng = random.Random(seed)
        start = (.02, -.19, 1.17)
        mid = tuple(start[i] + (end[i] - start[i]) * .5 + (0, 0, .06)[i] for i in range(3))
        out.append(k.tube([start, mid, end], .085, 14, mat, 6))
        d = [end[i] - mid[i] for i in range(3)]
        out += [k.tube([end, tuple(end[i] + d[i] * .45 + rng.uniform(-.07, .07) for i in range(3)), tuple(end[i] + d[i] * .75 + rng.uniform(-.20, .20) for i in range(3))], .015, 6, "copper", 4) for _ in range(9)]
    flash = spark(.36, 9, 4).at(1.12, -.50, .93) + spark(.22, 8, 6).at(.98, -.60, 1.50)
    return [*out, flash, note("ADD", "CASE", "LATER", w=.44).rot(y=-10).at(-.52, -.31, 1.42)]


@card("rev0_block", back="grid", az=-22, el=9, lens=42, fit=.98, light="catalogue")
def electrical_tape():
    """Forty per cent tape. The other sixty is looking out through a gap."""
    core = k.box(.98, .80, 1.02, .05, 3, "putty").at(0, 0, .70)
    bands = [(.36, 5, .20), (.56, -7, .18), (1.10, 6, .19), (1.00, -10, .13)]
    wraps = [k.box(1.03, .85, h, .012, 1, "toner").ry(a).at(0, 0, z) for z, a, h in bands]
    seams = [k.box(1.036, .856, .010, .002, 1, "putty_dark").ry(a).at(0, 0, z + h * .32) for z, a, h in bands]
    eyes = k.slab(k.rect2(.66, .20, .06), .012, .003, mat="graphite").at(0, -.40, .80) + k.eye_lamps(.30, .080, "led_white", tilt=-8, slit=.3).at(0, -.415, .80)
    feet = k.foot(.30, .42, .15).at(-.28, -.05, 0) + k.cyl(.11, .15, .02, 18, "putty_dark").at(.28, 0, .04) + k.cyl(.17, .05, .01, 18, "steel").at(.28, 0, 0)
    loose = k.tube([(.10, .1, 1.18), (.06, .05, 1.42), (.24, -.05, 1.52), (.34, -.12, 1.38)], .022, 8, "teal", 6) + k.capacitor(.07, .20, "oxblood").at(-.24, .05, 1.19)
    roll = k.ringcyl(.33, .20, .21, .02, 40, "toner") + k.ringcyl(.215, .175, .23, .006, 40, "paper").at(0, 0, -.01) + k.ringcyl(.30, .285, .214, .001, 40, "putty_dark")
    strip = k.sweep(k.rect2(.205, .012), [(.46, -.40, .56), (.56, -.54, .56), (.72, -.80, .55), (.83, -.93, .55)], "toner", up=(.7, -.7, 0))
    hand = glove(.40, "grip", cuff=1.0).rz(180).rot(y=-34).at(1.22, -.86, .10)
    return [core, *wraps, *seams, eyes, feet + loose, strip, roll.rot(x=40, y=-8).at(.92, -.74, .40), hand]


@card("rev0_sig1", back="split", az=10, el=5, lens=45, fit=.92, light="drama", target=(-.02, 0, .92))
def jiggle_the_cable():
    """It works at exactly this angle. Nobody move."""
    case = k.box(.62, 1.3, 1.9, .04, 3, "putty").at(-1.16, .25, .95) + k.vents(.40, .36, 5).at(-1.16, -.40, .40) + k.led(.055, "led_white").at(-1.30, -.41, 1.66)
    case = case + k.cyl(.36, .06, .015, 30, "graphite").stand("left").at(-.86, -.05, 1.02) + k.cyl(.26, .05, .01, 30, "steel").stand("left").at(-.82, -.05, 1.02)
    lead = k.plug(.235, .92, "graphite", "gold_pin", 5).stand("left").rot(y=9).at(-.92, -.05, 1.06)
    wire = k.tube([(.02, -.05, .91), (.34, -.05, .84), (.78, -.02, .98), (1.10, .05, .74), (1.35, .1, .30)], .085, 16, "graphite", 8)
    hand = glove(.62, "grip", cuff=1.6).rot(y=14).at(-.36, .20, .50)
    waves = [k.torus(r, .024, 24, 8, "toner", 46).rot(x=90).rot(y=a).at(-.12, -.10, .98) for r, a in ((.72, -28), (.86, -28), (.72, 104), (.86, 104))]
    return [case, lead, wire, hand, *waves, note("DO", "NOT", "MOVE", w=.46).ry(-6).at(-1.16, -.405, 1.18)]


@card("rev0_sig2", back="stripes", az=22, el=17, lens=36, fit=1.05, light="catalogue")
def undocumented_feature():
    """Nobody fixed the bug. Somebody fixed the sign."""
    insect = (bug() + bug_legs((-.22, .12, .46), .74)).scale(1.35).rz(-8)
    board = k.slab(k.rect2(1.42, .80, .04), .05, .012, mat="paper") + k.slab(k.rect2(1.34, .72, .03), .004, 0, [k.rect2(1.29, .67, .02)], mat="graphite").at(0, -.05, 0)
    board = board + k.print_text("BUG", .25, "graphite").at(0, -.054, .17) + k.box(.78, .012, .050, .004, 1, "oxblood").ry(-7).at(0, -.064, .17) + k.print_text("FEATURE", .27, "graphite").at(0, -.054, -.17)
    pole = k.cyl(.040, .62, .01, 12, "yellowed").at(0, .03, -.95) + k.cyl(.12, .05, .01, 18, "steel").at(0, .03, -.80)
    return [insect, (board + pole).rot(x=-4, y=5).at(-.02, .34, 1.46)]


@card("works_on_my_machine", back="rings", az=-24, el=10, lens=42, fit=.95, light="dusk")
def works_on_my_machine():
    """It works here, so here is what we are shipping."""
    side = k.box(1.70, .05, .74, .01, mat="putty")
    crate = side.at(0, -.60, .37) + side.at(0, .60, .37) + k.box(.05, 1.2, .74, .01, mat="putty").at(-.83, 0, .37) + k.box(.05, 1.2, .74, .01, mat="putty").at(.83, 0, .37)
    crate = crate + k.box(1.68, .04, .42, .01, mat="putty").at(0, 0, -.21).rx(-52).at(0, -.62, .74)
    crate = crate + k.box(.04, 1.18, .46, .01, mat="putty").at(0, 0, .23).ry(58).at(.84, 0, .74) + k.box(.04, 1.18, .46, .01, mat="putty").at(0, 0, .23).ry(-66).at(-.84, 0, .74)
    stencil = k.print_text("SHIP IT", .27, "toner").at(.06, -.628, .22) + k.box(.05, .02, .20, .002, 1, "toner").at(-.70, -.625, .22)
    grin = k.disc(.075, "black_glass", 24, .006).at(-.20, 0, .16) + k.disc(.075, "black_glass", 24, .006).at(.20, 0, .16) + k.tube([(-.27, 0, -.06), (-.14, 0, -.19), (.14, 0, -.19), (.27, 0, -.06)], .030, 10, "black_glass", 6)
    tube = monitor("led_white", 1.25, 1.02, .85) + grin.at(0, -.03, .56) + note("OK", w=.26).ry(9).at(.50, -.01, .91)
    rng = random.Random(2)
    foam = [k.capsule(.055, .17, 10, 3, "paper").rot(rng.uniform(0, 180), rng.uniform(0, 90), 0).at(rng.uniform(-.72, .72), rng.uniform(-.52, -.34), .74 + rng.uniform(-.03, .06)) for _ in range(20)]
    foam += [k.capsule(.055, .17, 10, 3, "paper").rot(85, rng.uniform(0, 180), 0).at(x, y, .06) for x, y in ((-.9, -.95), (.45, -1.05), (1.15, -.55))]
    lead = k.tube([(.45, .3, .9), (.98, .25, .98), (1.18, .1, .60), (1.12, -.25, .06), (1.5, -.6, .05)], .042, 10, "graphite", 8)
    return [crate + stencil, tube.rot(x=-4, y=-5).at(-.04, -.24, .55), *foam, lead]


@card("flip_a_bit", back="burst", az=-14, el=6, lens=45, fit=.92, light="drama")
def flip_a_bit():
    """Heads is one, tails is zero, and it is still in the air."""
    def coin(digit, r):
        ridges = k.ring(k.box(.03, .13, .02, .003, 1, "graphite").at(0, 0, r), 36, "y")
        return k.cyl(r, .13, .02, 48, "putty").stand("front").at(0, .065, 0) + ridges + k.ringcyl(r * .90, r * .82, .02, .004, 48, "graphite").stand("front").at(0, -.062, 0) \
            + k.text(digit, r * 1.25, .03, "toner").at(0, -.063, 0)
    hand = glove(.60, "fist", cuff=.9).rot(z=20, y=14).at(-.92, 0, .05)
    thumb = k.box(.20, .22, .46, .07, 3, "bone").rot(y=-10).at(-.62, -.12, .78)
    arcs = [k.tube([(-.72, .12, 1.22), (-.60, .12, 1.72), (-.20, .12, 2.10)], .022, 8, "toner", 6), k.tube([(-.10, .12, .72), (.16, .12, .90), (.34, .12, .98)], .022, 8, "toner", 6)]
    return [hand, thumb, *arcs, coin("0", .40).rot(y=-18, z=56).at(-.24, -.10, 1.30), coin("1", .68).rot(x=-10, y=16, z=-10).at(.72, -.20, 1.48)]


@card("rowhammer", back="burst", az=10, el=20, lens=36, fit=.74, light="drama", target=(.10, -.1, .56))
def rowhammer():
    """Hit the zero in the middle. The zeros on either side reconsider."""
    def bit(digit, h=None):
        s, top = .80, h or .80 * .62
        return k.keycap(None, s, h=h) + k.print_text(digit, s * .56, "toner").face("top").at(0, s * .05, top + .003)
    keys = [bit("0").at(-1.86, .10, 0), bit("1").rot(x=44, y=-20).at(-.98, -.10, .36), bit("0", .13).at(0, 0, 0), bit("1").rot(x=46, y=22).at(.98, -.10, .30), bit("0").at(1.86, .10, 0)]
    base = k.box(5.0, .96, .10, .02, 2, "graphite").at(0, .04, -.06)
    head = k.cyl(.33, .32, .04, 30, "steel") + k.cyl(.23, .34, .02, 28, "graphite").at(0, 0, .30) + k.box(.48, .48, .32, .05, 3, "steel").at(0, 0, .74) + k.cyl(.24, .24, .05, 28, "steel", r2=.14).at(0, 0, .90)
    haft = k.cyl(.10, 1.9, .03, 18, "paper").stand("left").at(.10, 0, .74) + k.cyl(.125, .62, .03, 18, "graphite").stand("left").at(1.05, 0, .74)
    hand = glove(.52, "grip", cuff=1.8).rot(y=180).at(1.36, .20, 1.14)
    hammer = (head + haft + hand).ry(-24).at(0, 0, .16)
    return [base, *keys, hammer, impact(.46, .82, (-70, -52, 52, 70), .06).at(0, -.44, .10)]


def fish(l=.9):
    """What is left of a fish, facing left, centred."""
    spine = k.tube([(-l * .30, 0, 0), (0, 0, .02 * l), (l * .36, 0, 0)], l * .022, 8, "bone", 5)
    ribs = k.Geo.join(*[k.tube([(x * l, 0, 0), (x * l + .05 * l, 0, s * h * l)], l * .018, 7, "bone", 0) for x, h in ((-.18, .17), (-.07, .19), (.04, .16), (.15, .12), (.25, .07)) for s in (-1, 1)])
    head = k.hull([(-l * .56, s * l * .03, 0) for s in (-1, 1)] + [(-l * .28, s * l * .07, z * l) for s in (-1, 1) for z in (-.16, .16)], .01, 2, "bone")
    tail = k.slab([(l * .34, 0), (l * .52, -l * .17), (l * .47, 0), (l * .52, l * .17)], l * .04, .005, mat="bone").at(0, l * .02, 0)
    return spine + ribs + head + tail + k.disc(l * .045, "toner", 18, .004).at(-l * .38, -l * .066, l * .04)


def crumple(r=.2, seed=0, mat="paper"):
    rng = random.Random(seed)
    pts = [(rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(22)]
    return k.hull([tuple(c / math.sqrt(sum(q * q for q in p)) * r * rng.uniform(.82, 1.1) for c in p) for p in pts], r * .03, 1, mat)


def hopper():
    """The machine from both garbage cards: funnel on top, outlet on its left side (viewer's right)."""
    case = k.box(1.15, .95, 1.0, .04, 3, "putty").at(0, 0, .50) + k.screws(1.0, .84, .035, skip=(2,)).at(0, -.476, .50) + k.box(.55, .55, .10, .02, 2, "graphite").at(0, 0, 1.03)
    mouth = k.lathe([(.20, 1.06), (.24, 1.20), (.78, 1.72), (.84, 1.72), (.84, 1.80), (.74, 1.80), (.18, 1.24)], 40, "putty", edge=(3, 4))
    return case + mouth


@card("garbage_in", back="flat", az=-18, el=13, lens=36, fit=.76, light="dusk", target=(.02, 0, 1.50))
def garbage_in():
    """Everything goes in. The machine has asked no questions."""
    machine = hopper() + arrow_sign("IN", .62, .50, 90).at(0, -.48, .65)
    junk = [fish(1.05).rot(x=10, y=-52).at(.10, -.12, 2.02), crumple(.24, 3).at(-.50, -.18, 1.98), crumple(.19, 5).at(.56, -.10, 2.02), crumple(.16, 8).at(-.92, -.1, 2.32),
            k.capacitor(.13, .36, "graphite", bulge=.8).rot(x=20, y=38).at(-.42, .10, 2.22), k.floppy(.52, "graphite", title="TAXES").rot(x=12, y=24).at(.78, .05, 2.32),
            k.keycap("?", .26).rot(x=60, y=-18).at(-.12, -.42, 1.84)]
    return [machine, *junk]


@card("garbage_out", back="stripes", az=22, el=9, lens=40, fit=.96, light="daylight", target=(.66, -.3, .70))
def garbage_out():
    """Same garbage. It has a bow on it now."""
    def drop(l, w, x0=0.0, n=26):
        turns = [math.tau * i / n for i in range(n)]
        return [(x0 + l * (1 - math.cos(t)) / 2, w * math.sin(t) * math.sin(t / 2) ** 1.2) for t in turns]

    cube = k.lumpy(k.box(1.0, .90, .84, .05, 3, "putty").subdivide(2), .040, 5, 3).at(0, 0, .42)
    trash = [fish(.95).rot(x=6, y=154).at(.50, -.26, .46), k.floppy(.44, "graphite").rot(x=3, y=24).at(-.31, -.47, .50), crumple(.13, 4).at(.30, -.44, .22),
             k.capacitor(.10, .30, "graphite", bulge=.8).rot(y=-34).at(-.34, .02, .78)]
    ribbon = k.box(.17, 1.00, .92, .01, 1, "toner").at(0, 0, .43) + k.box(1.10, .17, .92, .01, 1, "toner").at(0, 0, .43)
    loop = k.slab(drop(.56, .27), .17, .01, [drop(.36, .15, .11)], mat="toner").ry(-26)
    tail = k.slab([(0, -.05), (.42, -.09), (.35, 0), (.42, .09), (0, .05)], .05, .006, mat="toner").rot(y=38).at(.02, -.10, 0)
    bow = (loop + loop.mirror() + tail + tail.mirror() + k.sphere(.105, 16, 12, "toner").at(0, -.09, .01)).at(0, 0, .98)
    gift = k.Geo.join(cube, *trash, ribbon, bow).rz(-8).at(1.22, -.66, .02)
    return [hopper() + arrow_sign("OUT", .74, .42).at(-.02, -.48, .60), gift]


@card("vaporware", back="sun", az=-20, el=5, lens=38, fit=.90, light="drama", target=(.12, 0, 1.16))
def vaporware():
    """The box is ready. The box has been ready for nine years."""
    box = k.box(.96, .44, 1.20, .012, 1, "graphite").at(0, 0, .60) + k.quad(.80, .36, "toner").face("top").at(0, 0, 1.203)
    flaps = k.box(.94, .025, .34, .006, 1, "putty").at(0, 0, .17).rx(-42).at(0, .21, 1.20) + k.box(.94, .025, .24, .006, 1, "putty").at(0, 0, .12).rx(118).at(0, -.21, 1.20)
    burst = k.slab([(math.cos(math.pi * n / 14) * (.40 if n % 2 else .33), math.sin(math.pi * n / 14) * (.40 if n % 2 else .33)) for n in range(28)], .014, .003, mat="paper")
    front = burst.at(0, 0, .74) + k.print_text("SOON", .23, "toner", lift=.017).ry(8).at(0, 0, .74) + k.quad(.80, .12, "putty", 0, .18) + k.print_text("VERSION 9", .085, "toner", lift=.002).at(0, 0, .18)
    puffs = [((.02, .02, 1.26), .17), ((.10, .0, 1.44), .20), ((.02, .05, 1.62), .22), ((.30, -.02, 1.62), .24), ((.22, .0, 1.88), .29), ((.58, .02, 1.82), .27), ((-.10, .08, 1.92), .22),
             ((.52, -.06, 2.10), .28), ((.86, .04, 2.02), .25), ((.12, .06, 2.16), .25), ((.82, .0, 2.26), .22), ((1.10, .06, 1.88), .17), ((.36, .02, 2.34), .20)]
    cloud = k.Geo.join(*[k.sphere(r, 30, 18, "paper").at(*p) for p, r in puffs])
    return [(box + flaps + front.at(0, -.222, 0)).at(-.35, 0, 0), cloud.at(-.35, 0, 0)]


@card("release_candidate", back="stripes", az=-28, el=13, lens=34, fit=.74, light="drama", target=(.24, .05, .50))
def release_candidate():
    """Three final versions, thrown one after another. The last one stuck deepest."""
    ground = k.box(4.4, 3.0, .16, .03, 2, "putty").rz(-28).at(.45, .45, -.08)
    out = [ground]
    for words, x, y, turn, lean, s in ((("USE", "THIS"), -.72, -.16, -16, -24, 1.12), (("FINAL", "2"), .36, .04, -40, 26, .98), (("FINAL",), 1.36, .36, -20, -18, .92)):
        disk = k.floppy(s, "graphite", shutter=True)
        high = s * .36 / len(words)
        text_ = [k.quad(s * .73, s * .40, "label", 0, s * .165, s * .038 + .004)] + [k.print_text(w, min(high * .92, s * 1.02 / len(w)), "toner", lift=s * .038 + .006).at(0, 0, s * .36 - high * (n + .52)) for n, w in enumerate(words)]
        out.append((disk + k.Geo.join(*text_)).ry(lean).rz(turn).at(x, y, s * .52))
        rng = random.Random(int(s * 100))
        out += [k.hull([(0, 0, 0), (.16, .02, .02), (.05, .12, .03), (.06, .03, .13)], .004, 1, "putty").rot(rng.uniform(0, 360), rng.uniform(0, 360), 0).at(x + rng.uniform(-.45, .45) * s, y - .18 + rng.uniform(-.12, .05), rng.uniform(.02, .30)) for _ in range(6)]
        crack = [(-.52, .01), (-.24, -.05), (-.05, -.02), (.18, -.07), (.50, -.01), (.20, .04), (.02, .02), (-.22, .03)]
        out.append(k.poly([(a * s, b * s * 1.6) for a, b in crack], "toner", .003).face("top").rz(turn).at(x, y - .02, .0))
    return out


@card("code_review", back="grid", az=-16, el=26, lens=38, fit=.56, light="catalogue", target=(.02, -.35, .42))
def code_review():
    """Approved. Approved. Approved. What was it?"""
    listing = k.paper_strip([(-.25, 1.9, .62), (-.25, 1.45, .12), (-.25, .9, .02), (-.25, 0, .015), (-.25, -.9, .015), (-.25, -1.5, .015)], 1.70, "paper", "graphite", 3, True, sub=6)

    def mark(x, y, turn):
        ring = k.slab(k.rect2(.62, .36, .08, 4), .004, 0, [k.rect2(.54, .28, .05, 4)], mat="toner")
        return (ring + k.print_text("OK", .25, "toner", lift=.004)).face("top").rz(turn).at(x, y, .026)
    marks = [mark(-.66, .42, 12), mark(-.02, .36, -9), mark(-.66, -.20, -7), mark(-.62, -.84, 8)]
    stamp = k.box(.74, .46, .16, .03, 2, "graphite").at(0, 0, .08) + k.box(.68, .40, .05, .01, 1, "oxblood").at(0, 0, -.02)
    stamp = stamp + k.lathe([(.12, .16), (.09, .26), (.07, .42), (.11, .60), (.16, .72), (.13, .84), (0, .88)], 26, "oxblood")
    hand = glove(.60, "grip", cuff=1.6).rot(y=178, z=12).at(.02, .20, 1.04)
    return [listing, *marks, (stamp + hand).rot(x=6, y=20).at(.40, -.62, .34)]


@card("random_seed", back="sun", az=20, el=3, lens=40, fit=.92, light="daylight")
def random_seed():
    """Planted at three o'clock. It is still three o'clock. The harvest varies."""
    pot = k.lathe([(.30, 0), (.42, .50), (.50, .50), (.52, .66), (.45, .66), (.43, .58), (0, .58)], 36, "putty", edge=(1, 2, 3)) + k.cyl(.43, .03, .01, 30, "graphite").at(0, 0, .57)
    stems = [k.tube(p, .035, 9, "pcb_green", 7) for p in ([(0, 0, .58), (-.10, 0, 1.00), (-.42, -.05, 1.35), (-.66, -.10, 1.44)], [(.02, 0, .58), (.10, 0, 1.15), (.06, 0, 1.75)], [(.05, 0, .58), (.25, -.05, .95), (.56, -.10, 1.10), (.76, -.12, 1.10)])]
    leaf = k.loft([(k.rect2(.02, .02, .006), (0, 0, 0)), (k.rect2(.22, .025, .008), (0, -.04, .16)), (k.rect2(.17, .02, .006), (0, -.13, .32)), (k.rect2(.02, .01, .003), (0, -.24, .43))], "pcb_green")
    leaves = [leaf.rz(z).at(x, y, h) for z, x, y, h in ((-64, -.08, 0, .92), (70, .13, 0, 1.24), (10, .02, -.03, .72), (-50, .05, 0, 1.42), (84, .30, -.06, .92))]
    dice = [die(.50, 5, 3, 1).rot(x=8, y=-14, z=-14).at(-.84, -.14, 1.44), die(.58, 6, 2, 4).rot(x=6, y=10, z=16).at(.08, -.02, 2.02), die(.46, 1, 4, 5).rot(x=-6, y=18, z=8).at(.96, -.16, 1.06)]
    clock = k.cyl(.20, .05, .01, 30, "graphite").stand("front") + k.disc(.165, "paper", 30, .052) + k.quad(.022, .12, "toner", 0, .055, .056) + k.quad(.022, .085, "toner", .038, 0, .056).ry(0)
    clock = clock + k.cyl(.018, .55, .004, 8, "graphite").at(0, .0, -.70)
    return [pot, *stems, *leaves, *dice, clock.rot(y=-9).at(-.24, -.30, 1.0), note("SEED", "00:00", w=.36).at(.02, -.475, .30).rot(x=-4)]


def taxi():
    """Toy taxi facing left (-X), wheels at z=0."""
    body = k.box(1.0, .44, .20, .05, 3, "yellowed").at(0, 0, .22) + k.box(.52, .40, .20, .06, 3, "yellowed", taper=(.78, .9)).at(.04, 0, .40)
    glass = k.quad(.19, .115, "black_glass", -.075, .405, .004) + k.quad(.19, .115, "black_glass", .150, .405, .004)
    checks = k.Geo.join(*[k.quad(.05, .035, "toner" if (i + j) % 2 else "paper", -.40 + i * .05, .205 + j * .035, .004) for i in range(17) for j in range(2)])
    sign = k.box(.34, .13, .13, .02, 2, "paper").at(.04, 0, .57) + k.print_text("TAXI", .115, "toner").at(.04, -.066, .57)
    wheels = k.Geo.join(*[k.wheel(.115, .08, "rubber", "steel").rz(90).at(x, y, .115) for x in (-.30, .32) for y in (-.21, .21)])
    lamp = k.sphere(.045, 12, 8, "led_white").at(-.50, -.14, .24) + k.sphere(.045, 12, 8, "led_white").at(-.50, .14, .24)
    return body + (glass + checks).at(0, -.215, 0) + sign + wheels + lamp


@card("unshielded_cable", back="rings", az=-16, el=5, lens=40, fit=.90, light="catalogue", target=(-.02, 0, 1.36))
def unshielded_cable():
    """The shield is off, and the cable is now on a taxi route."""
    path = k.curve_pts([(-1.85, .3, .20), (-1.35, .1, .55), (-.70, 0, 1.0), (0, 0, 1.16), (.70, 0, 1.0), (1.30, -.1, .50), (1.55, -.3, .20)], 12)
    a, b = int(len(path) * .26), int(len(path) * .60)
    jacket = k.tube(path[:a], .20, 24, "graphite", 0) + k.tube(path[b:], .20, 24, "graphite", 0)
    wire = k.tube(path[a - 1:b + 1], .10, 16, "paper", 0)
    strands = [k.tube([tuple(path[i][j] + (0, math.cos(w) * .135, math.sin(w) * .135)[j] for j in range(3)) for i, w in ((n, phase + (n - a) * turn) for n in range(a - 1, b + 1))], .020, 7, "copper", 0) for turn in (.55, -.55) for phase in (0, 1.57, 3.14, 4.71)]
    car = taxi().scale(1.25).ry(-8).at(.10, -.02, 1.30)
    mast = k.antenna(.95, .020, 3).rot(y=14).at(.36, .05, 1.92)
    waves = [k.torus(r, .024, 20, 8, "toner", 70).rot(x=90).rot(y=t).at(.58, .05, 2.80) for r in (.17, .31, .45) for t in (-35, 145)]
    return [jacket, wire, *strands, car, mast, *waves, note("SHIELD", "LATER", w=.62).ry(12).at(1.02, -.34, .74)]
