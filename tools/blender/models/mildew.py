"""MILDEW, the Virus: something growing in a round beige monitor. It has brought you a mushroom."""
import math

import kit as k

SHOT = dict(az=28, el=8)
CZ = 1.00                                  # centre of the tube
FY = -.30                                  # front of the bezel
LEAN = k.Pose(x=5, y=-8, about=(0, 0, .5))
FACE = ["                        ", "                        ", "    ###          ###    ", "   #####        #####   ", "  ##   ##      ##   ##  ",
        "  #     #      #     #  ", "                        ", "                        ", " ++    #        #    ++ ", " ++    ##      ##    ++ ",
        "        ##    ##        ", "         ######         ", "                        ", "                        ", "                        "]


def build():
    m = k.Model("mildew", "character")
    body = m.part("body", (0, 0, .5), pose=LEAN)
    body.add(_shell(), _moss(), _brackets(), _dressing())
    glass = m.part("screen_face", (0, FY, CZ + .02), "body", pose=LEAN)
    glass.add(k.screen_glass(.80, .72, .075, "screen_green", 12, .55).at(0, FY + .055, CZ + .03))
    m.face("screen_face", FACE, "screen_green")
    _crown(m)
    _fringe(m)
    _arms(m)
    _roots(m)
    _tail(m)
    m.marker("fx_cast", LEAN((.72, -.60, 1.10)))
    m.marker("fx_hit", LEAN((0, FY, 1.0)))
    return m


def _shell():
    """Lofted ball of a monitor: soft square at the front, round at the back."""
    secs = [(k.rect2(.26, .24, .11, 6), -.50), (k.rect2(.46, .42, .19, 6), -.46), (k.rect2(.76, .70, .32, 6), -.30),
            (k.rect2(.96, .88, .39, 6), -.08), (k.rect2(1.04, .96, .40, 6), .12), (k.rect2(1.03, .95, .37, 6), .22)]
    g = k.loft(secs, "putty", sharp=60).stand("front").at(0, 0, CZ)
    g += k.slab(k.rect2(1.02, .94, .36, 6), .10, .035, [k.rect2(.76, .68, .24, 6, 0, .02)], 3, "putty", False).at(0, -.20, CZ)
    g += k.slab(k.rect2(.80, .72, .27, 6), .05, .016, [k.rect2(.70, .62, .22, 6)], 2, "putty_dark", False).at(0, -.215, CZ + .02)
    g += k.slab(k.rect2(1.05, .97, .38, 6), .014, 0, mat="graphite", back=False).at(0, -.215, CZ)
    for x, mat in ((.24, "graphite"), (.31, "graphite")):
        g += k.knob(.026, .022, mat).rot(y=20).at(x, FY + .006, CZ - .405)
    g += k.led(.012, "led_green").at(.17, FY + .006, CZ - .405) + k.quad(.14, .026, "graphite", -.22, CZ - .405).at(0, FY + .004, 0)
    g += k.cyl(.17, .10, .02, 20, "putty_dark", .22).at(0, 0, .47) + k.cyl(.24, .04, .012, 24, "graphite").at(0, 0, .455)
    g += k.lathe([(.12, 0), (.11, .05), (.075, .06), (.07, .12), (0, .12)], 16, "graphite").stand("back").at(0, .49, CZ)
    return g


def _moss():
    """Soft green carpet over the crown and down the back of the neck."""
    balls = [((-.20, .02, 1.45), .13), ((0, .05, 1.47), .15), ((.17, .02, 1.46), .13), ((.33, .04, 1.37), .11), ((-.36, .06, 1.36), .10),
             ((0, .22, 1.40), .15), ((-.2, .24, 1.34), .12), ((.2, .26, 1.33), .13), ((.05, .38, 1.24), .10), ((-.06, -.10, 1.47), .08), ((.12, -.12, 1.47), .07),
             ((.28, .32, 1.18), .08), ((-.43, .06, 1.24), .07)]
    g = k.blob(balls, .048, "tarp", 2)
    patch = k.blob([((-.30, .32, .80), .09), ((-.22, .38, .74), .08), ((-.36, .24, .72), .07), ((-.16, .40, .86), .06)], .045, "tarp", 2)
    corner = k.blob([((-.42, -.20, .70), .07), ((-.35, -.23, .645), .06), ((-.46, -.14, .78), .055)], .038, "tarp", 2)
    return k.lumpy(g + patch + corner, .016, 11, 3)


