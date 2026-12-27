"""MILDEW card scenes, first half: something damp has moved into the beige."""
import math
import random

from cardkit import card, k
from mathutils import Vector

MOULD = "tarp"      # Mid grey-green: keeps its modelling when it is printed in one ink.
DEEP = "pcb_green"
PALE = "bone"


def goo(balls, mat=MOULD, res=.028, amp=.03, seed=0):
    """Spheres melted together, then pushed about until they look grown rather than built."""
    return k.lumpy(k.blob(balls, res, mat), amp, 5.5, seed)


def tendril(pts, r=.05, mat=MOULD, tip=.25):
    """A feeler that tapers towards its last point."""
    return k.tube(pts, r, 10, mat, 7, size=lambda t: 1 - (1 - tip) * t)


def eyes(gap, r, tilt=0.0, mat="led_white"):
    """Two lamps, one always a little bigger. Faces -Y."""
    return (k.led(r, mat).at(-gap / 2, 0, 0) + k.led(r * 1.25, mat).at(gap / 2, 0, r * .3)).ry(tilt)


def mushroom(h=.5, r=.25, lean=(0, 0), cap="oxblood", spots=5, seed=0):
    """Toadstool on z=0. lean moves the cap sideways."""
    rng = random.Random(seed)
    stalk = k.tube([(0, 0, 0), (lean[0] * .3, lean[1] * .3, h * .45), (lean[0], lean[1], h)], r * .3, 12, PALE, 6,
                   size=lambda t: 1.25 - .5 * t)
    hood = k.lathe([(r * .2, 0), (r * .9, -r * .12), (r, 0), (r * .93, r * .26), (r * .68, r * .56), (r * .34, r * .73), (0, r * .78)], 26, cap)
    dots = []
    for n in range(spots):
        a, t = n * 2.4 + rng.random(), rng.uniform(.45, .85)
        dots.append(k.sphere(r * rng.uniform(.1, .17), 10, 6, PALE, .6).at(math.cos(a) * r * t, math.sin(a) * r * t, r * (.76 - .52 * t * t)))
    return stalk + k.Geo.join(hood, *dots).rot(x=-lean[1] * 60, y=lean[0] * 60).at(lean[0], lean[1], h * .97)


def shards(n, centre, spread, size=.08, mat="putty", seed=0):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        pts = [(rng.uniform(-size, size), rng.uniform(-size, size) * .4, rng.uniform(-size, size)) for _ in range(6)]
        at = [c + rng.uniform(-s, s) for c, s in zip(centre, spread)]
        out.append(k.hull(pts, .004, 1, mat).rot(rng.uniform(0, 180), rng.uniform(0, 180), 0).at(*at))
    return k.Geo.join(*out)


def envelope(w=1.2, h=.8, depth=.1, opened=True):
    """Standing envelope: back sheet, front pocket with folded flaps, lid up or down. Centre at the origin."""
    back = k.box(w, .02, h, .006, mat="paper").at(0, depth / 2, 0)
    side = k.slab([(-w / 2, -h / 2), (w * .04, -h * .02), (-w / 2, h / 2)], .02, .005, mat="paper")
    low = k.slab([(-w / 2, -h / 2), (w / 2, -h / 2), (0, h * .1)], .02, .005, mat="paper")
    front = side.at(0, -depth / 2, 0) + side.mirror().at(0, -depth / 2, 0) + low.at(0, -depth / 2 - .022, 0)
    flap = k.slab([(-w / 2, 0), (w / 2, 0), (0, h * .62)], .02, .005, mat="paper")
    lid = flap.rx(-16).at(0, depth / 2, h / 2) if opened else flap.rx(180).at(0, -depth / 2 - .045, h / 2)
    return back + front + lid


