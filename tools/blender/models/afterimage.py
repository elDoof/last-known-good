"""AFTERIMAGE, the Ghost: a tall screen nobody turned off, and the last three places it stood."""
import math
import random

import kit as k

SHOT = dict(az=30, el=7)
W, H, Z0 = .62, 1.06, .74
FY = -.20
LEAN = k.Pose(x=5, y=6, about=(0, 0, .7))
FACE = ["                        ", "                        ", "    ####        ####    ", "   ######      ######   ", "   ######      ######   ", "   ######      ######   ",
        "   ######      ######   ", "    ####        ####    ", "                        ", "                        ", "          ####          ", "         ######         ",
        "         ######         ", "          ####          ", "                        "]
BURN = ["++++++++++++++++++++++++", "+ + +                  +", "++++++++++++++++++++++++", "+                      +", "+   ++++++++++++       +", "+                      +",
        "+   ++++++++           +", "+                      +", "+   ++++++++++++++     +", "+                      +", "+      ####   ####     +", "+      ####   ####     +",
        "+                      +", "+                      +", "++++++++++++++++++++++++"]


def outline(w=W, h=H, cz=0.0):
    """Arched top, square shoulders below: a tombstone, a phone box, a sheet with someone under it."""
    return k.rect2(w, h, (.03, .03, w * .46, w * .46), 8, 0, cz)


def build():
    m = k.Model("afterimage", "character")
    body = m.part("body", (0, 0, .7), pose=LEAN)
    body.add(_panel(), _back(), _tatters())
    zc = Z0 + H / 2
    face = m.part("screen_face", (0, FY, zc + .20), "body", pose=LEAN)
    face.add(k.screen_glass(.47, .47, .016, "screen_white", 10, .5).at(0, FY - .004, zc + .205))
    burn = m.part("screen_burn", (0, FY, zc - .24), "body", pose=LEAN)
    burn.add(k.screen_glass(.47, .36, .012, "screen_white", 8, .1).at(0, FY - .004, zc - .245))
    m.face("screen_face", FACE, "screen_white")
    m.face("screen_burn", BURN, "screen_white")
    _ghosts(m)
    _arms(m)
    _cord(m)
    m.marker("fx_cast", LEAN((.45, -.62, 1.45)))
    m.marker("fx_hit", LEAN((0, FY, 1.3)))
    return m


def _panel():
    zc = Z0 + H / 2
    g = k.slab(outline(), .085, .020, [outline(W - .11, H - .13, .012)], 3, "lavender", False).at(0, FY + .06, zc)
    g += k.slab(outline(W * .99, H * .99), .05, .016, mat="graphite").at(0, FY + .11, zc)
    g += k.poly(outline(W - .10, H - .12, .012), "black_glass").at(0, FY + .018, zc)
    g += k.box(W - .11, .02, .022, .004, 1, "lavender").at(0, FY - .004, zc - .045)
    g += k.led(.009, "led_amber").at(W / 2 - .06, FY - .026, Z0 + .028) + k.quad(.10, .012, "graphite", -.02, Z0 + .027).at(0, FY - .0265, 0)
    g += k.Geo.join(k.button(.03, .014, .007, "putty", .003).at(-.22 + i * .045, FY - .026, Z0 + .028) for i in range(2))
    return g


def _back():
    g = k.slab(outline(W * .74, H * .72), .035, .014, mat="graphite").at(0, .035, 0)
    g = g + k.slots(.30, .14, 11).at(0, 0, .17)
    g = g + k.label(.26, .15, "DO NOT", ink="oxblood", mat="paper", lines=0).ry(4).at(.0, 0, -.06) + k.print_text("TURN OFF", .05, "oxblood").ry(4).at(.004, -.002, -.10)
    g = g + k.tape_strip(.07, .024, "yellowed", 1).ry(38).at(-.13, -.001, .01) + k.tape_strip(.07, .024, "yellowed", 2).ry(-34).at(.13, -.001, .01)
    return g.face("back").at(0, FY + .145, Z0 + H / 2)


def _tatters():
    """The picture runs past the bottom of the screen and does not know how to stop."""
    rng, out = random.Random(4), []
    for i in range(9):
        x = -W / 2 + .045 + i * (W - .09) / 8
        ln = rng.uniform(.20, .46) * (1.15 - abs(i - 4) * .08)
        w, y = .036 + .012 * (i % 2), FY + .045 + .03 * (i % 3)
        sway = rng.uniform(-.03, .03)
        pts = [(x, y, Z0 + .03), (x + sway * .4, y + .02, Z0 - ln * .35), (x + sway, y + .07, Z0 - ln * .75), (x + sway * 1.6, y + .13, Z0 - ln)]
        mat = ("lavender", "ribbon", "lavender", "clear_tint")[i % 4]
        out.append(k.sweep(k.rect2(w * 1.9, .007), k.curve_pts(pts, 4), mat, up=(0, 1, 0), size=lambda t: (1 - .72 * t * t, 1)))
    return k.Geo.join(out)


EYES = (.125, .165, .082, .115)  # x, height above centre, half width and half height of the holes where the face was
MOUTH = (-.075, .062, .050)


def _oval(w, h, x, z, n=14):
    return [(x + w * math.cos(math.tau * i / n), z + h * math.sin(math.tau * i / n)) for i in range(n)]