def _bracket(r, t, top="sepia"):
    """One shelf of bracket fungus growing out of a wall towards -Y, banded like a tree stump."""
    out = k.Geo()
    for i, (f, mat) in enumerate(((1, "bone"), (.86, top), (.66, "bone"), (.50, top))):
        arc = [(r * f * math.cos(a), r * f * .8 * math.sin(a)) for a in (math.pi * j / 9 for j in range(10))]
        out += k.slab(arc, t if i == 0 else .004, t * .4 if i == 0 else 0, seg=2, mat=mat, back=i == 0).face("top").rot(z=180).at(0, 0, -.001 if i == 0 else .003 * (i - 1) + t - .001)
    return out.at(0, .02, 0)


def _brackets():
    """Shelf fungus up the left flank and over the back."""
    g = k.Geo()
    for r, a, z, tilt in ((.19, 98, .84, 10), (.16, 84, .99, 6), (.12, 104, 1.12, 4), (.20, 163, .92, 8), (.15, 183, .77, 12), (.13, 150, 1.10, 6), (.12, -104, .94, 8), (.09, -92, 1.05, 6)):
        rad = .50 if abs(a) < 120 else (.45 if abs(a) > 140 else .47)
        g += _bracket(r * 1.12, .05, "sepia").rot(x=tilt).rot(z=a).at(rad * math.sin(math.radians(a)), -rad * math.cos(math.radians(a)) * .92, z)
    return g


def _dressing():
    """What is left of the original product."""
    slope = 24
    g = k.slots(.17, .15, 7).face("left").rot(z=slope).at(.437, .19, CZ + .13).both()
    g += k.label(.17, .11, "HELLO", bar="teal", lines=1).ry(7).face("right").rot(z=-slope).at(-.441, .19, CZ - .10)
    g += k.barcode(.13, .05, 4).ry(-5).face("left").rot(z=slope).at(.441, .19, CZ - .16)
    g += k.tape_strip(.09, .035, "yellowed", 2).rot(y=32).at(-.36, FY - .002, 1.33)
    return g


def _mushroom(h, r, cap="sepia", bend=.0, spots=5, seed=0, squash=.62):
    """Stalk, skirt, cap with glowing gills. Stands on z=0."""
    top = (bend, 0, h)
    g = k.tube([(0, 0, 0), (bend * .25, 0, h * .4), (bend * .75, 0, h * .8), top], r * .22, 9, "bone", 3, size=lambda t: 1.35 - .5 * t)
    c = k.lathe([(r * .20, -r * .05), (r * .86, -r * .10), (r, 0), (r * .93, r * squash * .42), (r * .66, r * squash * .80), (r * .3, r * squash * .98), (0, r * squash)], 18,
                ["led_green"] + ["bone"] + [cap] * 4, sharp=70)
    c += k.ring(k.box(r * .62, .006, r * .08, 0, 1, "bone").at(r * .54, 0, -r * .09), 12)
    for i in range(spots):
        a, e = i * 2.4 + seed, .42 + .22 * ((i * 5 + seed) % 3)
        x, y, z = r * math.cos(a) * math.cos(e), r * math.sin(a) * math.cos(e), r * squash * math.sin(e)
        c += k.dome(r * (.10 + .04 * (i % 3)), r * .07, 8, 2, "bone", False).aim((x, y, z * 2.2)).at(x * .985, y * .985, z * .99)
    return g + c.rot(y=math.degrees(math.atan2(bend, h)) * .9).at(*top)


def _crown(m):
    """The hat. It was not there on Friday."""
    big = m.part("antenna_big", (-.08, .10, 1.50), "body", pose=LEAN)
    big.add(_mushroom(.24, .25, "sepia", -.05, 7, 1).at(-.08, .10, 1.50))
    side = m.part("antenna_side", (.22, .10, 1.48), "body", pose=LEAN)
    side.add(_mushroom(.15, .155, "sepia", .06, 5, 2).at(.22, .06, 1.48), _mushroom(.10, .085, "bone", .05, 0, 3).at(.36, .12, 1.38))
    side.add(_mushroom(.07, .06, "bone", 0, 0, 1).rot(x=26, y=-24).at(-.30, -.10, 1.44), _mushroom(.05, .045, "sepia", 0, 0, 1).rot(x=26, y=-34).at(-.37, -.08, 1.40))
    back = m.part("antenna_back", (.08, .34, 1.36), "body", pose=LEAN)
    back.add(_mushroom(.15, .13, "bone", 0, 4, 0).rot(x=-38).at(.10, .34, 1.36), _mushroom(.12, .10, "sepia", 0, 3, 4).rot(x=-50, y=-18).at(-.14, .36, 1.28))


def _strand(pts, r=.016, drop=.03, mat="tarp"):
    g = k.tube(pts, r, 7, mat, 4, size=lambda t: 1.25 - .75 * t)
    x, y, z = pts[-1]
    return g + k.lathe([(0, 0), (drop * .75, drop * .5), (drop, drop * 1.1), (drop * .6, drop * 1.9), (0, drop * 2.6)], 10, "led_green", sharp=80).at(x, y, z - drop * 1.6)