@card("mildew_strike", back="burst", az=30, el=3, fit=1.0, light="drama")
def damp_patch():
    """A fist of mould comes straight through the side panel."""
    hole = k.slab([(-.3, -.26), (-.05, -.38), (.24, -.3), (.38, -.04), (.27, .27), (.02, .37), (-.27, .3), (-.38, .02)], .3, .001, mat="putty_dark")
    wall = k.cut(k.box(1.7, .06, 1.3, .02), hole.at(0, .15, .1)) + k.screws(1.5, 1.1, .035, skip=(2,)).at(0, -.03, 0) + k.slots(.3, .16, 6).at(.62, -.031, -.35)
    cracks = k.Geo.join(*[k.hull([(-.03, -.034, .33), (.03, -.034, .33), (.02, -.034, .44), (0, -.034, .56), (0, -.028, .4)], .001, 1, "graphite").ry(a).at(0, 0,
            .1) for a in (22, 62, 104, 152, 236, 322)])
    arm = goo([((0, .2 - n * .12, .1 + .005 * n), .2 + .02 * (n % 2)) for n in range(7)] + [((.12, -.4, .28), .09), ((-.13, -.25, .3), .08)], amp=.04, seed=2)
    fist = k.lumpy(k.hand(.66, "fist", MOULD, DEEP, 4).subdivide(1), .035, 5, 4).stand("front").rot(x=-6, y=-10).at(0, -.56, .12)
    caps = mushroom(.2, .12, (.04, 0), seed=2).at(.06, -.32, .3) + mushroom(.13, .08, (-.04, 0), seed=5).at(-.1, -.2, .3)
    return [wall + cracks, arm, fist, caps, shards(9, (-.1, -.6, .2), (.75, .35, .55), .075, seed=4)]


@card("mildew_block", back="sun", az=-14, el=5, fit=1.0, light="drama")
def beige_shell():
    """A slug wearing a monitor, like a snail that shops at auctions."""
    curl = [(math.cos(a) * (.025 + a * .0165), -.035, math.sin(a) * (.025 + a * .0165) * .86 + .045) for a in (n * .5 for n in range(32))]
    tube = k.crt(1.0, .84, .7, glass="black_glass", back=.6) + k.tube(curl, .021, 8, "led_white", 2)
    shell = tube.rot(x=-9, y=5, z=-6).at(.2, -.18, .66)
    foot = [((-.75 + n * .17, 0, .1 + .02 * math.sin(n)), .15 if n < 9 else .1) for n in range(10)]
    neck = [((-.72, -.02, .24), .15), ((-.8, -.03, .4), .14), ((-.86, -.04, .55), .15)]
    slug = goo(foot + neck + [((.95, 0, .05), .07)], amp=.03, seed=1).warp(lambda c: c.clip([-9, -9, 0], 9))
    stalks = (tendril([(-.83, -.06, .62), (-.84, -.12, .78), (-.94, -.16, .92)], .035, tip=.8)
            + tendril([(-.88, .02, .62), (-.9, .04, .82), (-.78, .02, .99)], .035, tip=.8))
    lamps = k.led(.07, "led_white").rz(-14).at(-.94, -.17, .95) + k.led(.055, "led_white").rz(-14).at(-.78, -.02, 1.02)
    return [shell, slug, stalks + lamps]


@card("mildew_sig1", back="rings", az=8, el=12, fit=1.05, light="drama")
def open_attachment():
    """The envelope was opened. The attachment is waving."""
    clip = k.tube([(.1, 0, .3), (.1, 0, -.22), (.02, 0, -.3), (-.06, 0, -.22), (-.06, 0, .34), (.04, 0, .44), (.14, 0, .34), (.14, 0, -.1)], .022, 8, "graphite", 4)
    body = goo([((0, 0, .1), .26), ((-.22, 0, .12), .2), ((.24, 0, .12), .2), ((0, 0, .38), .25), ((-.12, 0, .56), .13), ((.14, 0, .52), .12)], amp=.05, seed=3)
    arm = tendril([(.25, -.02, .25), (.5, -.08, .42), (.55, -.1, .66), (.46, -.12, .78)], .085, tip=.6)
    hand = goo([((.44, -.13, .82), .1), ((.34, -.13, .91), .045), ((.44, -.13, .96), .045), ((.54, -.13, .92), .045)], res=.018, amp=.01)
    return [envelope(1.25, .85, .3).rot(x=-6, y=-7), body + arm + hand, eyes(.2, .055).at(0, -.27, .37), clip.ry(-10).at(-.43, -.21, .1)]