def _ghost(w, h, mats, seed, tear):
    """A copy of the silhouette. The face survives longest; below it the picture comes apart into scan lines."""
    rng, t = random.Random(seed), .016
    ex, ez, ew, eh = EYES
    mz, mw, mh = MOUTH
    split, chin = .018, -.150  # where the face band ends and where the mouth band ends
    arch = [(x, max(z, split)) for x, z in outline(w, h) if z > split] + [(-w / 2, split), (w / 2, split)]
    shift = rng.uniform(-1, 1) * tear
    g = k.slab(arch, t, .004, [_oval(ew, eh, s * ex, ez) for s in (1, -1)], 1, mats[0])
    band = k.rect2(w, split - chin - .014, .004, 1, 0, (split - .014 + chin) / 2)
    g += k.slab(band, t, .004, [_oval(mw, mh, 0, mz)], 1, mats[0]).at(shift, 0, 0)
    z, i = chin - .014, 0
    while z > -h / 2:
        f = (chin - z) / (h / 2 + chin)      # 0 at the chin, 1 at the hem
        thick, gap = .058 * (1 - .62 * f), .012 + .022 * f
        a, b = -w / 2 + rng.uniform(0, tear) * (1 + 4 * f), w / 2 - rng.uniform(0, tear) * (1 + 4 * f)
        slide = rng.uniform(-1, 1) * tear * (.5 + f)
        cut = rng.uniform(-.3, .3) * w if f > .45 and i % 2 else None
        for p, q in ((a, b),) if cut is None else ((a, cut - .03), (cut + .03, b)):
            if q - p > .03:
                g += k.box(q - p, t, thick, .004, 1, mats[i % len(mats)]).at((p + q) / 2 + slide, -t / 2, z - thick / 2)
        z, i = z - thick - gap, i + 1
    return g + k.Geo.join(k.cyl(.005, h * .86, .001, 6, "steel").at(s * w * .34, .006, -h * .48) for s in (1, -1))


def _ghosts(m):
    """Each one hangs from the one in front, so the lag travels down the line."""
    zc, parent, prev = Z0 + H / 2, "body", (0, FY + .13, 0)
    specs = (((.055, .15, .030), 1.00, ("lavender",), .010, 1), ((.110, .30, .055), .98, ("lavender", "frost"), .022, 3), ((.165, .45, .070), .95, ("frost",), .036, 6))
    for i, ((x, y, dz), sc, mats, tear, roll) in enumerate(specs):
        p = m.part(f"tail_ghost{i + 1}", (prev[0], prev[1], zc), parent, pose=LEAN)
        g = _ghost(W * sc, H * sc + .10 * i, mats, 11 + i, tear).rot(y=roll).at(x, y, zc + dz - .05 * i)
        for sx, z in ((.21, .27), (-.21, .27), (.21, -.26), (-.21, -.26)):
            g += k.segment((prev[0] + sx, prev[1] - .02, zc + z), (x + sx, y + .006, zc + z), .008, .008, "steel", "box")
        p.add(g)
        parent, prev = p.name, (x, y, 0)


def _arms(m):
    """Thin wrists, long hands, and where the hands were a moment ago."""
    for name, s, pts, aim in (("arm_L", 1, [(.30, -.12, 1.36), (.56, -.22, 1.16), (.66, -.40, 1.42)], (.12, -.30, 1)),
                              ("arm_R", -1, [(-.30, -.12, 1.36), (-.56, -.10, 1.16), (-.64, -.40, 1.12)], (-.25, -.9, .25))):
        p = m.part(name, pts[0], "body", pose=LEAN)
        g = k.sphere(.045, 14, 7, "graphite").at(*pts[0]) + k.limb(pts, .027, .85, "lavender", "graphite", "steel")
        cuff = k.lathe([(.030, -.02), (.052, .05), (.056, .055), (.045, .05), (0, .02)], 14, "lavender").aim(aim).at(*pts[2])
        hand = k.hand(.125, "open", "bone", "lavender")
        hand = (hand if s > 0 else hand.mirror()).rx(16).aim(aim, 0).at(*pts[2])
        p.add(g + cuff + hand)
        for j, mat in ((1, "clear_tint"),):
            lag = (-.07 * j, .15 * j, .03 * j)
            p.add(k.segment(pts[1], pts[2], .024, .020, mat).at(*lag), hand.mat(mat).at(*lag), k.segment(pts[1], tuple(a + b for a, b in zip(pts[1], lag)), .006, .006, "steel", "box"))


def _cord(m):
    """It stands on its own mains lead, like a snake out of a basket. The plug is not in anything."""
    foot = m.part("leg_cord", (0, .02, .05))
    coil = [(.20 * f * math.cos(a), .10 + .20 * f * math.sin(a), z) for a, f, z in
            ((math.tau * i / 16, 1.25 - .009 * i, .030 + .0021 * i) for i in range(33))]
    top = LEAN((0, FY + .10, Z0 + .04))
    a = coil[-1]
    rise = [coil[-2], a, (-.19, .13, .16), (-.17, .01, .27), (-.05, -.05, .42), (.01, -.08, .58), top]
    foot.add(k.tube(coil, .026, 9, "graphite", 0), k.tube(rise, .026, 9, "graphite", 4))
    c = coil[0]
    lead = [c, (c[0] + .01, -.06, .03), (.30, -.26, .028), (.12, -.40, .028), (-.06, -.42, .030)]
    foot.add(k.tube(lead, .026, 9, "graphite", 5))
    plug = k.box(.10, .065, .12, .016, 2, "bone").at(0, 0, .07) + k.cyl(.034, .03, .006, 12, "graphite") + k.box(.012, .032, .07, .002, 1, "brass").at(.026, 0, .16).both()
    foot.add(plug.rot(z=0).aim((-1, -.02, .02)).at(-.05, -.42, .042))