def _fringe(m):
    """Drooping growths, each on its own joint so they sway."""
    left = [[(.34, -.08, 1.42), (.41, -.29, 1.41), (.43, -.36, 1.30), (.42, -.35, 1.14)], [(.42, -.02, 1.36), (.53, -.14, 1.30), (.55, -.17, 1.12), (.54, -.15, .90)]]
    right = [[(-.12, -.10, 1.50), (-.15, -.29, 1.50), (-.16, -.36, 1.47), (-.16, -.37, 1.405)], [(-.40, -.02, 1.36), (-.52, -.12, 1.28), (-.55, -.12, 1.08), (-.54, -.10, .82)],
             [(-.28, -.10, 1.46), (-.36, -.28, 1.43), (-.41, -.35, 1.34), (-.415, -.345, 1.18)]]
    rear = [[(-.26, .28, 1.30), (-.36, .42, 1.22), (-.37, .45, 1.02), (-.35, .42, .78)], [(.02, .42, 1.26), (.02, .54, 1.18), (.0, .56, .98), (.01, .54, .70)],
            [(.25, .34, 1.22), (.33, .44, 1.12), (.34, .45, .94), (.33, .43, .62)]]
    for name, piv, strands in (("cable_fringe_L", (.34, -.12, 1.42), left), ("cable_fringe_R", (-.32, -.10, 1.44), right), ("cable_back", (0, .40, 1.25), rear)):
        m.part(name, piv, "body", pose=LEAN).add(*[_strand(s, .017 + .003 * (i % 2), .030 - .004 * i) for i, s in enumerate(strands)])


def _arms(m):
    """Tendrils in mittens. One is offering, one is hoping for a hug."""
    sh, wr = (.50, -.02, .86), (.72, -.52, .80)
    l = m.part("arm_L", sh, "body", pose=LEAN)
    l.add(k.tube([sh, (.70, -.08, .74), (.80, -.32, .68), wr], .055, 10, "tarp", 5, size=lambda t: 1.15 - .4 * t))
    l.add(k.hand(.13, "grip", "tarp", "bone").rot(z=14).aim((-.10, -.12, 1)).at(*wr))
    l.add(_mushroom(.22, .115, "sepia", .02, 5, 2).rot(x=6, y=4).at(.71, -.585, .825))
    sh, wr = (-.50, -.02, .92), (-.86, -.34, 1.10)
    r = m.part("arm_R", sh, "body", pose=LEAN)
    r.add(k.tube([sh, (-.68, -.06, .80), (-.84, -.20, .88), wr], .055, 10, "tarp", 5, size=lambda t: 1.15 - .4 * t))
    r.add(k.hand(.14, "open", "tarp", "bone").mirror().rot(z=-20).aim((-.30, -.10, 1)).at(*wr))
    r.add(_mushroom(.06, .05, "bone", 0, 0, 1).rot(y=-20).at(-.80, -.14, .895))


def _roots(m):
    """The stand rotted through. This was the next thing down."""
    for i, (a, reach) in enumerate(((28, .44), (-34, .46), (100, .42), (-104, .40), (172, .46))):
        s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
        curl = .06 if i % 2 else -.06
        far = reach + .13
        pts = [(s * .06, c * .06, .56), (s * .25, c * .25, .41), (s * (reach - .10), c * (reach - .10), .155), (s * reach, c * reach, .064),
               (s * far + c * curl, c * far - s * curl, .053), (s * far + c * curl * 2.7, c * far - s * curl * 2.7, .115)]
        leg = m.part(f"leg_{'L' if s > 0 else 'R'}{i}", (s * .1, c * .1, .48))
        leg.add(k.tube(pts, .078, 10, "tarp" if i in (0, 1, 4) else "bone", 5, size=lambda t: 1.15 - .72 * t if t < .8 else .574 - 2.4 * (t - .8)))
        if i in (1, 2):
            leg.add(_mushroom(.07, .055, "sepia", 0, 0, 1).rot(y=16 if s > 0 else -16).at(s * .33, c * .33, .24))


def _tail(m):
    """The mains lead. It wags."""
    p = m.part("tail_lead", LEAN((0, .60, CZ)), "body")
    x, y, z = LEAN((0, .60, CZ))
    p.add(k.tube([(x, y, z), (x + .02, .74, .92), (-.06, .86, .72), (-.20, .92, .74), (-.30, .90, .94), (-.27, .86, 1.10)], .022, 8, "graphite", 5))
    pins = k.box(.012, .03, .06, .002, 1, "brass").at(.026, 0, .14).both()
    p.add((k.box(.10, .06, .12, .016, 2, "graphite").at(0, 0, .06) + pins).aim((.05, -.05, .3)).at(-.27, .86, 1.08))