@card("mildew_sig2", back="burst", az=22, el=2, fit=.94, light="drama")
def payload():
    """A parcel whose contents have not settled at all: a mushroom cloud, lid still going up."""
    walls = ([k.box(.7, .03, .5, .008, mat="card_stock").at(0, y, .25) for y in (-.33, .33)]
            + [k.box(.03, .66, .5, .008, mat="card_stock").at(x, 0, .25) for x in (-.34, .34)])
    flaps = [k.box(.68, .02, .26, .006, mat="card_stock").at(0, 0, .13).rx(58).at(0, -.34, .5),
            k.box(.02, .64, .28, .006, mat="card_stock").at(0, 0, .14).ry(52).at(.34, 0, .5),
             k.box(.02, .64, .28, .006, mat="card_stock").at(0, 0, .14).ry(-56).at(-.34, 0, .5)]
    parcel = k.Geo.join(*walls, *flaps) + k.label(.3, .2, "FRAGILE", bar="orange").at(.12, -.347, .24) + k.quad(.1, .5, "yellowed", -.2, .25).at(0, -.346, 0)
    stem = [((0, 0, .35 + n * .11), .2 - .012 * min(n, 5) + .02 * (n > 5)) for n in range(9)]
    crown = [((math.cos(a) * .4, math.sin(a) * .4, 1.36 + .05 * math.sin(a * 3)), .22) for a in (n * math.pi / 4 for n in range(8))]
    top = [((math.cos(a) * .2, math.sin(a) * .2, 1.58), .24) for a in (n * math.pi / 2.5 for n in range(5))]
    collar = [((math.cos(a) * .24, math.sin(a) * .24, .82), .08) for a in (n * math.pi / 5 for n in range(10))]
    return [parcel, goo(stem + crown + top + collar, PALE, .035, .07, 5), shards(9, (0, -.2, 1.0), (.95, .2, .35), .06, "card_stock", 9)]


@card("run_anyway", back="split", az=-14, el=31, fit=1.0, light="drama")
def run_anyway():
    """A very clear warning. Something reaches round it."""
    panel = k.box(1.5, 1.0, .16, .04, mat="putty").at(0, 0, .08) + k.screws(1.36, .86, .03).face("top").at(0, 0, .16)
    button = (k.cyl(.3, .08, .02, 36, "graphite").at(.34, .08, .16) + k.cyl(.24, .13, .04, 36, "orange").at(.34, .08, .2)
            + k.text("RUN", .2, .014, "graphite").face("top").at(.34, -.36, .16))
    sign = k.slab(k.round2([(-.36, -.3), (.36, -.3), (0, .34)], .06), .05, .012, mat="yellowed")
    mark = (k.slab(k.round2([(-.055, .16), (-.03, -.06), (.03, -.06), (.055, .16)], .015), .02, .004, mat="graphite").at(0, -.045, 0)
            + k.cyl(.04, .02, .004, 16, "graphite").stand("front").at(0, -.045, -.15))
    warning = (sign + mark).scale(1.2).rot(x=-22, z=8).at(-.4, .02, .54)
    path = [(-.62, .38, .16), (-.7, .5, .6), (-.5, .54, 1.08), (-.05, .46, 1.32), (.38, .32, 1.14), (.52, .16, .8), (.42, .08, .5), (.34, .06, .34)]
    limb, spots = tendril(path, .19, tip=.36), k.curve_pts(path, 7)
    pad = goo([((.34, .06, .37), .1), ((.27, .03, .35), .07), ((.41, .04, .35), .07), ((.35, .12, .35), .07)], res=.018, amp=.012)
    hub, lens_side, cups = Vector((-.05, .3, .7)), Vector((-.21, -.83, .52)), []
    for n in range(12, len(spots) - 9, 4):          # Suckers sit on the inner curve, turned a little to the camera.
        thick = .19 * (1 - .64 * n / (len(spots) - 1))
        way = ((hub - spots[n]).normalized() + lens_side * .7).normalized()
        cups.append(k.torus(thick * .3, thick * .13, 16, 8, PALE).aim(way).at(*(spots[n] + way * thick * .97)))
    clump = goo([((-.62, .36, .22), .21), ((-.48, .42, .24), .16), ((-.72, .22, .2), .12), ((-.34, .44, .2), .11)], amp=.05)
    caps = mushroom(.18, .12, (-.03, 0), seed=3).at(-.42, .54, 1.24) + mushroom(.13, .09, (.04, 0), seed=6).at(-.12, .48, 1.44)
    return [panel + button, warning, limb + pad, k.Geo.join(*cups), clump + caps]


@card("broadcast_packet", back="rings", az=-60, el=5, fit=.96, light="drama")
def broadcast_packet():
    """A public address horn, delivering to everyone in range."""
    flare = [(.07, 0), (.09, .12), (.13, .28), (.2, .42), (.31, .54), (.46, .63), (.5, .645), (.49, .67), (.45, .66), (.29, .575), (.18, .46), (.1, .3), (.05, .12)]
    horn = k.lathe(flare, 36, "putty") + k.cyl(.17, .2, .03, 24, "graphite").at(0, 0, -.18)
    horn = horn.stand("front").rot(x=-6).at(0, 0, .85)
    mast = k.cyl(.05, .8, .01, 14, "dark_steel") + k.box(.2, .26, .12, .02, mat="graphite").at(0, .02, .7) + k.cyl(.26, .05, .02, 20, "graphite")
    tongue = goo([((0, -.4, .9), .12), ((.02, -.56, .84), .15), ((.03, -.66, .7), .13), ((.03, -.68, .54), .09), ((.03, -.68, .42), .06)], amp=.03)
    def packet(s):
        tape = k.box(s * 1.02, s * .2, s * .76, .003, 1, "graphite") + k.box(s * .2, s * 1.02, s * .76, .003, 1, "graphite")
        return k.box(s, s, s * .74, s * .05, 2, "paper") + tape
    parcels = [packet(s).rot(*r).at(*p) for p, r, s in (((.1, -.95, 1.12), (20, 30, 10), .26), ((-.12, -1.3, .92), (-24, 12, 40), .3),
            ((.1, -1.72, 1.28), (40, -20, 15), .34), ((-.05, -1.8, .66), (10, 34, 60), .36))]
    spores = [goo([(p, r), ((p[0], p[1] + r * .7, p[2] + r * .5), r * .55)], (MOULD, DEEP)[n % 2], .02, .03, n)
              for n, (p, r) in enumerate((((-.1, -.92, .8), .08), ((0, -1.25, 1.3), .09), ((0, -1.5, .66), .1), ((-.05, -1.62, 1.0), .08), ((0, -2.08, 1.0), .11)))]
    return [horn + mast, tongue, *parcels, *spores]


@card("macro_virus", back="grid", az=-14, el=7, fit=1.03, light="drama")
def macro_virus():
    """A phage has landed on the spreadsheet and is checking the figures."""
    sheet = k.box(1.9, 1.3, .03, .006, mat="paper").at(0, .1, .015)
    rules = k.Geo.join(*[k.box(.014, 1.3, .004, .001, 1, "graphite").at(x * .27, .1, .031) for x in range(-3, 4)],
            *[k.box(1.9, .014, .004, .001, 1, "graphite").at(0, .1 + y * .17, .031) for y in range(-3, 4)])
    cells = k.Geo.join(*[k.box(.25, .15, .006, .001, 1, "oxblood").at(-.945 + (c + .5) * .27, .1 + (r + .5) * .17, .032) for c,
            r in ((1, -3), (2, -2), (5, -3), (4, 0), (6, -1), (0, 0))])
    g = (1 + 5 ** .5) / 2
    ico = [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a * g, 0, b) for a in (-1, 1) for b in (-1, 1)]
    head = k.hull([(x * .19, y * .19, z * .24) for x, y, z in ico], .012, 2, "bone").rz(20).at(0, 0, 1.22)
    tail = (k.gooseneck([(0, 0, .85), (0, 0, .6), (0, 0, .36)], .1, "graphite") + k.cyl(.17, .06, .02, 6, "oxblood").at(0, 0, .82)
            + k.cyl(.2, .07, .02, 6, "oxblood").at(0, 0, .32) + k.cyl(.045, .3, .005, 10, "steel", r2=.045).at(0, 0, .04))
    legs = k.Geo.join(*[k.limb([(.14, 0, .36), (.52, 0, .74), (.8, 0, .05)], .038, .7, "graphite", "oxblood", "bone", axis="y").rz(a) for a in (-28, -82, 28, 95, 150,
            208)])
    return [sheet + rules + cells, head, tail + legs, eyes(.22, .055, 14).rz(-10).at(-.03, -.35, 1.2)]


@card("default_password", back="stripes", az=18, el=3, fit=.74, target=(.12, 0, .06), light="drama")
def default_password():
    """The note on the monitor, with a heart. Something is reading it."""
    monitor = k.crt(1.5, 1.15, 1.0, glass="black_glass", chin=.12)
    note = k.paper_strip([(0, -.045, .34), (0, -.05, .1), (0, -.09, -.1), (0, -.17, -.26)], .58, "yellowed", rows=0, up=(0, -1, 0))
    lobe = [(math.sin(a) ** 3 * .1, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * .0063) for a in (n * math.pi / 12 for n in range(24))]
    heart = k.slab(lobe[::-1], .015, .003, mat="orange").rx(8).at(.13, -.1, -.07)
    word = k.text("1234", .2, .008, "graphite").rx(3).at(-.02, -.06, .16)
    stuck = (note + word + heart).ry(-7).at(.32, -.02, .12) + k.tape_strip(.26, .08, "paper", 3).ry(-12).at(.36, -.075, .45)
    crawl = tendril([(-.95, -.1, -.62), (-.6, -.16, -.42), (-.42, -.2, -.12), (-.14, -.22, -.06), (.06, -.2, -.14)], .11, tip=.35)
    lump = goo([((-.85, -.12, -.5), .2), ((-.62, -.12, -.52), .17), ((-.9, -.08, -.26), .15), ((-.42, -.1, -.56), .12), ((-.8, -.14, -.05), .08)], amp=.04)
    return [monitor, stuck, crawl + lump, eyes(.16, .045, -8).at(-.74, -.33, -.44)]


@card("bandwidth_hog", back="sun", az=-26, el=5, fit=.95, light="drama")
def bandwidth_hog():
    """A pig on a network diet, inhaling the cabling."""
    body = [((0, .35, .54), .42), ((0, .05, .54), .4), ((0, -.24, .62), .35), ((-.24, -.12, .16), .13), ((.24, -.12, .16), .13), ((-.24, .5, .16), .13),
            ((.24, .5, .16), .13), ((0, -.5, .52), .16)]
    ears = k.hull([(-.13, 0, 0), (.13, 0, 0), (0, -.03, .26), (0, .06, .05)], .03, 2, "lavender")
    pig = goo(body, "lavender", .035, .025, 2) + ears.rot(x=26, y=-30).at(-.22, -.3, .88) + ears.rot(x=26, y=30).at(.22, -.3, .88)
    snout = k.cyl(.16, .12, .04, 28, "lavender").stand("front").at(0, -.6, .56) + k.disc(.036, n=16).at(-.06, -.722, .58) + k.disc(.036, n=16).at(.06, -.722, .58)
    tail = k.tube([(math.sin(n * .9) * .07, .74 + n * .025, .62 + math.cos(n * .9) * .07) for n in range(14)], .025, 8, "lavender", 3)
    cables = [k.tube([(x * .25, -.56, .4), (x * .8, -.8, .34), (x * 2, -.98, .12 + n * .035), (x * 4 - .1, -.95 - n * .07, .06), (x * 5 - .25, -1.15 + n * .05, .05),
            (-1.0 + n * .1, -1.25 + n * .1, .05)], .042, 8, m, 6)
              for n, (x, m) in enumerate(((-.2, "yellowed"), (-.07, "graphite"), (.06, "bone"), (.18, "teal"), (.24, "graphite")))]
    return [pig + snout + tail, eyes(.32, .05).at(0, -.52, .82), k.Geo.join(*cables), k.plug(.07, .24, "graphite").aim((-.5, -.5, .2)).at(.5, -1.0, .08)]


@card("unlabelled_floppy", back="rings", az=-16, el=5, fit=.98, light="drama")
def unlabelled_floppy():
    """Nobody wrote on it, so it is introducing itself."""
    disk = k.floppy(1.1, "graphite", "label", shutter=True)
    blank = k.quad(.8, .42, "label", 0, .26).at(0, -.05, 0) + k.text("?", .34, .01, "graphite").ry(-8).at(.02, -.05, .26)
    legs = [tendril([(x, -.02, .02), (x * 1.5, -.18, .12), (x * 1.9, -.2, -.18), (x * 2.1, -.32, -.34)], .07, tip=.5) for x in (-.24, .26)]
    back_legs = [tendril([(x, .05, .02), (x * 1.3, .2, .08), (x * 1.6, .22, -.32)], .06, tip=.5) for x in (-.26, .22)]
    peek = goo([((.1, -.07, -.32), .13), ((-.06, -.08, -.3), .12), ((-.2, -.06, -.36), .1), ((.24, -.06, -.38), .1), ((0, -.09, -.44), .1)], amp=.03)
    lamps = eyes(.17, .045).at(.02, -.22, -.31)
    return [(disk + blank + peek + lamps).ry(9).at(0, 0, .68), k.Geo.join(*legs, *back_legs).at(0, 0, .34)]


@card("shared_folder", back="burst", az=30, el=10, fit=1.03, light="drama")
def shared_folder():
    """A folder that has learned to share: it takes half of whatever is in reach."""
    tab = k.round2([(-.62, 0), (.62, 0), (.62, .84), (.1, .84), (.03, .95), (-.42, .95), (-.5, .84), (-.62, .84)], .03)
    leaf = k.slab(tab, .035, .01, mat="yellowed")
    lower = leaf.rx(-84).at(0, -.02, .1)
    upper = leaf.rx(-40).at(0, .02, .16)
    lower, upper = (g.rz(180) for g in (lower, upper))
    fangs = k.teeth(1.12, 9, .17, .06, jag=.5, seed=3)
    jaw = fangs.rx(6).at(0, -.8, .18)
    top = fangs.rx(180).at(0, -.67, .66)
    tongue = goo([((0, -.1 - n * .13, .22 + .02 * math.sin(n)), .15 - .006 * n) for n in range(9)] + [((.06, -1.2, .12), .1)], "oxblood", .03, .03)
    strings = k.Geo.join(*[k.tube([(x, -.6, .17), (x * 1.02, -.52, .36), (x * .97, -.5, .56)], .018, 7, PALE, 5, size=lambda t: 1.6 - 2.4 * t * (1 - t)) for x in (-.45,
            -.28, .37, .5)])
    return [lower + upper, jaw + top, tongue, strings, eyes(.36, .06, 0).rx(-34).at(0, -.72, .86)]


@card("false_positive", back="flat", az=12, el=6, target=(.06, 0, .8), dist=3.95, light="daylight")
def false_positive():
    """Innocent. Look, it is smiling."""
    lump = goo([((0, .12, .42), .42), ((-.3, .1, .3), .3), ((.32, .1, .28), .3), ((0, .1, .86), .3), ((-.2, .1, 1.08), .13), ((.18, .1, 1.1), .15), ((0, .1, .12), .4)],
            amp=.06, seed=7).warp(lambda c: c.clip([-9, -9, 0], 9))
    plate = k.dome(.36, .1, 32, 4, "bone").stand("front")
    smile = k.torus(.19, .022, 24, 8, "graphite", 150).rx(90).ry(15).at(0, -.1, -.02)
    dots = k.sphere(.045, 14, 8, "graphite").at(-.12, -.095, .1) + k.sphere(.045, 14, 8, "graphite").at(.12, -.095, .1)
    mask = plate + smile.rot(y=180) + dots + k.cyl(.02, .75, .004, 10, "brass").at(.0, .02, -1.05)
    halo = k.torus(.25, .03, 32, 10, "led_amber").rot(x=14, y=9).at(.02, .1, 1.42) + k.tube([(.3, .3, .9), (.36, .32, 1.3), (.25, .12, 1.44)], .012, 6, "steel")
    arm = tendril([(.42, -.1, .4), (.6, -.36, .3), (.4, -.52, .22), (.2, -.5, .3)], .08, tip=.7)
    return [lump, mask.ry(-10).at(.18, -.45, .72), halo, arm, eyes(.22, .06, -6).at(-.2, -.2, 1.02)]


@card("dirty_read", back="stripes", az=-30, el=20, fit=.94, light="drama")
def dirty_read():
    """The head came down before the platter was clean. The platter was not ready either."""
    disc = k.platter(.85, 2, .1).at(0, 0, .02)
    arm = k.actuator(.78, 1, .06, "graphite").scale(1.35).rz(-68).at(1.02, .42, .29) + k.cyl(.2, .1, .02, 24, "graphite").at(1.02, .42, .2)
    tracks = k.Geo.join(*[k.torus(r, .008, 40, 6, "graphite", a).rz(200 + r * 60).at(0, 0, .262) for r, a in ((.74, 120), (.62, 80), (.5, 50))])
    colony = goo([((-.36, .06, .3), .22), ((-.5, -.12, .28), .16), ((-.24, -.2, .28), .17), ((-.4, -.32, .26), .12), ((-.12, .1, .27), .13), ((-.62, .1, .26), .1),
            ((-.08, -.32, .25), .08)], amp=.05, seed=2)
    caps = (mushroom(.3, .17, (.06, -.02), seed=2).at(-.42, .16, .42) + mushroom(.18, .11, (-.05, 0), seed=5).at(-.6, -.1, .36)
            + mushroom(.2, .12, (.04, .03), seed=7).at(-.14, .16, .36))
    crumbs = k.Geo.join(*[k.sphere(.035 + .012 * (n % 3), 10, 7, MOULD).at(.02 + .1 * n, -.42 + .03 * (n % 2), .28 + .1 * (n % 3)) for n in range(5)])
    return [disc + tracks, arm, colony + caps, crumbs, eyes(.17, .05, -8).rz(-20).at(-.36, -.3, .42)]


@card("sandbox", back="sun", az=26, el=21, target=(0, 0, .68), dist=4.0, lens=70, light="drama")
def sandbox():
    """Put in for safety. Built a castle."""
    planks = [k.box(1.9, .09, .26, .02, mat="putty").at(0, y, .13) for y in (-.68, .68)] + [k.box(.09, 1.4, .26, .02, mat="putty").at(x, 0, .13) for x in (-.92, .92)]
    sand = k.lumpy(k.box(1.75, 1.28, .2, .02, mat="yellowed").subdivide(4), .05, 4, 3).at(0, 0, .11)
    turret = k.cyl(.17, .5, .02, 20, "yellowed", r2=.14) + k.ring(k.box(.07, .06, .09, .01, 1, "yellowed").at(.12, 0, .53), 6)
    keep = k.box(.46, .4, .72, .03, mat="yellowed", taper=(.88, .88)).at(0, 0, .36) + k.ring(k.box(.1, .1, .12, .01, 1, "yellowed").at(.15, 0, .76), 4, start=45)
    bays = k.Geo.join(*[k.box(.28, .03, .05, .005, 1, "graphite").at(0, -.2 + z * .035, z) for z in (.44, .54)]) + k.disc(.08, n=16).at(0, -.206, .2)
    castle = keep + bays + turret.at(-.46, -.12, 0) + turret.scale(1, 1, .8).at(.46, -.14, 0) + turret.scale(1, 1, 1.25).at(-.3, .34, 0)
    king = goo([((0, 0, .86), .2), ((-.1, 0, 1.0), .12), ((.1, 0, .98), .13), ((-.24, -.1, .74), .08), ((.24, -.12, .72), .08), ((.27, -.16, .58), .05)], amp=.03)
    flag = k.cyl(.012, .5, .002, 8, "steel").at(-.3, .34, .75) + k.slab([(0, 0), (.3, .09), (0, .18)], .02, .004, mat="orange").at(-.3, .34, 1.05)
    spade = (k.cyl(.025, .5, .005, 10, "graphite")
            + k.slab(k.round2([(-.11, 0), (.11, 0), (.09, .26), (-.09, .26)], .04), .025, .006, mat="orange").at(0, 0, -.26)).rot(x=10, y=24).at(.62, -.42, .4)
    return [k.Geo.join(*planks), sand, castle.at(-.08, .05, .16), (king + eyes(.17, .045).at(0, -.21, .92)).at(-.08, .05, .16), flag.at(-.08, .05, .16), spade]
